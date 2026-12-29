"""Local KARYA server; no third-party framework needed."""
from __future__ import annotations
import argparse, json, os, re, secrets, sqlite3, sys, threading, time
from datetime import datetime,timezone
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
from engine import Action, append_event, verify_chain, digest, rank, demo_candidates, string, apply_critique
import sarvam, voice, research, result_translation, guide_ai
from dataclasses import replace

ROOT=Path(__file__).resolve().parent
STATIC=ROOT/"static"
DATA=Path(os.environ.get("KARYA_DATA",str(ROOT/"data"))).resolve()
CRITICAL_REVIEW_KEYS=frozenset({"quantity","time","budget","context","output"})

# A failure-only operational signal. Never log goal, provider response text,
# diagnostic details, completion/request/session IDs, credentials or headers.
_PLAN_FAILURE_CATEGORIES=frozenset({
    "provider_error","http_error","transport_error","missing_key","oversized_response",
    "invalid_schema","invalid_envelope","invalid_content","invalid_json","invalid_drafts",
    "token_cap","filtered","unexpected_finish","refusal_or_tool_call","format_contract",
    "deadline_contract","feasibility_contract","local_operation","service_unavailable",
})

def log_plan_failure(status,diagnostics=None):
    d=diagnostics if isinstance(diagnostics,dict) else {}
    value=d.get("category")
    category=value if isinstance(value,str) and value in _PLAN_FAILURE_CATEGORIES else "unknown"
    upstream=d.get("http_status")
    upstream=upstream if type(upstream) is int and 400<=upstream<=599 else "-"
    status=status if type(status) is int and status in (500,502,503) else "-"
    try:
        print(f"KARYA_PLAN_FAILURE step=plan status={status} category={category} upstream_http={upstream}",file=sys.stderr,flush=True)
    except (OSError,ValueError):pass


def validate_critical_review(value):
    """Client-declared human review, never automatic recognition accuracy."""
    if not isinstance(value,dict) or set(value)!=CRITICAL_REVIEW_KEYS or any(v not in ("verified","not_applicable") for v in value.values()):
        raise ValueError("Confirm all five critical-detail categories before planning")
    return {k:value[k] for k in sorted(CRITICAL_REVIEW_KEYS)}


def corroborated_result_language(run,source):
    """Only known templates or requested native locale with script evidence.
    Metadata alone represents a request, not the actual saved document's
    language. Never infer English from Roman-script text.
    """
    meta=run["events"][0]["meta"]
    workshop=meta.get("workshop_review") or {}
    requested=meta.get("output_language") or workshop.get("language")
    if run["mode"]=="demo":
        from engine import english_workshop_candidates,telugu_workshop_candidates
        for lang,candidates in (("en-IN",english_workshop_candidates),("te-IN",telugu_workshop_candidates)):
            if any(action.content==source for action in candidates()):return lang
        if workshop:
            from scripts.structured_workshop import UserReviewedWorkshop,demo_workshop
            try:
                reviewed=UserReviewedWorkshop.from_request(workshop)
                candidates,_=demo_workshop(reviewed)
                if any(action.content==source for action in candidates):return reviewed.language
            except (ValueError,TypeError):pass
        return None
    return result_translation.corroborated_native_language(source,requested)


class Store:
    def __init__(self,path):
        self.path=Path(path)
        self.path.mkdir(parents=True,exist_ok=True)
        self.db=self.path/"state.sqlite3"
        self.lock=threading.RLock()
        with self.connect() as c:
            c.executescript("CREATE TABLE IF NOT EXISTS runs (id TEXT PRIMARY KEY, payload TEXT NOT NULL); CREATE TABLE IF NOT EXISTS outcomes(tool TEXT PRIMARY KEY,success INTEGER NOT NULL,failure INTEGER NOT NULL); CREATE TABLE IF NOT EXISTS calls(day TEXT PRIMARY KEY,count INTEGER NOT NULL); CREATE TABLE IF NOT EXISTS voice_calls(day TEXT PRIMARY KEY,count INTEGER NOT NULL); CREATE TABLE IF NOT EXISTS result_previews(run TEXT NOT NULL, source_sha TEXT NOT NULL, language TEXT NOT NULL, content TEXT NOT NULL, PRIMARY KEY(run,source_sha,language));")
    def connect(self):
        return sqlite3.connect(self.db,timeout=5)
    def memory(self):
        with self.connect() as c:
            return {r[0]:{"success":r[1],"failure":r[2]} for r in c.execute("SELECT * FROM outcomes")}
    def reserve_call(self, max_calls=10, voice_cap=None):
        day=datetime.now(timezone.utc).date().isoformat()
        with self.lock,self.connect() as c:
            current=c.execute('SELECT count FROM calls WHERE day=?',(day,)).fetchone()
            if current and current[0]>=max_calls: raise ValueError('Daily API call cap reached. Use local demo mode.')
            if voice_cap is not None:
                v=c.execute("SELECT count FROM voice_calls WHERE day=?",(day,)).fetchone()
                if v and v[0]>=voice_cap: raise ValueError("Daily voice attempt cap reached. Use text mode.")
                c.execute("INSERT INTO voice_calls VALUES(?,1) ON CONFLICT(day) DO UPDATE SET count=count+1",(day,))
            c.execute('INSERT INTO calls VALUES(?,1) ON CONFLICT(day) DO UPDATE SET count=count+1',(day,))
    def get_run(self,rid):
        with self.connect() as c: data=self.load(c,rid)
        return self.public(data)
    def record(self,c,tool,ok):
        c.execute("INSERT INTO outcomes VALUES(?,?,?) ON CONFLICT(tool) DO UPDATE SET success=success+excluded.success,failure=failure+excluded.failure",(tool,int(ok),int(not ok)))
    def create(self,goal,mode,actions,critique=None,warning=None,intent_source="text",critical_review=None,workshop_review=None,output_language="auto",research_sources=None,research_topic=None):
        rid=secrets.token_hex(16)
        data={"id":rid,"goal":goal,"mode":mode,"options":rank(actions,self.memory()),"events":[],"attempted":[],"receipt":None,"critique":critique,"warning":warning}
        if critique:
            for option in data["options"]:option["prism"]=critique[option["id"]]
        meta={"candidates":len(actions),"mode":mode,"prism_reviewed":bool(critique),"intent_source":intent_source,"transcript_reviewed":intent_source=="voice"}
        if intent_source=="voice":meta["critical_review"]=validate_critical_review(critical_review)
        if workshop_review is not None:meta["workshop_review"]=workshop_review
        if output_language!="auto":meta["output_language"]=output_language
        if research_sources:meta["research_sources"]=research_sources;data["research_sources"]=research_sources
        if research_topic:meta["research_topic"]=research_topic
        self.event(data,"planned",meta)
        with self.connect() as c:
            c.execute("INSERT INTO runs VALUES(?,?)",(rid,json.dumps(data,ensure_ascii=False)))
        return self.public(data)
    def event(self,data,kind,meta):
        append_event(data["events"],{"kind":kind,"time":datetime.now(timezone.utc).isoformat(),"meta":meta})
    def public(self,data):
        valid=verify_chain(data["events"])
        source_language=None
        if valid and data.get("receipt"):
            last=data["events"][-1]
            approved=next((o for o in data["options"] if o["id"]==last.get("meta",{}).get("action")),None)
            if last.get("kind")=="verified" and approved and digest(approved["content"].encode())==data["receipt"]["sha256"]==last["meta"].get("sha256"):
                source_language=corroborated_result_language(data,approved["content"])
        return {**data,"source_language":source_language,"valid_chain":valid,"head":data["events"][-1]["hash"],"memory":self.memory()}
    def load(self,c,rid):
        row=c.execute("SELECT payload FROM runs WHERE id=?",(rid,)).fetchone()
        if not row: raise ValueError("Run not found")
        return json.loads(row[0])
    def update(self,c,data):
        c.execute("UPDATE runs SET payload=? WHERE id=?",(json.dumps(data,ensure_ascii=False),data["id"]))
    def execute(self,rid,choice,approve,fail_demo=False,context_acknowledged=False):
        if approve is not True: raise ValueError("Explicit approval required")
        with self.lock,self.connect() as c:
            run=self.load(c,rid)
            if not verify_chain(run["events"]): raise ValueError("Audit verification failed")
            if run["receipt"] is not None: raise ValueError("This run has completed; create another plan.")
            if choice in run["attempted"]: raise ValueError("Already attempted")
            option=next((o for o in run["options"] if o["id"]==choice),None)
            if not option: raise ValueError("Unknown action")
            if fail_demo and run["mode"]!="demo": raise ValueError("Failure injection is demo-only")
            needs_context=bool(option.get("prism") and option["prism"]["needs_context"]>=0.6)
            if needs_context and context_acknowledged is not True:
                raise ValueError("Important details may be missing. Acknowledge saving an incomplete draft or edit the task.")
            run["attempted"].append(choice)
            approved={"action":choice,"tool":option["tool"]}
            if needs_context:approved["context_acknowledged"]=True
            self.event(run,"approved",approved)
            payload=option["content"].encode()
            artifact=self.path/f"{rid}-{choice}.md"
            try:
                if fail_demo: raise OSError("Explicit demonstration failure")
                with artifact.open("xb") as f: f.write(payload)
                actual=artifact.read_bytes()
                if not actual or digest(actual)!=digest(payload): raise OSError("Artifact mismatch")
                receipt={"name":f"karya-{choice}.md","sha256":digest(actual),"bytes":len(actual),"verification":"Byte-for-byte readback matched approved content","download":f"/api/artifact/{rid}/{choice}"}
                run["receipt"]=receipt
                self.event(run,"verified",{"action":choice,"sha256":receipt["sha256"],"size":receipt["bytes"]})
                self.record(c,option["tool"],True)
            except OSError:
                self.event(run,"failed",{"action":choice,"simulated":bool(fail_demo),"reason":"Artifact creation failed; no successful outcome recorded"})
                # Do not train memory using artificially injected failure.
                if not fail_demo: self.record(c,option["tool"],False)
                available=[o for o in run["options"] if o["id"] not in run["attempted"]]
                if available:
                    # Re-evaluate only the remaining routes, at one-step horizon:
                    # a failed or already tried route must not inflate a fallback.
                    remaining=[Action(**{k:o[k] for k in Action.__dataclass_fields__}) for o in available]
                    recovery=rank(remaining,horizon=1)
                    suggested=recovery[0]
                    self.event(run,"replanned",{"recommended":suggested["id"],"approval_required":True,
                                               "recovery_utility":suggested["immediate_utility"],
                                               "positive_expected_utility":suggested["immediate_utility"]>0})
            self.update(c,run)
        return self.public(run)
    def audit(self,rid):
        with self.connect() as c: data=self.load(c,rid)
        if not verify_chain(data["events"]): raise ValueError("Broken audit chain")
        return {"version":1,"run_id":rid,"events":data["events"],"head":data["events"][-1]["hash"],"receipt":data["receipt"]}
    def artifact(self,rid,choice):
        with self.connect() as c: run=self.load(c,rid)
        if not run["receipt"] or run["receipt"]["download"]!=f"/api/artifact/{rid}/{choice}":
            raise ValueError("No verified artifact")
        path=self.path/f"{rid}-{choice}.md"
        raw=path.read_bytes()
        if digest(raw)!=run["receipt"]["sha256"]: raise ValueError("Artifact integrity check failed")
        return raw

    def result_preview(self,rid,language,key,reserve):
        """Translate only the receipt-backed current artifact, preserving its bytes and audit."""
        if not isinstance(rid,str) or not re.fullmatch(r"[0-9a-f]{32}",rid) or language not in result_translation.LANGUAGES:
            raise ValueError("Unknown result or unsupported language")
        with self.lock,self.connect() as c:
            run=self.load(c,rid)
            if not verify_chain(run["events"]) or not run.get("receipt"):
                raise ValueError("Approve and save a verified result before changing its language")
            receipt=run["receipt"]
            match=re.fullmatch(r"/api/artifact/([0-9a-f]{32})/([0-3])",receipt.get("download",""))
            event=run["events"][-1]
            if (not match or match[1]!=rid or event.get("kind")!="verified" or
                event.get("meta",{}).get("action")!=match[2] or
                event.get("meta",{}).get("sha256")!=receipt.get("sha256") or
                event.get("meta",{}).get("size")!=receipt.get("bytes")):
                raise ValueError("Invalid verified artifact")
            raw=self.artifact(rid,match[2])
            source=raw.decode("utf-8"); source_sha=receipt["sha256"]
            source_language=corroborated_result_language(run,source)
            if language==source_language:
                return {"kind":"original","content":source,"language":language,"source_language":source_language,
                        "source_sha256":source_sha,"sha256":source_sha,"cached":True}
            if len(source)>result_translation.MAX_SOURCE:
                raise ValueError("The saved document is too long for a bounded translation; keep the original.")
            if not key:raise ValueError("Live translation unavailable. Your verified original is unchanged.")
            row=c.execute("SELECT content FROM result_previews WHERE run=? AND source_sha=? AND language=?",
                          (rid,source_sha,language)).fetchone()
            cached=row is not None
            if cached:
                content=result_translation.validate_preview(source,language,row[0])
            else:
                reserve()
                content=result_translation.translate(source,language,key)
                content=result_translation.validate_preview(source,language,content)
                c.execute("INSERT INTO result_previews VALUES(?,?,?,?)",(rid,source_sha,language,content))
            return {"kind":"translation_preview","content":content,"language":language,"source_language":source_language,
                    "source_sha256":source_sha,"sha256":digest(content.encode()),"cached":cached}

class Handler(BaseHTTPRequestHandler):
    server_version="KARYA/0.1"
    def log_message(self,*args): pass # never log user text
    def send(self,code,data,ctype,headers=None):
        self.send_response(code);self.send_header("Content-Type",ctype)
        self.send_header("Content-Length",str(len(data)));self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Content-Security-Policy","default-src 'self'; style-src 'self'; script-src 'self'; media-src 'self' blob:; object-src 'none'; frame-ancestors 'none'; base-uri 'none'")
        for k,v in (headers or {}).items():self.send_header(k,v)
        self.end_headers();self.wfile.write(data)
    def json(self,code,data): self.send(code,json.dumps(data,ensure_ascii=False).encode(),"application/json; charset=utf-8")
    def body(self, max_bytes=18000):
        if self.headers.get("Content-Type","").split(";")[0]!="application/json": raise ValueError("JSON required")
        n=int(self.headers.get("Content-Length","0"))
        if not 1<=n<=max_bytes: raise ValueError("Request too large or empty")
        val=json.loads(self.rfile.read(n))
        if not isinstance(val,dict): raise ValueError("Object required")
        return val
    def allowed(self):
        host=self.headers.get("Host","")
        port=self.server.server_address[1]
        return host in {f"127.0.0.1:{port}",f"localhost:{port}"} and self.headers.get("Origin") in {None,f"http://127.0.0.1:{port}",f"http://localhost:{port}"}
    def do_GET(self):
        path=urlparse(self.path).path
        if not self.allowed():return self.json(403,{"error":"Invalid local origin"})
        files={"/":("index.html","text/html; charset=utf-8"),"/style.css":("style.css","text/css"),"/app.js":("app.js","text/javascript"),"/action.js":("action.js","text/javascript"),"/locale.js":("locale.js","text/javascript"),"/context.js":("context.js","text/javascript"),"/pdf.js":("pdf.js","text/javascript"),"/mark.svg":("mark.svg","image/svg+xml"),"/motif.svg":("motif.svg","image/svg+xml"),"/arch.svg":("arch.svg","image/svg+xml"),"/diya.svg":("diya.svg","image/svg+xml"),"/fonts/Manrope-Regular.ttf":("fonts/Manrope-Regular.ttf","font/ttf"),"/fonts/Manrope-Bold.ttf":("fonts/Manrope-Bold.ttf","font/ttf")}
        try:
            if path in files:
                file,ctype=files[path];return self.send(200,(STATIC/file).read_bytes(),ctype)
            if path=="/api/status":return self.json(200,{"live_available":bool(os.getenv("SARVAM_API_KEY")),"voice_available":bool(os.getenv("SARVAM_API_KEY")),"transliteration_available":bool(os.getenv("SARVAM_API_KEY")),"translation_available":bool(os.getenv("SARVAM_API_KEY")),"translation_max_source_chars":result_translation.MAX_SOURCE,"max_options":4})
            if path.startswith("/api/audit/"):
                return self.send(200,json.dumps(self.server.store.audit(path.rsplit("/",1)[-1]),indent=2).encode(),"application/json",{"Content-Disposition":'attachment; filename="karya-audit.json"'})
            if path.startswith("/api/run/"):
                return self.json(200,self.server.store.get_run(path.rsplit("/",1)[-1]))
            if path.startswith("/api/artifact/"):
                _,_,_,rid,choice=path.split("/")
                return self.send(200,self.server.store.artifact(rid,choice),"text/markdown; charset=utf-8",{"Content-Disposition":'attachment; filename="karya-artifact.md"'})
            self.json(404,{"error":"Not found"})
        except (ValueError,OSError):self.json(404,{"error":"Artifact missing or failed integrity verification"})
    def do_POST(self):
        if not self.allowed():return self.json(403,{"error":"Invalid local origin"})
        try:
            b=self.body(1400000 if self.path=="/api/voice/transcribe" else 18000)
            if self.path=="/api/guide/ask":
                request,lang=guide_ai.validate_request(b)
                if request is None:return self.json(200,{"kind":"unsupported","message":guide_ai.UNSUPPORTED[lang],"field":"none","token":None,"model_used":False})
                key=os.getenv("SARVAM_API_KEY")
                if not key:raise sarvam.SarvamError("Missing key. Use the fixed guide.","missing_key")
                store=self.server.store
                cap=max(1,min(50,int(os.getenv("KARYA_MAX_CALLS_PER_DAY","10"))))
                store.reserve_call(cap)
                reply=guide_ai.ask(request,key)
                token=guide_ai.issue_token(reply["message"],lang,getattr(store,"session","private")) if reply["kind"]!="unsupported" else None
                return self.json(200,{**reply,"token":token,"model_used":True})
            if self.path=="/api/guide/speak":
                if set(b)!={"token","language","consent"} or b.get("consent") is not True:raise ValueError("Explicit guide speech consent required")
                store=self.server.store
                lang=b.get("language")
                message=guide_ai.verify_token(b.get("token"),lang,getattr(store,"session","private"))
                key=os.getenv("SARVAM_API_KEY")
                if not key:raise sarvam.SarvamError("Missing key. The written answer is still available.","missing_key")
                cap=max(1,min(50,int(os.getenv("KARYA_MAX_CALLS_PER_DAY","10"))))
                voice_cap=max(1,min(12,int(os.getenv("KARYA_MAX_VOICE_CALLS_PER_DAY","6"))))
                store.reserve_call(cap,voice_cap)
                return self.json(200,voice.synthesize(message,lang,key))
            if self.path=="/api/result/translate":
                if set(b)!={"run","language","consent"} or b.get("consent") is not True:
                    raise ValueError("Explicit result translation consent required")
                key=os.getenv("SARVAM_API_KEY")
                cap=max(1,min(50,int(os.getenv("KARYA_MAX_CALLS_PER_DAY","10"))))
                store=self.server.store
                return self.json(200,store.result_preview(b.get("run"),b.get("language"),key,lambda:store.reserve_call(cap)))
            if self.path=="/api/voice/transliterate":
                key=os.getenv("SARVAM_API_KEY")
                if not key:raise sarvam.SarvamError("Missing key. No script conversion made.")
                value=string(b.get("text"),1000)
                if not value.strip() or (b.get("source"),b.get("target")) not in {("te-IN","en-IN"),("hi-IN","en-IN"),("en-IN","te-IN"),("en-IN","hi-IN")} or b.get("consent") is not True:raise ValueError("Review script conversion input and consent")
                self.server.store.reserve_call(max(1,min(50,int(os.getenv("KARYA_MAX_CALLS_PER_DAY","10")))))
                return self.json(200,voice.transliterate(b,key))
            if self.path in {"/api/voice/transcribe","/api/voice/speak","/api/voice/guide"}:
                key=os.getenv("SARVAM_API_KEY")
                if not key:raise sarvam.SarvamError("Missing key. No speech API call made.")
                if b.get("consent") is not True:raise ValueError("Explicit speech API consent required")
                cap=max(1,min(50,int(os.getenv("KARYA_MAX_CALLS_PER_DAY","10"))))
                voice_cap=max(1,min(12,int(os.getenv("KARYA_MAX_VOICE_CALLS_PER_DAY","6"))))
                if self.path=="/api/voice/transcribe":
                    # The conversation language may differ from recognition.
                    # It only controls the exact readback narration/token,
                    # never the transcript, detection or STT request.
                    readback_lang=b.get("guide_reply_language")
                    if "guide_reply_language" in b and (b.get("guide_readback") is not True or not isinstance(readback_lang,str) or readback_lang not in voice.SPOKEN_LANGUAGES):
                        raise ValueError("Choose a supported guide readback language")
                    readback_kind=b.get("guide_readback_kind","task")
                    if "guide_readback_kind" in b and (b.get("guide_readback") is not True or readback_kind not in ("task","detail")):
                        raise ValueError("Choose a supported readback kind")
                    voice.decode_recording(b)
                    self.server.store.reserve_call(cap,voice_cap)
                    result=voice.transcribe(b,key)
                    if b.get("guide_readback") is True:
                        transcript=result.get("transcript")
                        lang=readback_lang or result.get("reply_language")
                        message=voice.work_task_readback(transcript,lang,readback_kind)
                        if message:
                            result={**result,"guide_readback_message":message,"guide_readback_language":lang,"guide_readback_token":guide_ai.issue_token(message,lang,getattr(self.server.store,"session","private"))}
                    return self.json(200,result)
                if self.path=="/api/voice/guide":
                    if set(b)!={"answer","language","consent"}:raise ValueError("Use a supported KARYA guide answer")
                    answer,lang=b.get("answer"),b.get("language")
                    voice.guide_text(answer,lang)
                    self.server.store.reserve_call(cap,voice_cap)
                    return self.json(200,voice.speak_guide(answer,lang,key))
                run=self.server.store.get_run(string(b.get("run"),64))
                lang=b.get("language","en-IN")
                if "work_stage" in b:
                    if set(b)!={"run","language","consent","work_stage","head"}:raise ValueError("Use the current work step")
                    message,complete=voice.work_run_summary(run,b["head"],b["work_stage"],lang)
                    if not complete:return self.json(200,{"text":message,"audio":None,"mime":None,"work_stage":b["work_stage"],"head":run["head"],"context_read":False,"model_used":False})
                    self.server.store.reserve_call(cap,voice_cap)
                    spoken=voice.synthesize(message,lang,key)
                    return self.json(200,{**spoken,"work_stage":b["work_stage"],"head":run["head"],"context_read":complete})
                if "review_choice" in b or "head" in b:
                    if set(b)!={"run","language","consent","review_choice","head"}:raise ValueError("Use the current selected draft")
                    reviewed,context_read=voice.selected_review_summary(run,b["review_choice"],b["head"],lang)
                    if not context_read:return self.json(200,{"text":reviewed,"audio":None,"mime":None,"review_choice":b["review_choice"],"head":run["head"],"context_read":False,"model_used":False})
                    self.server.store.reserve_call(cap,voice_cap)
                    spoken=voice.synthesize(reviewed,lang,key)
                    return self.json(200,{**spoken,"review_choice":b["review_choice"],"head":run["head"],"context_read":context_read})
                voice.summary(run,lang)
                self.server.store.reserve_call(cap,voice_cap)
                return self.json(200,voice.speak(run,lang,key))
            if self.path=="/api/plan":
                mode=b.get("mode","demo")
                output_language=b.get("output_language","auto")
                if output_language not in ("auto","en-IN","te-IN","hi-IN"):raise ValueError("Unsupported output language")
                if mode=="demo" and b.get("research_query"):raise ValueError("Choose live Sarvam AI to use public research sources.")
                if mode=="demo" and output_language!="auto":raise ValueError("Select live AI to generate a draft in a chosen language; local demo uses fixed templates.")
                goal=string(b.get("goal"),2000)
                intent_source=b.get("intent_source","text")
                if intent_source not in ("text","voice"):raise ValueError("Unknown intent source")
                critical_review=None
                if intent_source=="voice":
                    if b.get("transcript_reviewed") is not True:raise ValueError("Confirm the voice transcript and critical details before planning")
                    critical_review=validate_critical_review(b.get("critical_review"))
                judgments=None;warning=None
                workshop_review=None;research_sources=None;research_topic=None
                if "workshop_review" in b:
                    from scripts.structured_workshop import UserReviewedWorkshop,request_workshop,demo_workshop
                    workshop_review=UserReviewedWorkshop.from_request(b["workshop_review"])
                    if output_language!="auto" and output_language!=workshop_review.language:raise ValueError("Choose the same language in workshop details and result language")
                    if workshop_review.goal_conflicts(goal):raise ValueError("Goal contradicts the reviewed workshop details; edit and reconfirm")
                    if intent_source=="voice" and any(v!="verified" for v in critical_review.values()):
                        raise ValueError("All five workshop details must be reviewed and accurate")
                if mode in {"live","prism"}:
                    key=os.getenv("SARVAM_API_KEY")
                    if not key: raise sarvam.SarvamError("Missing key. No API call made.")
                    cap=max(1,min(50,int(os.getenv("KARYA_MAX_CALLS_PER_DAY","10"))))
                    if b.get("research_query"):
                        if b.get("research_consent") is not True or workshop_review is not None:raise ValueError("Confirm public topic lookup for general planning only")
                        query=research.validate_query(b.get("research_query"),b.get("research_kind"))
                        if hasattr(self.server.store,"reserve_research"):self.server.store.reserve_research()
                        research_sources=research.lookup(query,b.get("research_kind"));research_topic={"query":query,"kind":b.get("research_kind")}
                    self.server.store.reserve_call(cap)
                    if workshop_review is not None:actions,_=request_workshop(workshop_review,key,goal=goal)
                    else:
                        kwargs={}
                        if output_language!="auto":kwargs["output_language"]=output_language
                        if research_sources:kwargs["sources"]=research_sources
                        actions=sarvam.plan(goal,key,**kwargs)
                    if research_sources:
                        refs="\n\n## Retrieved public sources (review before relying on them)\n"+"\n".join("- "+x["title"]+" — "+x["url"] for x in research_sources)
                        actions=[replace(a,content=a.content+refs) for a in actions]
                    if mode=="prism":
                        try:
                            self.server.store.reserve_call(cap)
                            judgments=sarvam.critique(goal,actions,key)
                            actions=apply_critique(actions,judgments)
                        except (sarvam.SarvamError,ValueError) as e:
                            warning=str(e)+"; using planner output without independent Prism review."
                elif mode=="demo":
                    if workshop_review is not None:actions,_=demo_workshop(workshop_review)
                    else:actions=demo_candidates(goal)
                else: raise ValueError("Unknown mode")
                return self.json(200,self.server.store.create(goal,mode,actions,judgments,warning,intent_source,critical_review,vars(workshop_review) if workshop_review else None,output_language,research_sources,research_topic))
            if self.path=="/api/execute":
                return self.json(200,self.server.store.execute(string(b.get("run"),64),string(b.get("action"),8),b.get("approve"),b.get("fail_demo") is True,b.get("context_acknowledged")))
            self.json(404,{"error":"Not found"})
        except sarvam.SarvamError as e:
            if self.path=="/api/plan":log_plan_failure(502,e.diagnostics)
            self.json(502,{"error":str(e),"diagnostics":e.diagnostics})
        except (ValueError,TypeError,KeyError,OverflowError) as e: self.json(400,{"error":str(e)[:200]})
        except (OSError,sqlite3.Error):
            if self.path=="/api/plan":log_plan_failure(500,{"category":"local_operation"})
            self.json(500,{"error":"Local operation failed; verify available storage"})

def make_server(port=8765,data=DATA):
    server=ThreadingHTTPServer(("127.0.0.1",port),Handler)
    server.store=Store(data)
    return server

if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--port",type=int,default=8765);args=parser.parse_args()
    server=make_server(args.port)
    print(f"KARYA running locally at http://127.0.0.1:{args.port}")
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()
