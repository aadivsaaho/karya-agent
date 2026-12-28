"""Optional, explicitly bounded public Sarvam evaluation; default is no-key demo.

Quota is conservative reservation against documented end-of-year pricing, not a
provider-side spend limit. Every attempted provider call counts; no retries.
"""
from __future__ import annotations
import hashlib, io, json, os, re, sqlite3, stat, struct, tempfile, threading, time
from datetime import datetime, timezone
from email.message import Message
from http.client import responses
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import urlsplit
from public_demo import DemoHandler, SessionPool, STATIC_FILES, TOKEN, COOKIE
from server import Handler, STATIC, log_plan_failure
from voice import decode_recording
from result_translation import MAX_SOURCE
from demo_playback import serve_playback

END = datetime(2026,12,29,18,30,tzinfo=timezone.utc).timestamp()
RESERVE = {'saaras':1000,'105b':1000,'prism':1000,'bulbul':1500,'translit':3000,'research':0,'guide_ai':1000}
MAX_RESEARCH_PER_SESSION = 2
MAX_RESEARCH_TOTAL = 20
MAX_GUIDE_AI_PER_SESSION = 3
MAX_RESERVED_MILLI = 300_000
KEY_LOCK=threading.RLock()

class Quota:
    def __init__(self,path):
        self.path=Path(path);self.path.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
        with sqlite3.connect(self.path) as c:
            c.execute('CREATE TABLE IF NOT EXISTS reservations (session TEXT, model TEXT, cost INTEGER)')
        self.path.chmod(0o600)
    def reserve(self,session,model):
        if model not in RESERVE:raise ValueError('Unapproved provider')
        sid=hashlib.sha256(session.encode()).hexdigest()
        with sqlite3.connect(self.path,timeout=5) as c:
            c.execute('BEGIN IMMEDIATE')
            if model=='research':
                n=c.execute('SELECT count(*) FROM reservations WHERE session=? AND model=?',(sid,model)).fetchone()[0]
                all_n=c.execute('SELECT count(*) FROM reservations WHERE model=?',(model,)).fetchone()[0]
                if n>=MAX_RESEARCH_PER_SESSION or all_n>=MAX_RESEARCH_TOTAL:raise ValueError('Public research lookup limit reached. Use local demo.')
            if model=='guide_ai' and c.execute('SELECT count(*) FROM reservations WHERE session=? AND model=?',(sid,model)).fetchone()[0]>=MAX_GUIDE_AI_PER_SESSION:raise ValueError('Guide AI question limit reached. Use fixed guide answers.')
            total=c.execute('SELECT coalesce(sum(cost),0) FROM reservations').fetchone()[0]
            if total+RESERVE[model]>MAX_RESERVED_MILLI:raise ValueError('Public live test budget reached. Use local demo.')
            c.execute('INSERT INTO reservations VALUES(?,?,?)',(sid,model,RESERVE[model]))
    def remaining(self,session):
        sid=hashlib.sha256(session.encode()).hexdigest()
        with sqlite3.connect(self.path,timeout=5) as c:
            total=c.execute('SELECT coalesce(sum(cost),0) FROM reservations').fetchone()[0]
            remaining=max(0,MAX_RESERVED_MILLI-total)
            research=max(0,min(MAX_RESEARCH_PER_SESSION-c.execute("SELECT count(*) FROM reservations WHERE session=? AND model='research'",(sid,)).fetchone()[0],MAX_RESEARCH_TOTAL-c.execute("SELECT count(*) FROM reservations WHERE model='research'").fetchone()[0]))
            values={m:remaining//cost if cost else research for m,cost in RESERVE.items()}
            values['guide_ai']=max(0,min(values['guide_ai'],MAX_GUIDE_AI_PER_SESSION-c.execute("SELECT count(*) FROM reservations WHERE session=? AND model='guide_ai'",(sid,)).fetchone()[0]))
            return values

class MeteredStore:
    def __init__(self,store,quota,session,route):self.store,self.quota,self.session,self.route,self.index=store,quota,session,route,0
    def __getattr__(self,k):return getattr(self.store,k)
    def reserve_research(self):self.quota.reserve(self.session,"research")
    def reserve_call(self,*args):
        models={'/api/voice/transcribe':['saaras'],'/api/voice/speak':['bulbul'],'/api/voice/guide':['bulbul'],'/api/guide/ask':['guide_ai'],'/api/guide/speak':['bulbul'],'/api/voice/transliterate':['translit'],'/api/plan':['105b','prism'],'/api/result/translate':['105b']}.get(self.route,[])
        if self.index>=len(models):raise ValueError('Unexpected provider call blocked')
        self.quota.reserve(self.session,models[self.index]);self.index+=1


def strict_pcm(payload):
    raw,mime,lang=decode_recording(payload)
    # Exactly canonical PCM16 mono at 16 kHz; no extra chunks/duration tricks.
    if mime!='audio/wav' or len(raw)<46:raise ValueError('Live recording must be short canonical WAV')
    riff,filesize,waveid,fmt,fmtsize,kind,ch,rate,byte_rate,align,bits,data,sz=struct.unpack('<4sI4s4sIHHIIHH4sI',raw[:44])
    if (riff,waveid,fmt,fmtsize,kind,ch,rate,byte_rate,align,bits,data)!=(b'RIFF',b'WAVE',b'fmt ',16,1,1,16000,32000,2,16,b'data') or filesize!=len(raw)-8 or sz!=len(raw)-44 or sz%2 or not 2<=sz<=30*32000:
        raise ValueError('Live recordings must be PCM16 mono, at most 30 seconds')


def read_key(path):
    if not path:return None
    try:
        p=Path(path);s=p.stat()
        if not stat.S_ISREG(s.st_mode) or s.st_mode & 0o077 or s.st_size>512 or p.is_symlink():return None
        value=p.read_text().strip()
        return value if value and 12<=len(value)<=400 and not any(x.isspace() for x in value) else None
    except (OSError,UnicodeError):return None

EVIDENCE='''<p><a href="https://github.com/aadivsaaho/karya-agent#readme">Source, setup and evidence ↗</a> · <a href="https://github.com/aadivsaaho/karya-agent/actions/runs/51940191603">Actual 105B proof ↗</a> · <a href="https://github.com/aadivsaaho/karya-agent/actions/runs/51935885477">Three-language speech proof ↗</a> · <a href="https://github.com/aadivsaaho/karya-agent/blob/main/evidence/KARYA_Verified_Progress_Demo.mp4">Working demo video ↗</a></p>'''

class LimitedHandler(DemoHandler):
    def active(self):return self.server.clock()<END and bool(read_key(self.server.key_file))
    def send(self,code,data,ctype,headers=None):
        # Make microphone available only on the live-enabled page. Voice consent UI still applies.
        extra={'Referrer-Policy':'no-referrer','Permissions-Policy':'microphone=(self), camera=(), geolocation=()','X-Robots-Tag':'noindex, nofollow','X-Frame-Options':'DENY','Strict-Transport-Security':'max-age=86400'}
        if ctype.startswith('text/html') and b'<main>' in data:
            if self.active():
                notice='<aside class="public-notice" role="note"><strong> LIMITED LIVE SARVAM EVALUATION</strong><p>Live AI is available for repeated use while the shared 300-credit reservation budget lasts. The displayed estimates are shared, not a personal allowance. Do not enter private data. Voice clips are limited to 30 seconds and sent only after explicit consent. Local demo is free and remains available.</p><p id="limitedQuota" role="status">Checking live test availability…</p>'+EVIDENCE+'</aside>'
                data=data.replace(b'<main>',b'<main>'+notice.encode(),1).replace(b'Local demo \xc2\xb7 No key needed',b'Limited live evaluation')
                data=data.replace(b'<option value="prism">',b'<option value="prism" selected>')
                data=data.replace(b'<option value="live">',b'<option value="live" disabled>')
                data=data.replace(b'Record up to 20 seconds',b'Record up to 30 seconds')
            else:
                data=data.replace(b'</aside>',EVIDENCE.encode()+b'</aside>',1)
                extra['Permissions-Policy']='microphone=(), camera=(), geolocation=()'
        Handler.send(self,code,data,ctype,{**extra,**(headers or {})})
    def do_GET(self):
        path=urlsplit(self.path).path
        if not self.allowed():return self.json(403,{'error':'Invalid demo origin'})
        if path=='/api/status' and self.active():
            remaining=self.server.quota.remaining(self.cookie_key()) if self.cookie_key() else {m:0 for m in RESERVE}
            return self.json(200,{'public_demo':True,'limited_live':True,'live_available':True,'voice_available':True,'transliteration_available':True,'translation_available':True,'translation_max_source_chars':MAX_SOURCE,'remaining':remaining,'max_options':4})
        if path=='/' and self.active():
            try:
                k,new=self.server.sessions.session(self.cookie_key()); headers={}
                if new:headers['Set-Cookie']=f'{COOKIE}={k}; Path=/; HttpOnly; Secure; SameSite=Strict; Max-Age={self.server.sessions.ttl}'
                html=(STATIC/'index.html').read_text().replace('<body>','<body class="limited-live">',1)
                return self.send(200,html.encode(),'text/html; charset=utf-8',headers)
            except ValueError:return self.json(503,{'error':'Demo busy. Try again later.'})
        return super().do_GET()
    def do_POST(self):
        if not self.active():return super().do_POST()
        if not self.allowed(post=True):return self.json(403,{'error':'Invalid demo origin'})
        if self.path not in {'/api/plan','/api/execute','/api/voice/transcribe','/api/voice/speak','/api/voice/guide','/api/guide/ask','/api/guide/speak','/api/voice/transliterate','/api/result/translate'}:return self.json(403,{'error':'Unsupported endpoint'})
        try:
            b=Handler.body(self,1400000 if self.path=='/api/voice/transcribe' else 18000)
            if self.path=='/api/voice/transcribe':strict_pcm(b)
            if self.path=='/api/plan' and b.get('mode')=='live':raise ValueError('Choose 105B + Prism or Local demo')
            self.body=lambda *args:b
            sk=self.cookie_key()
            with self.server.sessions.use(sk,post=True) as store:
                self.server=SimpleNamespace(**vars(self.server));self.server.store=MeteredStore(store,self.server.quota,sk,self.path)
                with KEY_LOCK:
                    key=read_key(self.server.key_file)
                    if not key or self.server.clock()>=END:return self.json(403,{'error':'Live test unavailable. Use local demo.'})
                    old=os.environ.get('SARVAM_API_KEY');os.environ['SARVAM_API_KEY']=key
                    try:return Handler.do_POST(self)
                    finally:
                        if old is None:os.environ.pop('SARVAM_API_KEY',None)
                        else:os.environ['SARVAM_API_KEY']=old
        except (ValueError,TypeError,KeyError,struct.error):return self.json(400,{'error':'Invalid or oversized request. Use a short reviewed goal or 30-second recording.'})
        except LookupError:return self.json(401,{'error':'Session expired. Reload the page.'})
        except OverflowError:return self.json(429,{'error':'Session limit reached. Use local demo.'})
        except (OSError,sqlite3.Error):
            if self.path=='/api/plan':log_plan_failure(503,{'category':'service_unavailable'})
            return self.json(503,{'error':'Live test temporarily unavailable.'})

class Transport(LimitedHandler):
    def send_response(self,code,message=None):self.result_code=code;self.result_headers=[]
    def send_header(self,k,v):self.result_headers.append((k,str(v)))
    def end_headers(self):pass

def make_wsgi(origin,quota_path,key_file=None,root=None,clock=time.time):
    if not re.fullmatch(r'https://[a-z0-9-]+\.pythonanywhere\.com',origin):raise ValueError('Exact HTTPS host required')
    temp=tempfile.TemporaryDirectory(prefix='karya-limited-') if root is None else None
    server=SimpleNamespace(origin=origin,external_host=origin.removeprefix('https://'),cookie_name=COOKIE,sessions=SessionPool(temp.name if temp else root),quota=Quota(quota_path),key_file=key_file,clock=clock)
    def app(e,start):
        playback=serve_playback(e,start,origin)
        if playback is not None:return playback
        h=object.__new__(Transport);h.server=server;h.path=e.get('PATH_INFO','/')
        if e.get('QUERY_STRING'):h.path+='?'+e['QUERY_STRING']
        h.command=e.get('REQUEST_METHOD','GET');h.headers=Message()
        for k,v in e.items():
            if k.startswith('HTTP_'):h.headers[k[5:].replace('_','-')]=str(v)
        for k in ('CONTENT_TYPE','CONTENT_LENGTH'):
            if e.get(k):h.headers[k.replace('_','-')]=str(e[k])
        h.rfile=e['wsgi.input'];h.wfile=io.BytesIO()
        if h.command=='GET':h.do_GET()
        elif h.command=='POST':h.do_POST()
        else:h.json(405,{'error':'Method not allowed'})
        start(f'{h.result_code} {responses[h.result_code]}',h.result_headers)
        return [h.wfile.getvalue()]
    app._temporary_root=temp
    return app
