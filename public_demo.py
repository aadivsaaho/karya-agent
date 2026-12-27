"""Public zero-credit demo. No provider endpoints are reachable in this service."""
import os, re, json, tempfile, threading, time, secrets, shutil
from contextlib import contextmanager
from http.cookies import SimpleCookie, CookieError
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from server import Handler, Store, STATIC
from engine import string, demo_candidates
from scripts.structured_workshop import UserReviewedWorkshop, demo_workshop

TOKEN = re.compile(r"[0-9a-f]{32}\Z")
COOKIE = "__Host-karya-demo"
STATIC_FILES = {
    "/style.css":("style.css","text/css"), "/app.js":("app.js","text/javascript"), "/action.js":("action.js","text/javascript"),"/locale.js":("locale.js","text/javascript"),"/context.js":("context.js","text/javascript"),"/pdf.js":("pdf.js","text/javascript"),
    "/mark.svg":("mark.svg","image/svg+xml"),"/motif.svg":("motif.svg","image/svg+xml"),
    "/arch.svg":("arch.svg","image/svg+xml"),"/diya.svg":("diya.svg","image/svg+xml"),
    "/fonts/Manrope-Regular.ttf":("fonts/Manrope-Regular.ttf","font/ttf"),
    "/fonts/Manrope-Bold.ttf":("fonts/Manrope-Bold.ttf","font/ttf"),
}

class SessionPool:
    """Bounded ephemeral stores; expired sessions cannot read old artifacts."""
    def __init__(self, root, limit=64, ttl=3600, max_posts=32):
        self.root=Path(root); self.root.mkdir(parents=True,exist_ok=True)
        self.limit=limit;self.ttl=ttl;self.max_posts=max_posts
        self.rows={};self.lock=threading.RLock()
    def prune(self):
        now=time.monotonic()
        for key,row in tuple(self.rows.items()):
            if now>=row["expires"] and not row["active"]:
                shutil.rmtree(self.root/key,ignore_errors=True);del self.rows[key]
    def session(self, key):
        with self.lock:
            self.prune()
            row=self.rows.get(key)
            if row and time.monotonic()<row["expires"]:return key,False
            if len(self.rows)>=self.limit:raise ValueError("Demo busy. Try again later.")
            key=secrets.token_hex(16)
            self.rows[key]={"store":Store(self.root/key),"expires":time.monotonic()+self.ttl,"active":0,"posts":0}
            return key,True
    @contextmanager
    def use(self,key,post=False):
        with self.lock:
            self.prune()
            row=self.rows.get(key)
            if not row or time.monotonic()>=row["expires"]:raise LookupError("Demo session expired. Reload to start again.")
            if post:
                if row["posts"]>=self.max_posts:raise OverflowError("Demo session limit reached; download your work and return later.")
                row["posts"]+=1
            row["active"]+=1
        try:yield row["store"]
        finally:
            with self.lock:row["active"]-=1;self.prune()

class PublicServer(ThreadingHTTPServer):
    daemon_threads=True
    def __init__(self,*args,**kwargs):
        self.slots=threading.BoundedSemaphore(16);self.last_prune=0
        super().__init__(*args,**kwargs)
    def service_actions(self):
        if time.monotonic()-self.last_prune>=30:
            with self.sessions.lock:self.sessions.prune()
            self.last_prune=time.monotonic()
    def get_request(self):
        sock,address=super().get_request();sock.settimeout(10);return sock,address
    def process_request(self,request,client_address):
        if not self.slots.acquire(blocking=False):
            self.shutdown_request(request);return
        try:super().process_request(request,client_address)
        except BaseException:self.slots.release();raise
    def process_request_thread(self,request,client_address):
        try:super().process_request_thread(request,client_address)
        finally:self.slots.release()

class DemoHandler(Handler):
    server_version="KARYA-demo"
    def allowed(self,post=False):
        return self.headers.get("Host")==self.server.external_host and (
            self.headers.get("Origin")==self.server.origin if post
            else self.headers.get("Origin") in {None,self.server.origin})
    def send(self,code,data,ctype,headers=None):
        extra={"Referrer-Policy":"no-referrer","Permissions-Policy":"microphone=(), camera=(), geolocation=()",
               "X-Robots-Tag":"noindex, nofollow","X-Frame-Options":"DENY"}
        if self.server.origin.startswith("https://"):extra["Strict-Transport-Security"]="max-age=86400"
        super().send(code,data,ctype,{**extra,**(headers or {})})
    def cookie_key(self):
        try:
            cookies=SimpleCookie(self.headers.get("Cookie",""))
            key=cookies.get(self.server.cookie_name)
            value=key.value if key else ""
            return value if TOKEN.fullmatch(value) else ""
        except CookieError:return ""
    def do_GET(self):
        path=urlsplit(self.path).path
        if not self.allowed():return self.json(403,{"error":"Invalid demo origin"})
        try:
            if path=="/health":return self.json(200,{"ok":True,"public_demo":True})
            if path=="/":
                key,new=self.server.sessions.session(self.cookie_key())
                headers={}
                if new:
                    secure="; Secure" if self.server.origin.startswith("https://") else ""
                    headers["Set-Cookie"]=f"{self.server.cookie_name}={key}; Path=/; HttpOnly; SameSite=Strict; Max-Age={self.server.sessions.ttl}{secure}"
                html=(STATIC/"index.html").read_text()
                html=html.replace('<body>','<body class="public-demo">',1)
                html=html.replace('<option value="live">','<option value="live" disabled>').replace('<option value="prism">','<option value="prism" disabled>')
                html=html.replace('<main>','<main><aside class="public-notice" role="note"><strong>PUBLIC INTERACTIVE DEMO · NO API CREDITS</strong><p>Try the real approval and file-verification workflow using sample goals, not private information. Planning is deterministic here; live Sarvam and microphone are disabled. Download files before leaving; sessions expire within an hour and may reset on restart.</p><a href="https://github.com/aadivsaaho/karya-agent/pull/3" rel="noreferrer">Live Sarvam verification evidence ↗</a></aside>',1)
                html=html.replace('Local demo · No key needed','Public demo · No key or microphone').replace('<span>Powered by</span> <strong>Sarvam India</strong>','<span>Sarvam AI integration</span> <strong>Offline preview</strong>')
                return self.send(200,html.encode(),"text/html; charset=utf-8",headers)
            if path in STATIC_FILES:
                name,ctype=STATIC_FILES[path];return self.send(200,(STATIC/name).read_bytes(),ctype)
            if path=="/api/status":return self.json(200,{"public_demo":True,"live_available":False,"voice_available":False,"max_options":4})
            m=re.fullmatch(r"/api/(run|audit)/([0-9a-f]{32})",path)
            a=re.fullmatch(r"/api/artifact/([0-9a-f]{32})/([0-3])",path)
            if m or a:
                with self.server.sessions.use(self.cookie_key()) as store:
                    if a:return self.send(200,store.artifact(*a.groups()),"text/markdown; charset=utf-8",{"Content-Disposition":'attachment; filename="karya-artifact.md"'})
                    kind,rid=m.groups()
                    if kind=="run":return self.json(200,store.get_run(rid))
                    return self.send(200,json.dumps(store.audit(rid),indent=2).encode(),"application/json",{"Content-Disposition":'attachment; filename="karya-audit.json"'})
            return self.json(404,{"error":"Not found"})
        except LookupError:return self.json(401,{"error":"Demo session expired. Reload to start again."})
        except (ValueError,OSError):return self.json(404 if path!="/" else 503,{"error":"Demo unavailable or artifact not found"})
    def do_POST(self):
        if not self.allowed(post=True):return self.json(403,{"error":"Invalid demo origin"})
        if self.path not in {"/api/plan","/api/execute"}:return self.json(403,{"error":"Public demo does not access Sarvam or record audio"})
        try:
            if self.headers.get("Transfer-Encoding"):raise ValueError("Unsupported request encoding")
            b=self.body()
            with self.server.sessions.use(self.cookie_key(),post=True) as store:
                if self.path=="/api/plan":
                    if b.get("mode")!="demo" or b.get("intent_source","text")!="text":
                        return self.json(403,{"error":"Public mode supports local text demo only"})
                    goal=string(b.get("goal"),2000)
                    reviewed=None
                    if "workshop_review" in b:
                        reviewed=UserReviewedWorkshop.from_request(b["workshop_review"])
                        if reviewed.goal_conflicts(goal):raise ValueError("Goal contradicts reviewed workshop details; edit and reconfirm")
                    actions=demo_workshop(reviewed)[0] if reviewed else demo_candidates(goal)
                    return self.json(200,store.create(goal,"demo",actions,workshop_review=vars(reviewed) if reviewed else None))
                rid=b.get("run");choice=b.get("action")
                if not isinstance(rid,str) or not TOKEN.fullmatch(rid) or choice not in {"0","1","2","3"}:raise ValueError("Unknown demo run or action")
                return self.json(200,store.execute(rid,choice,b.get("approve"),b.get("fail_demo") is True))
        except LookupError:return self.json(401,{"error":"Demo session expired. Reload to start again."})
        except OverflowError:return self.json(429,{"error":"Demo session limit reached. Try again later."})
        except (ValueError,TypeError,KeyError):return self.json(400,{"error":"Invalid, unapproved or expired demo request"})
        except OSError:return self.json(500,{"error":"Demo storage unavailable"})

def make_public_server(port,origin,root,bind="127.0.0.1",**limits):
    u=urlsplit(origin)
    if not u.hostname or u.username or u.password or u.path or u.query or u.fragment or (u.scheme!="https" and not (u.scheme=="http" and u.hostname in {"127.0.0.1","localhost"} and bind=="127.0.0.1")):
        raise ValueError("Public origin must be an exact HTTPS origin")
    server=PublicServer((bind,port),DemoHandler)
    if u.scheme=="http" and u.port==0:origin=f"http://{u.hostname}:{server.server_address[1]}";u=urlsplit(origin)
    server.external_host=u.netloc;server.origin=origin
    server.cookie_name=COOKIE if u.scheme=="https" else "karya-demo-local"
    server.sessions=SessionPool(root,**limits)
    return server

if __name__=="__main__":
    host=os.environ.get("RENDER_EXTERNAL_HOSTNAME","")
    if not re.fullmatch(r"[a-z0-9-]+\.onrender\.com",host):raise SystemExit("Refusing public bind without exact Render hostname")
    if os.getenv("SARVAM_API_KEY"):raise SystemExit("Public demo must not have a Sarvam API key")
    with tempfile.TemporaryDirectory(prefix="karya-public-demo-") as root:
        srv=make_public_server(int(os.environ.get("PORT","10000")),"https://"+host,root,bind="0.0.0.0")
        try:srv.serve_forever()
        finally:srv.server_close()
