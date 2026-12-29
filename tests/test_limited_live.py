import base64, io, json, os, struct, tempfile, unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch
from wsgiref.util import setup_testing_defaults
from limited_live import make_wsgi,Quota,strict_pcm,RESERVE,END,MAX_RESERVED_MILLI
from engine import demo_candidates

HOST='test.pythonanywhere.com';ORIGIN='https://'+HOST

def wav(n=16000):
    raw=struct.pack('<4sI4s4sIHHIIHH4sI',b'RIFF',36+n*2,b'WAVE',b'fmt ',16,1,1,16000,32000,2,16,b'data',n*2)+bytes(n*2)
    return {'audio':base64.b64encode(raw).decode(),'mime':'audio/wav','language':'en-IN','consent':True}

class LiveTests(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name);self.key=self.root/'key';self.key.write_text('dummy-not-a-real-key');self.key.chmod(0o600)
        self.app=make_wsgi(ORIGIN,self.root/'quota.sqlite',self.key,self.root/'sessions',clock=lambda:END-1)
        self.cookie=self.req('/')[1]['Set-Cookie'].split(';')[0]
    def test_invalid_guide_reply_is_never_signed_or_retried(self):
        from sarvam import SarvamError
        question={"question":"What can KARYA do?","language":"en-IN","context":"","previous":"","consent":True}
        with patch("guide_ai.ask",side_effect=SarvamError("Guide returned an unsupported or unverified answer.","guide_contract")) as ask,patch("guide_ai.issue_token") as sign:
            status,_,raw=self.req("/api/guide/ask",question,self.cookie)
            self.assertEqual(status,502,raw)
            self.assertNotIn("token",json.loads(raw))
            ask.assert_called_once()
            sign.assert_not_called()
    def test_provider_scope_refusal_is_not_signed_or_retried(self):
        from guide_ai import UNSUPPORTED
        question={"question":"What languages does KARYA support?","language":"en-IN","context":"","previous":"","consent":True}
        with patch("guide_ai.ask",return_value={"kind":"unsupported","message":UNSUPPORTED["en-IN"],"field":"none"}) as ask,patch("guide_ai.issue_token") as sign:
            status,_,raw=self.req("/api/guide/ask",question,self.cookie)
            self.assertEqual(status,200,raw)
            self.assertTrue(json.loads(raw)["model_used"])
            self.assertIsNone(json.loads(raw)["token"])
            ask.assert_called_once()
            sign.assert_not_called()
    def tearDown(self):self.t.cleanup()
    def req(self,path,b=None,cookie=None,origin=ORIGIN):
        e={};setup_testing_defaults(e);e.update(PATH_INFO=path,REQUEST_METHOD='POST' if b is not None else 'GET',HTTP_HOST=HOST,QUERY_STRING='');e['wsgi.url_scheme']='https'
        if cookie is not None:e['HTTP_COOKIE']=cookie
        if b is not None:
            d=json.dumps(b).encode();e.update(CONTENT_TYPE='application/json',CONTENT_LENGTH=str(len(d)),HTTP_ORIGIN=origin);e['wsgi.input']=io.BytesIO(d)
        out=[]
        def start(status,headers):out.extend([int(status.split()[0]),dict(headers)])
        body=b''.join(self.app(e,start));return (*out,body)
    def test_no_key_fallback(self):
        self.key.unlink();s,h,b=self.req('/');self.assertEqual(s,200);self.assertIn(b'NO API CREDITS',b);self.assertIn('microphone=()',h['Permissions-Policy']);self.assertEqual(self.req('/api/voice/transcribe',wav(),self.cookie)[0],403)
    def test_strict_audio_and_origin(self):
        strict_pcm(wav(480000));self.assertRaises(ValueError,strict_pcm,wav(480001));self.assertRaises(ValueError,strict_pcm,{**wav(),'mime':'audio/webm'})
        with patch('voice.transcribe') as stt:
            self.assertEqual(self.req('/api/voice/transcribe',wav(),self.cookie,origin='https://evil.test')[0],403)
            self.assertEqual(self.req('/api/voice/transcribe',wav(480001),self.cookie)[0],400);stt.assert_not_called()
    def test_repeated_use_and_no_key_leak(self):
        plan={'goal':'Prepare a useful study agenda','mode':'prism'}
        with patch('voice.transcribe',return_value={'transcript':'test'}) as stt,patch('sarvam.plan',side_effect=lambda g,k:demo_candidates(g)) as planner,patch('sarvam.critique',side_effect=lambda g,actions,k:{a.id:{'goal_fit':0.8,'needs_context':0.2} for a in actions}) as prism,patch('voice.speak',return_value={'audio':'dummy','mime':'audio/mpeg'}) as tts:
            for _ in range(3):
                self.assertEqual(self.req('/api/voice/transcribe',wav(),self.cookie)[0],200)
                s,h,b=self.req('/api/plan',plan,self.cookie);self.assertEqual(s,200,b);rid=json.loads(b)['id']
                self.assertEqual(self.req('/api/execute',{'run':rid,'action':'0','approve':True},self.cookie)[0],200)
                self.assertEqual(self.req('/api/voice/speak',{'run':rid,'language':'en-IN','consent':True},self.cookie)[0],200)
            self.assertEqual((stt.call_count,planner.call_count,prism.call_count,tts.call_count),(3,3,3,3))
            other=self.req('/')[1]['Set-Cookie'].split(';')[0];self.assertEqual(self.req('/api/artifact/'+rid+'/0',cookie=other)[0],404)
            self.assertNotIn(b'dummy-not-a-real-key',self.req('/api/status',cookie=self.cookie)[2]);self.assertNotEqual(os.getenv('SARVAM_API_KEY'),'dummy-not-a-real-key')
    def test_selected_readback_language_scope_and_exact_reservations(self):
        import sqlite3
        import guide_ai,voice
        transcript="Maa college presentation, 3 students, budget ₹600."
        detected={"transcript":transcript,"language":"en-IN","reply_language":"en-IN","words":[]}
        def rows():
            with sqlite3.connect(self.root/"quota.sqlite") as c:return c.execute("SELECT model,cost FROM reservations").fetchall()
        with patch("voice.transcribe",return_value=detected) as stt,patch("voice.synthesize",side_effect=lambda text,lang,key:{"audio":"synthetic","mime":"audio/mpeg","text":text}) as tts:
            base=wav()
            for bad in ({**base,"guide_reply_language":"te-IN"},{**base,"guide_readback":True,"guide_reply_language":"xx"},{**base,"guide_readback":True,"guide_reply_language":0}):
                self.assertEqual(self.req("/api/voice/transcribe",bad,self.cookie)[0],400)
            stt.assert_not_called();tts.assert_not_called();self.assertEqual(rows(),[])
            status,_,raw=self.req("/api/voice/transcribe",{**base,"guide_readback":True,"guide_reply_language":"te-IN"},self.cookie)
            self.assertEqual(status,200);reply=json.loads(raw)
            for k,v in detected.items():self.assertEqual(reply[k],v)
            self.assertEqual(reply["guide_readback_language"],"te-IN")
            self.assertEqual(reply["guide_readback_message"],transcript+" "+voice.WORK_READBACK_PROMPTS["te-IN"])
            stt.assert_called_once();self.assertEqual(rows(),[("saaras",RESERVE["saaras"])])
            token=reply["guide_readback_token"];other=self.req("/")[1]["Set-Cookie"].split(";")[0]
            speech={"token":token,"language":"te-IN","consent":True}
            self.assertEqual(self.req("/api/guide/speak",{**speech,"language":"en-IN"},self.cookie)[0],400)
            self.assertEqual(self.req("/api/guide/speak",speech,other)[0],400)
            self.assertEqual(self.req("/api/guide/speak",{**speech,"consent":False},self.cookie)[0],400)
            tts.assert_not_called();self.assertEqual(rows(),[("saaras",RESERVE["saaras"])])
            status,_,raw=self.req("/api/guide/speak",speech,self.cookie)
            self.assertEqual(status,200);self.assertEqual(json.loads(raw)["text"],reply["guide_readback_message"])
            tts.assert_called_once();self.assertEqual(rows(),[("saaras",RESERVE["saaras"]),("bulbul",RESERVE["bulbul"])])
            self.assertNotIn(b"receipt",raw);self.assertNotIn(b"dummy-not-a-real-key",raw)

    def test_fixed_guide_uses_shared_bulbul_reservation_and_origin(self):
        payload={"answer":"welcome","language":"te-IN","consent":True}
        with patch("voice.speak_guide",return_value={"audio":"synthetic","mime":"audio/mpeg"}) as tts:
            before=json.loads(self.req("/api/status",cookie=self.cookie)[2])["remaining"]
            self.assertEqual(self.req("/api/voice/guide",payload,self.cookie,origin="https://evil.test")[0],403)
            self.assertEqual(self.req("/api/voice/guide",{**payload,"text":"arbitrary user text"},self.cookie)[0],400)
            self.assertEqual(self.req("/api/voice/guide",{**payload,"consent":False},self.cookie)[0],400)
            tts.assert_not_called()
            self.assertEqual(json.loads(self.req("/api/status",cookie=self.cookie)[2])["remaining"],before)
            self.assertEqual(self.req("/api/voice/guide",payload,self.cookie)[0],200)
            tts.assert_called_once()
            after=json.loads(self.req("/api/status",cookie=self.cookie)[2])["remaining"]
            self.assertEqual(after["bulbul"],before["bulbul"]-1)
            other=self.req("/")[1]["Set-Cookie"].split(";")[0]
            self.assertEqual(json.loads(self.req("/api/status",cookie=other)[2])["remaining"]["bulbul"],after["bulbul"])
    def test_bounded_guide_ai_session_quota_and_signed_speech(self):
        from guide_ai import UNSUPPORTED
        question={"question":"What can KARYA do?","language":"en-IN","context":"","previous":"","consent":True}
        reply={"kind":"help","message":"KARYA prepares local drafts for review.","field":"none"}
        with patch("guide_ai.ask",return_value=reply) as answer,patch("voice.synthesize",return_value={"audio":"synthetic","mime":"audio/mpeg"}) as tts:
            before=json.loads(self.req("/api/status",cookie=self.cookie)[2])["remaining"]
            self.assertEqual(before["guide_ai"],3)
            self.assertEqual(self.req("/api/guide/ask",question,self.cookie,origin="https://evil.test")[0],403)
            self.assertEqual(self.req("/api/guide/ask",{**question,"consent":False},self.cookie)[0],400)
            status,_,raw=self.req("/api/guide/ask",{**question,"question":"Weather in London?"},self.cookie)
            self.assertEqual(status,200);self.assertEqual(json.loads(raw)["message"],UNSUPPORTED["en-IN"]);self.assertFalse(json.loads(raw)["model_used"])
            answer.assert_not_called()
            self.assertEqual(json.loads(self.req("/api/status",cookie=self.cookie)[2])["remaining"],before)
            tokens=[]
            for _ in range(3):
                status,_,raw=self.req("/api/guide/ask",question,self.cookie);self.assertEqual(status,200,raw)
                data=json.loads(raw);self.assertTrue(data["model_used"]);tokens.append(data["token"])
            self.assertEqual(answer.call_count,3)
            after=json.loads(self.req("/api/status",cookie=self.cookie)[2])["remaining"]
            self.assertEqual(after["guide_ai"],0);self.assertEqual(after["105b"],before["105b"]-3)
            self.assertNotEqual(self.req("/api/guide/ask",question,self.cookie)[0],200);self.assertEqual(answer.call_count,3)
            other=self.req("/")[1]["Set-Cookie"].split(";")[0]
            audio={"token":tokens[0],"language":"en-IN","consent":True}
            self.assertEqual(self.req("/api/guide/speak",audio,other)[0],400)
            self.assertEqual(self.req("/api/guide/speak",{**audio,"token":"invalid"},self.cookie)[0],400)
            self.assertEqual(self.req("/api/guide/speak",{**audio,"consent":False},self.cookie)[0],400)
            tts.assert_not_called()
            self.assertEqual(self.req("/api/guide/speak",audio,self.cookie)[0],200)
            self.assertEqual(tts.call_count,1);self.assertEqual(tts.call_args.args[:2],(reply["message"],"en-IN"))
            self.assertEqual(json.loads(self.req("/api/status",cookie=other)[2])["remaining"]["guide_ai"],3)
    def test_prism_context_acknowledgement_is_scoped_and_does_not_consume_credits(self):
        goal={'goal':'Prepare a study plan with exam date unknown','mode':'prism'}
        with patch('sarvam.plan',side_effect=lambda g,k:demo_candidates(g)) as planner,patch('sarvam.critique',side_effect=lambda g,actions,k:{a.id:{'goal_fit':0.8,'needs_context':0.6 if a.id=='0' else 0.59} for a in actions}) as prism:
            s,_,body=self.req('/api/plan',goal,self.cookie);self.assertEqual(s,200,body)
            run=json.loads(body);rid=run['id'];payload={'run':rid,'action':'0','approve':True}
            before=json.loads(self.req('/api/status',cookie=self.cookie)[2])['remaining']
            for value in (None,False,1,'true'):
                s,_,body=self.req('/api/execute',{**payload,'context_acknowledged':value},self.cookie)
                self.assertEqual(s,400,body);self.assertIn(b'may be missing',body)
            s,_,body=self.req('/api/execute',payload,self.cookie);self.assertEqual(s,400,body)
            current=json.loads(self.req('/api/run/'+rid,cookie=self.cookie)[2])
            self.assertEqual(current['attempted'],[]);self.assertIsNone(current['receipt']);self.assertEqual(len(current['events']),1)
            s,_,body=self.req('/api/execute',{**payload,'approve':False,'context_acknowledged':True},self.cookie);self.assertEqual(s,400,body)
            s,_,body=self.req('/api/execute',{**payload,'context_acknowledged':True},self.cookie);self.assertEqual(s,200,body)
            saved=json.loads(body)
            self.assertTrue(saved['valid_chain']);self.assertTrue(saved['events'][1]['meta']['context_acknowledged'])
            self.assertEqual(saved['events'][2]['kind'],'verified')
            self.assertEqual(self.req(saved['receipt']['download'],cookie=self.cookie)[2],next(o for o in run['options'] if o['id']=='0')['content'].encode())
            self.assertEqual(json.loads(self.req('/api/status',cookie=self.cookie)[2])['remaining'],before)
            s,_,body=self.req('/api/plan',goal,self.cookie);self.assertEqual(s,200,body)
            rid2=json.loads(body)['id'];s,_,body=self.req('/api/execute',{'run':rid2,'action':'1','approve':True},self.cookie);self.assertEqual(s,200,body)
            self.assertNotIn('context_acknowledged',json.loads(body)['events'][1]['meta'])
            self.assertEqual((planner.call_count,prism.call_count),(2,2))

    def test_transliteration_is_bounded_and_explicit(self):
        payload={'text':'నమస్తే','source':'te-IN','target':'en-IN','consent':True}
        with patch('voice.transliterate',return_value={'text':'namaste'}) as convert:
            self.assertEqual(self.req('/api/voice/transliterate',{**payload,'consent':False},self.cookie)[0],400)
            self.assertEqual(self.req('/api/voice/transliterate',payload,self.cookie,origin='https://evil.test')[0],403)
            convert.assert_not_called()
            for _ in range(3):self.assertEqual(self.req('/api/voice/transliterate',payload,self.cookie)[0],200)
            self.assertEqual(convert.call_count,3)
            self.assertEqual(json.loads(self.req('/api/status',cookie=self.cookie)[2])['remaining']['translit'],97)

    def test_public_research_sources_are_preserved_in_artifact(self):
        sources=[{'title':'Ramanujan','url':'https://en.wikipedia.org/?curid=47717','summary':'Public background','source':'Wikipedia background','kind':'background'}]
        plan={'goal':'Prepare a useful project outline','mode':'prism','research_query':'Ramanujan','research_kind':'background','research_consent':True}
        with patch('research.lookup',return_value=sources) as lookup,patch('sarvam.plan',side_effect=lambda g,k,**kw:demo_candidates(g)) as model,patch('sarvam.critique',side_effect=lambda g,actions,k:{a.id:{'goal_fit':.8,'needs_context':.2} for a in actions}):
            self.assertEqual(self.req('/api/plan',{**plan,'research_consent':False},self.cookie)[0],400)
            lookup.assert_not_called();model.assert_not_called()
            s,h,b=self.req('/api/plan',plan,self.cookie);self.assertEqual(s,200,b);run=json.loads(b);self.assertEqual(run['research_sources'],sources)
            self.assertIn(sources[0]['url'],run['options'][0]['content']);self.assertEqual(model.call_args.kwargs['sources'],sources)
            s,h,b=self.req('/api/execute',{'run':run['id'],'action':run['options'][0]['id'],'approve':True},self.cookie);self.assertEqual(s,200,b)
            s,h,b=self.req('/api/artifact/'+run['id']+'/'+run['options'][0]['id'],cookie=self.cookie);self.assertEqual(s,200);self.assertIn(sources[0]['url'].encode(),b)

    def test_atomic_global_limit_persists(self):
        q=Quota(self.root/'global.sqlite')
        def attempt(i):
            try:q.reserve(str(i),'saaras');return 1
            except ValueError:return 0
        self.assertEqual(MAX_RESERVED_MILLI,300_000)
        with patch('limited_live.MAX_RESERVED_MILLI',20_000):
            with ThreadPoolExecutor(max_workers=8) as p: self.assertEqual(sum(p.map(attempt,range(50))),20)
            with self.assertRaises(ValueError):Quota(self.root/'global.sqlite').reserve('new','saaras')
            self.assertEqual(q.remaining('new')['105b'],0)
    def test_shared_reservation_mixed_costs_and_existing_usage(self):
        q=Quota(self.root/'mixed.sqlite')
        with patch('limited_live.MAX_RESERVED_MILLI',90_000):
            for _ in range(10):q.reserve('old','105b')
        # The budget increase preserves existing rows and is shared by all browsers.
        with patch('limited_live.MAX_RESERVED_MILLI',15_500):
            self.assertEqual(q.remaining('a')['105b'],5)
            q.reserve('a','translit');q.reserve('a','bulbul');q.reserve('b','saaras')
            self.assertEqual(q.remaining('a')['105b'],0)
            self.assertEqual(q.remaining('b')['translit'],0)
            with self.assertRaises(ValueError):q.reserve('c','105b')
            self.assertEqual(Quota(self.root/'mixed.sqlite').remaining('c')['105b'],0)
    def test_zero_cost_research_stays_bounded(self):
        q=Quota(self.root/'research.sqlite');q.reserve('a','research');q.reserve('a','research')
        with self.assertRaises(ValueError):q.reserve('a','research')
        for i in range(18):q.reserve(str(i),'research')
        with self.assertRaises(ValueError):q.reserve('b','research')
        self.assertEqual(q.remaining('b')['research'],0)
        self.assertEqual(q.remaining('b')['105b'],300)
    def test_deadline_disables_calls(self):
        self.app=make_wsgi(ORIGIN,self.root/'quota.sqlite',self.key,self.root/'other',clock=lambda:END+1)
        self.assertEqual(self.req('/api/status')[0],200);self.assertFalse(json.loads(self.req('/api/status')[2])['live_available'])
