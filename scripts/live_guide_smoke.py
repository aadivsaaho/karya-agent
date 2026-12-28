"""Explicit manual 105B/Bulbul guide smoke. Never run in ordinary CI."""
import argparse,base64,hashlib,os,re,shutil,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import guide_ai,voice

def main():
    p=argparse.ArgumentParser(description="One live guide answer; optional one spoken reply. No retries.")
    p.add_argument("--confirm-live",action="store_true",help="Explicitly authorize this bounded existing-credit test")
    p.add_argument("--case",choices=("onboarding","clarify"),default="onboarding")
    p.add_argument("--language",choices=("en-IN","te-IN","hi-IN"),default="en-IN")
    p.add_argument("--speak",action="store_true",help="After valid text only, one Bulbul call and decoded MP3 check")
    args=p.parse_args()
    if not args.confirm_live:p.error("No provider call made. Pass --confirm-live only with explicit authorization.")
    key=os.environ.get("SARVAM_API_KEY")
    if not key:p.error("No provider call made: existing SARVAM_API_KEY is required.")
    if args.speak and not shutil.which("ffmpeg"):p.error("No provider call made: ffmpeg required for requested MP3 decode.")
    q="What can KARYA do? Explain its actual draft and approval flow simply."
    context=""
    if args.case=="clarify":
        q="What missing task detail should I clarify before preparing my presentation?"
        context="Fictional college renewable energy presentation for three students, five slides, outline and team roles required, date and start time not decided. Budget is zero."
    request,lang=guide_ai.validate_request({"question":q,"language":args.language,"context":context,"previous":"","consent":True})
    if request is None:raise SystemExit("Local scope rejected fixture; no call made.")
    try:answer=guide_ai.ask(request,key)
    except Exception as e:
        diagnostics=getattr(e,"diagnostics",{})
        safe={k:v for k,v in diagnostics.items() if k.startswith("guide_overview_") and isinstance(v,(bool,int,str))}
        print("Safe semantic diagnostics: "+str(safe))
        raise SystemExit("One 105B attempt failed validation or service. No retry; category="+str(diagnostics.get("category","unclassified"))) from None
    kind,message,field=answer["kind"],answer["message"],answer["field"]
    if args.case=="clarify":
        if kind!="clarify" or field!="deadline" or not message.endswith("?"):
            raise SystemExit("One 105B response did not ask the expected missing date/time clarification; no speech call.")
    else:
        markers=guide_ai.overview_markers(message,lang)
        print("Overview diagnostics: kind="+kind+" field="+field+" chars="+str(len(message))+" markers="+str(markers))
        if kind!="help" or field!="none" or not all(markers.values()):
            raise SystemExit("One 105B response did not meet the verified task-to-approved-file overview contract; no speech call.")
    print("PASS: one 105B scoped guide response; kind="+kind+" field="+field+" chars="+str(len(message))+" language="+lang+"; synthetic fixture only.")
    if args.speak:
        token=guide_ai.issue_token(message,lang,"manual-synthetic")
        verified=guide_ai.verify_token(token,lang,"manual-synthetic")
        if verified!=message:raise SystemExit("Signed answer mismatch; no speech call.")
        try:
            spoken=voice.synthesize(verified,lang,key)
            raw=base64.b64decode(spoken["audio"],validate=True)
            if spoken["text"]!=verified or spoken["mime"]!="audio/mpeg":raise ValueError("audio mismatch")
            checked=subprocess.run(["ffmpeg","-v","error","-i","pipe:0","-f","null","-"],input=raw,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,timeout=25)
            if checked.returncode!=0:raise ValueError("MP3 decode failed")
        except Exception:raise SystemExit("One Bulbul attempt failed audio verification; no retry.") from None
        print("PASS: one Bulbul MP3 fully decoded; bytes="+str(len(raw))+" SHA256="+hashlib.sha256(raw).hexdigest())
    print("STOP: one text attempt"+(" and one speech attempt" if args.speak else "")+"; no retries, no uploaded private data, no external action.")
if __name__=="__main__":main()
