import json,tempfile,threading,time,unittest
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from unittest.mock import patch
from engine import digest,verify_chain
from public_demo import make_public_server

class PublicDemoTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.server=make_public_server(0,"http://127.0.0.1:0",self.tmp.name,limit=3,ttl=60,max_posts=12)
        self.base=self.server.origin
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start()
    def tearDown(self):
        self.server.shutdown();self.server.server_close();self.thread.join();self.tmp.cleanup()
    def get(self,path,cookie=None):
        h={"Cookie":cookie} if cookie else {}
        return urlopen(Request(self.base+path,headers=h),timeout=5)
    def post(self,path,data,cookie=None,origin=True):
        headers={"Content-Type":"application/json"}
        if cookie:headers["Cookie"]=cookie
        if origin:headers["Origin"]=self.base if origin is True else origin
        return urlopen(Request(self.base+path,json.dumps(data).encode(),headers),timeout=5)
    def session(self):
        with self.get("/") as r:
            cookie=r.headers["Set-Cookie"];self.assertIn("HttpOnly",cookie);self.assertIn("SameSite=Strict",cookie)
            self.assertIn("PUBLIC INTERACTIVE DEMO",r.read().decode())
            return cookie.split(";",1)[0]
    def rejected(self,call,code):
        with self.assertRaises(HTTPError) as err:call()
        self.assertEqual(err.exception.code,code)
    def test_key_never_used_and_origins(self):
        cookie=self.session()
        with patch.dict("os.environ",{"SARVAM_API_KEY":"fake"}),patch("sarvam.structured_request") as api,patch("voice.transcribe") as stt:
            with self.get("/api/status",cookie) as r:self.assertEqual(json.load(r),{"public_demo":True,"live_available":False,"voice_available":False,"max_options":4})
            self.rejected(lambda:self.post("/api/plan",{"goal":"test","mode":"live"},cookie),403)
            self.rejected(lambda:self.post("/api/plan",{"goal":"test","mode":"prism"},cookie),403)
            self.rejected(lambda:self.post("/api/voice/transcribe",{"consent":True},cookie),403)
            self.rejected(lambda:self.post("/api/voice/speak",{},cookie),403)
            self.rejected(lambda:self.post("/api/plan",{"goal":"test","mode":"demo"},cookie,"https://evil.example"),403)
            self.rejected(lambda:self.post("/api/plan",{"goal":"test","mode":"demo"},cookie,False),403)
            self.rejected(lambda:self.post("/api/plan",{"goal":"test","mode":"demo"}),401)
            self.rejected(lambda:urlopen(Request(self.base+"/api/status",headers={"Host":"evil.example"})),403)
            api.assert_not_called();stt.assert_not_called()
    def test_sessions_approve_artifact_and_audit(self):
        a=self.session();b=self.session();self.assertNotEqual(a,b)
        facts={"day":"Tuesday","headcount":24,"duration":60,"free_budget":True,"unknown_venue":True,"confirmed":True,"language":"te-IN"}
        payload={"goal":"మంగళవారం 24 మందికి 60 నిమిషాల ఉచిత వర్క్‌షాప్ అజెండా. వేదిక ఇంకా ఖరారు కాలేదు.","mode":"demo","workshop_review":facts}
        with self.post("/api/plan",payload,a) as r:plan=json.load(r)
        self.assertIsNone(plan["receipt"]);self.assertEqual(plan["events"][0]["meta"]["workshop_review"],facts)
        rid=plan["id"];agenda=next(o for o in plan["options"] if o["tool"]=="markdown")
        action={"run":rid,"action":agenda["id"]}
        self.rejected(lambda:self.get("/api/run/"+rid,b),404)
        self.rejected(lambda:self.post("/api/execute",{**action,"approve":True},b),400)
        self.rejected(lambda:self.post("/api/execute",{**action,"approve":False},a),400)
        with self.post("/api/execute",{**action,"approve":True},a) as r:done=json.load(r)
        receipt=done["receipt"]
        self.rejected(lambda:self.get(receipt["download"],b),404)
        self.rejected(lambda:self.get("/api/audit/"+rid,b),404)
        self.rejected(lambda:self.get(receipt["download"]),401)
        with self.get(receipt["download"],a) as r:raw=r.read()
        self.assertEqual(raw,agenda["content"].encode());self.assertEqual(digest(raw),receipt["sha256"])
        with self.get("/api/audit/"+rid,a) as r:audit=json.load(r)
        self.assertTrue(verify_chain(audit["events"],audit["head"]))
        self.rejected(lambda:self.post("/api/execute",{**action,"approve":True},a),400)
    def test_bounded_posts_expiry_and_session_capacity(self):
        a=self.session();self.session();self.session();self.rejected(lambda:self.get("/"),503)
        key=a.split("=",1)[1]
        with self.server.sessions.lock:self.server.sessions.rows[key]["posts"]=12
        self.rejected(lambda:self.post("/api/plan",{"goal":"test","mode":"demo"},a),429)
        with self.server.sessions.lock:self.server.sessions.rows[key]["expires"]=time.monotonic()-1
        self.rejected(lambda:self.get("/api/run/"+"a"*32,a),401)
        with self.server.sessions.lock:self.assertNotIn(key,self.server.sessions.rows)
        self.session()
    def test_https_cookie_security_and_bad_public_origin(self):
        with tempfile.TemporaryDirectory() as d:
            srv=make_public_server(0,"https://karya-example.onrender.com",d)
            t=threading.Thread(target=srv.serve_forever,daemon=True);t.start()
            try:
                with urlopen(Request("http://127.0.0.1:"+str(srv.server_address[1])+"/",headers={"Host":"karya-example.onrender.com"})) as r:
                    self.assertIn("__Host-karya-demo=",r.headers["Set-Cookie"]);self.assertIn("Secure",r.headers["Set-Cookie"])
                    self.assertEqual(r.headers["Permissions-Policy"],"microphone=(), camera=(), geolocation=()")
            finally:srv.shutdown();srv.server_close();t.join()
        with self.assertRaises(ValueError):make_public_server(0,"http://evil.example",self.tmp.name)
