import json, tempfile, threading, unittest
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from pathlib import Path
from unittest.mock import patch
from engine import Action, rank, validate_candidates, demo_candidates, append_event, verify_chain, probability
from server import Store, make_server
from sarvam import plan,SarvamError

class EngineTests(unittest.TestCase):
    def test_demo_valid(self):
        self.assertEqual(len(demo_candidates("Prepare my presentation")),3)
    def test_invalid_tools(self):
        with self.assertRaises(ValueError):validate_candidates({"candidates":[{"tool":"shell"},{"tool":"markdown"}]})
    def test_out_of_range(self):
        d={"title":"x","tool":"markdown","content":"x","p":1.2,"benefit":1,"minutes":1,"risk":0,"caveat":"x"}
        with self.assertRaises(ValueError):validate_candidates({"candidates":[d,d]})
    def test_tree(self):
        opts=[Action("0","a","markdown","x",.5,.9,1,.1,"x"),Action("1","b","markdown","x",.9,.7,1,.1,"x")]
        ranked=rank(opts,horizon=2)
        self.assertTrue(all(o["lookahead_utility"]>=o["immediate_utility"] for o in ranked))
        self.assertEqual(len(ranked),2)
        self.assertEqual(rank(opts,horizon=1)[0]["lookahead_utility"],rank(opts,horizon=1)[0]["immediate_utility"])
    def test_stress_scenarios(self):
        r=rank(demo_candidates("goal"))
        self.assertTrue(all(o["stress_wins"]<=o["stress_scenarios"] and o["max_stress_regret"]>=0 for o in r))
    def test_bounded_adaptation(self):
        a=demo_candidates("goal")[0];p=probability(a,{"markdown":{"success":0,"failure":100}})
        self.assertLess(p,a.p);self.assertGreater(p,.5*a.p)
    def test_integrity(self):
        events=[];append_event(events,{"kind":"plan"});last=append_event(events,{"kind":"done"})
        self.assertTrue(verify_chain(events,last["hash"]))
        events[0]["kind"]="edited";self.assertFalse(verify_chain(events))
    def test_truncation_requires_anchor(self):
        events=[];append_event(events,{"kind":"plan"});head=append_event(events,{"kind":"done"})["hash"]
        self.assertFalse(verify_chain(events[:1],head))
class StoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.store=Store(self.tmp.name)
        self.run=self.store.create("Prepare a brief","demo",demo_candidates("Prepare a brief"))
    def tearDown(self):self.tmp.cleanup()
    def test_approval(self):
        with self.assertRaises(ValueError):self.store.execute(self.run["id"],"0",False)
    def test_verified_export_and_double_execute(self):
        r=self.store.execute(self.run["id"],"0",True)
        self.assertTrue(r["valid_chain"]);self.assertIsNotNone(r["receipt"])
        self.assertIn(b"Prepare a brief",self.store.artifact(r["id"],"0"))
        with self.assertRaises(ValueError):self.store.execute(r["id"],"1",True)
        self.assertEqual(self.store.memory()["markdown"]["success"],1)
    def test_recovery(self):
        r=self.store.execute(self.run["id"],"0",True,True)
        self.assertIsNone(r["receipt"]);self.assertEqual(r["events"][-1]["kind"],"replanned")
        self.assertEqual(self.store.memory(),{})
        with self.assertRaises(ValueError):self.store.execute(r["id"],"0",True)
        r=self.store.execute(r["id"],"1",True)
        self.assertIsNotNone(r["receipt"]);self.assertTrue(r["valid_chain"])
    def test_tampered_artifact(self):
        r=self.store.execute(self.run["id"],"0",True)
        Path(self.tmp.name,f'{r["id"]}-0.md').write_text("altered")
        with self.assertRaises(ValueError):self.store.artifact(r["id"],"0")
    def test_daily_call_cap(self):
        self.store.reserve_call(1)
        with self.assertRaises(ValueError):self.store.reserve_call(1)
    def test_saved_run(self):
        self.assertEqual(self.store.get_run(self.run["id"])["id"],self.run["id"])
    def test_no_path_traversal(self):
        with self.assertRaises(ValueError):self.store.artifact("../secret","0")
class ApiTests(unittest.TestCase):
    def test_missing_key(self):
        with self.assertRaises(SarvamError):plan("test",None)
    def test_http_402_429(self):
        for code in (402,429):
            def fake(req,timeout):raise HTTPError(req.full_url,code,"error",{},None)
            with self.assertRaises(SarvamError):plan("test","fake",fake)
    def test_timeout(self):
        def fake(req,timeout):raise TimeoutError()
        with self.assertRaises(SarvamError):plan("test","fake",fake)
    def test_invalid_json(self):
        class Fake:
            def __enter__(self):return self
            def __exit__(self,*a):pass
            def read(self,n):return b'invalid'
        with self.assertRaises(SarvamError):plan("test","fake",lambda req,timeout:Fake())
    def test_mock_valid_live_schema(self):
        from dataclasses import asdict
        rows=[asdict(x) for x in demo_candidates("test")]
        class Fake:
            def __enter__(self):return self
            def __exit__(self,*a):pass
            def read(self,n):return json.dumps({"choices":[{"finish_reason":"stop","message":{"content":json.dumps({"candidates":rows})}}]}).encode()
        def opener(req,timeout):
            self.assertEqual(req.full_url,"https://api.sarvam.ai/v2/chat/completions");self.assertEqual(req.get_header("Api-subscription-key"),"fake")
            return Fake()
        self.assertEqual(len(plan("test","fake",opener)),3)

class HTTPTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.s=make_server(0,self.tmp.name);self.t=threading.Thread(target=self.s.serve_forever,daemon=True);self.t.start()
        self.base=f"http://127.0.0.1:{self.s.server_address[1]}"
    def tearDown(self):self.s.shutdown();self.s.server_close();self.tmp.cleanup()
    def post(self,path,b,headers=None):
        req=Request(self.base+path,data=json.dumps(b).encode(),headers={"Content-Type":"application/json",**(headers or {})})
        with urlopen(req) as r:return json.load(r)
    def test_full_workflow(self):
        with urlopen(self.base+"/") as r:self.assertIn(b"KARYA",r.read())
        r=self.post("/api/plan",{"goal":"My goal","mode":"demo"})
        a=r["options"][0]["id"];r=self.post("/api/execute",{"run":r["id"],"action":a,"approve":True})
        with urlopen(self.base+r["receipt"]["download"]) as f:self.assertIn(b"My goal",f.read())
    def test_origin_rejected(self):
        with self.assertRaises(HTTPError) as e:self.post("/api/plan",{"goal":"test"},{"Origin":"https://evil.example"})
        self.assertEqual(e.exception.code,403)
if __name__=="__main__":unittest.main()
