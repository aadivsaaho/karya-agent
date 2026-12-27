"""Adversarial no-credit cases for existing safety boundaries and the new client coach."""
import copy,json,tempfile,threading,unittest
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from unittest.mock import patch
from server import make_server
from sarvam import SarvamError
from scripts.structured_workshop import UserReviewedWorkshop,compose

class DraftRegressionTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.s=make_server(0,self.tmp.name)
        self.thread=threading.Thread(target=self.s.serve_forever,daemon=True);self.thread.start()
        self.base=f"http://127.0.0.1:{self.s.server_address[1]}"
    def tearDown(self):
        self.s.shutdown();self.s.server_close();self.thread.join();self.tmp.cleanup()
    def post(self,path,body):
        with urlopen(Request(self.base+path,data=json.dumps(body).encode(),headers={"Content-Type":"application/json"}),timeout=5) as r:return json.load(r)
    def reject(self,path,body,code):
        with self.assertRaises(HTTPError) as err:self.post(path,body)
        self.assertEqual(err.exception.code,code)
    def test_forged_client_progress_cannot_approve_or_complete(self):
        with urlopen(self.base+"/action.js") as r:self.assertIn(b"browser-only",r.read())
        run=self.post("/api/plan",{"goal":"Prepare a fictional study session","mode":"demo"})
        action=run["options"][0]["id"]
        self.reject("/api/execute",{"run":run["id"],"action":action,"approve":1,"started_self_report":True,"goal_completion_self_report":"complete"},400)
        self.reject("/api/metrics",{"run":run["id"],"goal_completion_self_report":"complete"},404)
        with urlopen(self.base+"/api/run/"+run["id"]) as r:stored=json.load(r)
        self.assertIsNone(stored["receipt"]);self.assertEqual([e["kind"] for e in stored["events"]],["planned"])
        result=self.post("/api/execute",{"run":run["id"],"action":action,"approve":True})
        self.assertEqual([e["kind"] for e in result["events"]],["planned","approved","verified"])
    def test_timeout_does_not_create_run_retry_or_approve(self):
        with patch.dict("os.environ",{"SARVAM_API_KEY":"fake"}),patch("server.sarvam.plan",side_effect=SarvamError("Synthetic timeout")) as provider,patch("server.sarvam.critique") as prism:
            self.reject("/api/plan",{"goal":"Fictional task","mode":"prism"},502)
            provider.assert_called_once();prism.assert_not_called()
        with self.s.store.connect() as c:
            self.assertEqual(c.execute("select count(*) from runs").fetchone()[0],0)
            self.assertEqual(c.execute("select sum(count) from calls").fetchone()[0],1)
    def test_voice_facts_and_schema_errors_stop_before_provider(self):
        facts={"day":"Tuesday","headcount":24,"duration":60,"free_budget":True,"unknown_venue":True,"confirmed":True,"language":"te-IN"}
        goal="మంగళవారం 24 మందికి 60 నిమిషాల ఉచిత వర్క్‌షాప్ అజెండా. వేదిక ఇంకా ఖరారు కాలేదు."
        review={k:"verified" for k in ("quantity","time","budget","context","output")}
        body={"goal":goal,"mode":"live","intent_source":"voice","transcript_reviewed":True,"critical_review":review,"workshop_review":facts}
        with patch.dict("os.environ",{"SARVAM_API_KEY":"fake"}),patch("scripts.structured_workshop.request_workshop") as provider:
            for invalid in ({**body,"critical_review":{**review,"extra":"verified"}},
                            {**body,"workshop_review":{**facts,"duration":60.5}},
                            {**body,"workshop_review":{**facts,"headcount":"24"}},
                            {**body,"goal":goal+" 15 people."},
                            {**body,"workshop_review":{**facts,"confirmed":1}}):
                with self.subTest(invalid=invalid):self.reject("/api/plan",invalid,400)
            provider.assert_not_called()
        with self.s.store.connect() as c:self.assertEqual(c.execute("select count(*) from calls").fetchone()[0],0)

class StructuredAdversarialTests(unittest.TestCase):
    def test_code_mix_valid_but_hidden_duration_placeholder_and_wrong_schema_rejected(self):
        review=UserReviewedWorkshop("Tuesday",24,60,True,True,True,"te-IN")
        scores={"p":.8,"benefit":.8,"minutes":3,"risk":.1}
        base={"agenda":[{"activity":"లక్ష్యాలు మరియు పరిచయం","minutes":20},{"activity":"Hands-on practice","minutes":20},{"activity":"ప్రశ్నలు మరియు సమాధానాలు","minutes":20}],"checklist":["పరికరాలు సిద్ధం చేయండి","Prepare slides","వేదికను నిర్ధారించండి"],"agenda_scores":scores,"checklist_scores":scores}
        valid,timing=compose(base,review)
        self.assertEqual(timing["minutes_sum"],60);self.assertIn("Hands-on practice",valid[0].content)
        for modify in (
            lambda p:p["agenda"][1].update(minutes=True),
            lambda p:p["agenda"][1].update(minutes=19),
            lambda p:p["agenda"][1].update(activity="Hands-on practice (15 minutes)"),
            lambda p:p["agenda"][1].update(activity="TBD"),
            lambda p:p["agenda"][1].update(activity="Friday"),
            lambda p:p["agenda"][1].update(activity="Hands-on practice",extra="unreviewed"),
            lambda p:p.update(extra="junk"),
            lambda p:p["checklist"].__setitem__(1,"Activity 1"),
        ):
            data=copy.deepcopy(base);modify(data)
            with self.subTest(data=data),self.assertRaises(ValueError):compose(data,review)
