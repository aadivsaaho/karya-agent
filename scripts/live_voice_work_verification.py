#!/usr/bin/env python3
"""Manual isolated provider verification on frozen PR50 runtime. Never auto-run.

Maximum six calls: 1 synthetic Bulbul fixture, 1 actual Saaras, 1 signed
Bulbul readback, 1 105B, 1 Prism, 1 selected-draft Bulbul. No retries.
All submitted material is fictional; audio/answers stay in memory and the
local approved store is temporary. This is not natural-user/Android testing.
"""
import argparse,base64,hashlib,io,json,os,re,shutil,subprocess,sys,tempfile,threading,unicodedata,wave
from dataclasses import replace
from pathlib import Path
from urllib.error import HTTPError,URLError
from urllib.request import Request,urlopen
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
EXPECTED_HEAD="6ca39dc1d8f92248a5948342f5694d4b8851c84c"
ALLOWED_VALIDATION_PATHS={"scripts/live_voice_work_verification.py",".github/workflows/live-voice-work-one-shot.yml",".github/workflows/live-smoke.yml"}
FIXTURE="Solar energy presentation January twelve. Three students, five slides, zero budget, unknown duration. Slide outline, team roles, checklist."
LANG="en-IN"
REVIEW={k:"verified" for k in ("quantity","time","budget","context","output")}
class Stop(Exception):pass
def require(condition,reason):
    if not condition:raise Stop(reason)
def git(*args):
    return subprocess.check_output(["git","-C",str(ROOT),*args],stderr=subprocess.DEVNULL,text=True).strip()
def check_tree():
    head=git("rev-parse","HEAD")
    require(head==EXPECTED_HEAD or subprocess.run(["git","-C",str(ROOT),"merge-base","--is-ancestor",EXPECTED_HEAD,head],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0,"Exact verified runtime is not the ancestor.")
    modified=set(git("diff","--name-only",EXPECTED_HEAD,head).splitlines())
    require(modified<=ALLOWED_VALIDATION_PATHS,"Unexpected runtime or unrelated file difference.")
    require(not git("status","--porcelain","--untracked-files=all"),"Checkout is dirty. No provider call.")
    print("PASS: frozen runtime "+EXPECTED_HEAD+"; validation-only checkout "+head,flush=True)
def normalized(text):
    return unicodedata.normalize("NFKC",text).casefold().replace("**","").replace("__","")
def facts(text):
    n=normalized(text)
    return {
      "solar":bool(re.search(r"\bsolar\s+energy\b",n)),
      "date":bool(re.search(r"\bjan(?:uary)?\.?\s+(?:12(?:th)?|twelve|twelfth)\b|\b(?:12(?:th)?|twelve|twelfth)\s+jan(?:uary)?\b",n)),
      "budget":bool(re.search(r"\b(?:zero|0)[-\s]*(?:rupees?|inr|budget)\b|\bbudget\s*(?:is|of|:|-)?\s*(?:₹\s*|inr\s*)?(?:zero|0)\b|₹\s*0\b|\binr\s*0\b",n)),
      "duration_unknown":bool(re.search(r"\bduration\b.{0,50}\b(?:unknown|unconfirmed|not\s+(?:known|confirmed|specified|provided)|unspecified|tbd)\b|\b(?:unknown|unconfirmed|unspecified)\s+duration\b",n))
    }
def require_speech_facts(transcript,spec):
    require(isinstance(transcript,str) and all(facts(transcript).values()),"Synthetic Saaras transcript lost a topic/date/budget/unknown-duration fact.")
    from presentation_contract import student_presentation_contract
    require(student_presentation_contract(transcript)==spec,"Synthetic Saaras transcript lost the exact counts or requested deliverables.")
def mp3_bytes(reply,expected,label):
    require(reply.get("mime")=="audio/mpeg" and reply.get("text")==expected,"TTS text or MIME did not match the exact requested readout.")
    try:raw=base64.b64decode(reply["audio"],validate=True)
    except (KeyError,TypeError,ValueError):raise Stop("TTS did not return valid encoded MP3.") from None
    require(10<=len(raw)<=750000,"TTS audio size invalid.")
    require(raw.startswith(b"ID3") or (raw[0]==255 and raw[1]&0xe0==0xe0),"TTS bytes are not MP3.")
    run=subprocess.run(["ffmpeg","-v","error","-i","pipe:0","-f","null","-"],input=raw,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=30)
    require(run.returncode==0,"MP3 full decode failed. No retry.")
    print("PASS: "+label+" MP3 decoded; bytes="+str(len(raw))+" sha256="+hashlib.sha256(raw).hexdigest(),flush=True)
    return raw
def to_canonical_wav(raw):
    run=subprocess.run(["ffmpeg","-v","error","-i","pipe:0","-ac","1","-ar","16000","-f","s16le","pipe:1"],input=raw,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=30)
    require(run.returncode==0 and len(run.stdout)%2==0 and len(run.stdout)>3200,"Synthetic recording PCM decode failed.")
    seconds=len(run.stdout)/32000
    require(seconds<=12,"Synthetic audio exceeded the work-mode 12-second recording bound. Do not truncate or retry.")
    io_wav=io.BytesIO()
    with wave.open(io_wav,"wb") as wav:
        wav.setnchannels(1);wav.setsampwidth(2);wav.setframerate(16000);wav.writeframes(run.stdout)
    result=io_wav.getvalue()
    from limited_live import strict_pcm
    strict_pcm({"audio":base64.b64encode(result).decode(),"mime":"audio/wav","language":"unknown","keyterms":[]})
    print("PASS: canonical 16 kHz PCM synthetic recording; seconds="+str(round(seconds,2)),flush=True)
    return result
def post(base,path,body):
    req=Request(base+path,data=json.dumps(body,ensure_ascii=False).encode(),headers={"Content-Type":"application/json"},method="POST")
    try:
        with urlopen(req,timeout=100) as response:data=json.load(response)
    except HTTPError as e:
        category="unclassified"
        try:
            candidate=json.loads(e.read(4096)).get("diagnostics",{}).get("category","")
            if isinstance(candidate,str) and re.fullmatch(r"[a-z_]{1,40}",candidate):category=candidate
        except (ValueError,AttributeError,TypeError):pass
        raise Stop("One request failed: "+path+" HTTP "+str(e.code)+" category="+category+". No retry.") from None
    except (URLError,TimeoutError,OSError,ValueError):raise Stop("One request failed or timed out: "+path+". No retry.") from None
    require(isinstance(data,dict),"Invalid isolated service JSON shape.")
    return data
def counts(store):
    with store.connect() as c:
        return tuple(c.execute("SELECT COALESCE(SUM(count),0) FROM "+table).fetchone()[0] for table in ("calls","voice_calls"))
def expect_counts(store,expected):
    actual=counts(store)
    require(actual==expected,"Isolated reservation count mismatch; stopping without retry.")
    print("PASS: isolated cumulative reservations="+str(actual[0])+" voice="+str(actual[1]),flush=True)
def validate_plan(run,spec,transcript):
    from presentation_contract import student_presentation_issues
    require(run.get("mode")=="prism" and run.get("goal")==transcript and run.get("valid_chain") is True and run.get("receipt") is None,"Plan changed intent or was not an unapproved verified-chain Prism run.")
    options=run.get("options") or []
    require(len(options)==2 and bool(run.get("critique")),"Two candidates and genuine Prism opinions required; no fallback accepted.")
    require(not run.get("warning"),"Prism or planning warning requires diagnosis; do not retry.")
    meta=run.get("events",[{}])[0].get("meta",{})
    require(meta.get("intent_source")=="voice" and meta.get("transcript_reviewed") is True and meta.get("critical_review")==REVIEW,"Plan did not retain explicitly synthetic reviewed voice facts.")
    for option in options:
        content=option.get("content","")
        require(option.get("tool")=="markdown" and all(facts(content).values()),"A standalone candidate omitted confirmed topic/date/budget/unknown duration.")
        require(not student_presentation_issues(content,spec),"A standalone candidate violated exact slide/role/checklist/first-action contract.")
        # Do not silently add a year, non-zero rupee
        # expenditure to this synthetic zero-budget, unspecified-duration goal.
        n=normalized(content)
        require(not re.search(r"\b(?:jan(?:uary)?\.?\s+12(?:th)?|12(?:th)?\s+jan(?:uary)?)[,\s]+20\d{2}\b",n),"A standalone candidate invented an unprovided year.")
        require(not any(int(amount.replace(",",""))>0 for amount in re.findall(r"(?:₹\s*|\binr\s*|\brs\.?\s*)([0-9][0-9,]*)",n)),"A standalone candidate introduced a non-zero rupee amount.")
        require(bool(re.search(r"\bslide\b",content,re.I) and re.search(r"\bteam\b|\brole\b",content,re.I) and re.search(r"\bchecklist\b|\bcheck list\b",content,re.I)),"English synthetic result lacks actual English presentation deliverables.")
        prism=option.get("prism")
        require(isinstance(prism,dict) and all(type(prism.get(k)) in (float,int) and 0<=prism[k]<=1 for k in ("goal_fit","needs_context")),"Actual Prism opinion missing or invalid.")
    print("PASS: two independent 105B artifacts, exact 5 slides/3 roles/checklist/first action, date/zero-budget/unknown-duration context, genuine Prism opinions (not accuracy proof)",flush=True)
    return options
def run_live(key):
    import voice,guide_ai
    from engine import demo_candidates,digest,verify_chain
    from presentation_contract import student_presentation_contract
    from server import make_server
    spec={"slides":5,"members":3,"duration_unprovided":True}
    require_speech_facts(FIXTURE,spec)
    # Private disposable service, not the hosted public app. Five reservations
    # here plus one direct Bulbul synthetic fixture is a hard six-call ceiling.
    os.environ["KARYA_MAX_CALLS_PER_DAY"]="5"
    os.environ["KARYA_MAX_VOICE_CALLS_PER_DAY"]="3"
    with tempfile.TemporaryDirectory(prefix="karya-voice-work-synthetic-") as directory:
        server=make_server(0,directory)
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        base=f"http://127.0.0.1:{server.server_address[1]}"
        try:
            # Prove the actual selected-readout handler refuses oversized
            # context before any call reservation, with a fail-closed provider.
            long_actions=[replace(a,caveat="x"*240) for a in demo_candidates(FIXTURE)]
            long_run=server.store.create(FIXTURE,"demo",long_actions)
            with patch("voice.synthesize",side_effect=Stop("Overbound safety preflight attempted a provider request.")) as synth:
                fallback=post(base,"/api/voice/speak",{"run":long_run["id"],"head":long_run["head"],"review_choice":long_run["options"][0]["id"],"language":LANG,"consent":True})
                require(fallback.get("context_read") is False and fallback.get("model_used") is False and fallback.get("audio") is None and synth.call_count==0,"Overbound fallback did not avoid speech provider.")
            expect_counts(server.store,(0,0))
            # Call 1: synthetic voice fixture only. All MP3/PCM stays in memory.
            initial=voice.synthesize(FIXTURE,LANG,key)
            audio=to_canonical_wav(mp3_bytes(initial,FIXTURE,"synthetic fixture"))
            # Call 2: actual Saaras through the identical voice-work handler.
            response=post(base,"/api/voice/transcribe",{"audio":base64.b64encode(audio).decode(),"mime":"audio/wav","language":"unknown","keyterms":[],"consent":True,"guide_readback":True})
            transcript=response.get("transcript","")
            require_speech_facts(transcript,spec)
            require(response.get("reply_language")==LANG,"Synthetic English language detection/reply language mismatch.")
            token=response.get("guide_readback_token");message=response.get("guide_readback_message")
            expected=voice.work_task_readback(transcript,LANG)
            require(bool(token) and message==expected and message.startswith(transcript+" ") and guide_ai.verify_token(token,LANG,"private")==message,"Actual signed task readback was unavailable or mismatched.")
            expect_counts(server.store,(1,1))
            print("PASS: actual Saaras synthetic transcript preserved exact critical facts; no raw transcript logged.",flush=True)
            # Call 3: actual signed, visitor/language-bound readback.
            reply=post(base,"/api/guide/speak",{"token":token,"language":LANG,"consent":True})
            mp3_bytes(reply,message,"signed task readback")
            expect_counts(server.store,(2,2))
            # Calls 4+5: actual 105B + Prism, using the actual transcript.
            run=post(base,"/api/plan",{"goal":transcript,"mode":"prism","output_language":"auto","intent_source":"voice","transcript_reviewed":True,"critical_review":REVIEW})
            options=validate_plan(run,spec,transcript)
            expect_counts(server.store,(4,2))
            # Verify choices narration is locally derived (not another call).
            choices,complete=voice.work_run_summary(run,run["head"],"choices",LANG)
            require(complete and all(o["title"] in choices for o in options),"Exact chosen routes cannot fit work narration; manual fallback required.")
            print("PASS: deterministic choices narration fits and includes both stored titles; not a live audio call.",flush=True)
            # Call 6: actual selected title/caveat/context/approval phrases.
            chosen=None;selected_text=None
            for option in options:
                readout,complete=voice.selected_review_summary(run,option["id"],run["head"],LANG)
                if complete:
                    chosen=option;selected_text=readout;break
            require(chosen is not None and chosen["title"] in selected_text and chosen["caveat"].strip() in selected_text,"No complete selected context can be spoken; manual fallback. No sixth call.")
            uncertain=chosen["prism"]["needs_context"]>=.6
            if uncertain:require("acknowledge missing context" in selected_text.lower(),"Uncertainty acknowledgment is missing from selected narration.")
            else:require("approve and save option" in selected_text.lower(),"Selected narration lacks exact approval phrase.")
            selected=post(base,"/api/voice/speak",{"run":run["id"],"head":run["head"],"review_choice":chosen["id"],"language":LANG,"consent":True})
            require(selected.get("context_read") is True and selected.get("head")==run["head"] and selected.get("review_choice")==chosen["id"],"Selected readout did not match review lock.")
            mp3_bytes(selected,selected_text,"selected draft review")
            expect_counts(server.store,(5,3))
            # Synthetic test explicitly authorizes one local artifact only;
            # this does not simulate human speech recognition of approval.
            approved=post(base,"/api/execute",{"run":run["id"],"action":chosen["id"],"approve":True,**({"context_acknowledged":True} if uncertain else {})})
            receipt=approved.get("receipt")
            require(receipt and verify_chain(approved.get("events",[]),approved.get("head")) and approved.get("valid_chain") is True,"Synthetic local approval failed byte/audit verification.")
            approved_events=[e for e in approved["events"] if e.get("kind")=="approved"]
            require(len(approved_events)==1 and approved_events[0].get("meta",{}).get("action")==chosen["id"],"Synthetic approval did not select exactly one stored route.")
            if uncertain:require(approved_events[0]["meta"].get("context_acknowledged") is True,"Synthetic uncertainty was not audited.")
            with urlopen(base+receipt["download"],timeout=10) as downloaded:artifact=downloaded.read()
            require(artifact==chosen["content"].encode("utf-8") and digest(artifact)==receipt["sha256"] and len(artifact)==receipt["bytes"],"Approved artifact bytes do not match the selected original.")
            expect_counts(server.store,(5,3))
            print("PASS: one explicitly synthetic local approval and original readback; bytes="+str(len(artifact))+" sha256="+receipt["sha256"],flush=True)
            print("STOP: maximum six provider attempts, five isolated reservations plus one synthetic Bulbul fixture. No retries, no actual user data, no production deploy. Browser/Android natural speech and full live ten-turn journey NOT tested.",flush=True)
        finally:
            server.shutdown();server.server_close();thread.join(timeout=5)
def main():
    parser=argparse.ArgumentParser(description="One isolated, no-retry voice-work synthetic provider smoke; max six calls.")
    parser.add_argument("--confirm-live",action="store_true")
    parser.add_argument("--dry-run",action="store_true")
    args=parser.parse_args()
    try:
        require(args.confirm_live!=args.dry_run,"Use exactly --dry-run or explicitly authorized --confirm-live.")
        require(shutil.which("ffmpeg") is not None,"ffmpeg unavailable; no provider call.")
        check_tree()
        spec={"slides":5,"members":3,"duration_unprovided":True}
        require_speech_facts(FIXTURE,spec)
        if args.dry_run:
            print("PASS: exact runtime and synthetic fixture preflight; ZERO provider calls.")
            return 0
        key=os.environ.get("SARVAM_API_KEY")
        require(bool(key),"Existing SARVAM_API_KEY missing; no provider call.")
        run_live(key)
        return 0
    except Stop as exc:print("STOP:",str(exc),flush=True)
    except Exception as exc:
        # Never print exception payloads, raw provider messages, keys or audio.
        diagnostics=getattr(exc,"diagnostics",{})
        category=diagnostics.get("category","unclassified") if isinstance(diagnostics,dict) else "unclassified"
        if not isinstance(category,str) or not re.fullmatch(r"[a-z_]{1,40}",category):category="unclassified"
        print("STOP: validation/service error "+type(exc).__name__+" category="+category+". No retry.",flush=True)
    return 1
if __name__=="__main__":sys.exit(main())
