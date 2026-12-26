"""Single opt-in Hindi synthetic voice-to-verified-artifact through typed planner.
One call each TTS, STT, 105B. No retry; fail closed before downstream calls.
Actual synthetic transcript is validated, not replaced with source script.
No raw audio or content retention; not a natural accent validation.
"""
import os,json,shutil,tempfile
from engine import digest,verify_chain
from sarvam import SarvamError
from server import Store
from voice import transcribe
from scripts.voice_goal_validation import PROFILES,synthesize,length_seconds,REVIEW
from scripts.structured_workshop import ReviewedWorkshop,request_workshop
LANG="hi-IN"
def run(key,tts=synthesize,stt=transcribe,planner=request_workshop,duration=length_seconds,lang=LANG):
    if lang not in PROFILES:raise ValueError("Unsupported voice language")
    label={"hi-IN":"Hindi","te-IN":"Telugu","en-IN":"English"}[lang]
    audio=tts(lang,key)
    seconds=duration(audio)
    if not 0 < seconds <=20:raise ValueError("Audio exceeds controlled clip limit")
    print("PASS:",label,"Bulbul synthetic audio",round(seconds,2),"seconds",flush=True)
    result=stt({"audio":audio,"mime":"audio/mpeg","language":lang,
                "keyterms":PROFILES[lang]["terms"],"consent":True},key)
    if result.get("language") not in (None,lang) or result.get("reply_language")!=lang:
        raise ValueError("Saaras language mismatch")
    transcript=result["transcript"]
    # Validate the actual returned transcript against the known fixture
    # before constructing the reviewed record; never fill missing STT facts.
    review=ReviewedWorkshop.from_synthetic_transcript(transcript,lang)
    print("PASS:",label,"Saaras actual transcript confirmed five facts and requested workshop agenda",flush=True)
    actions,timing=planner(review,key)
    chosen=actions[0]
    print("PASS:",label,"105B generated typed agenda/checklist; blocks",timing["blocks"],"sum",timing["minutes_sum"],flush=True)
    print("PASS: Five reviewed facts rendered locally (not model-generated)",flush=True)
    with tempfile.TemporaryDirectory() as root:
        store=Store(root); result=store.create(transcript,"live",actions,intent_source="voice",critical_review=REVIEW)
        if result["receipt"]:raise ValueError("Artifact existed before approval")
        result=store.execute(result["id"],chosen.id,True)
        if not result["receipt"] or not verify_chain(result["events"],result["head"]):raise ValueError("Approved artifact or audit failed")
        data=store.artifact(result["id"],chosen.id)
        if data!=chosen.content.encode() or digest(data)!=result["receipt"]["sha256"]:raise ValueError("Artifact mismatch")
    print("PASS:",label,"uninterrupted synthetic voice-to-approved-verified-artifact; exactly one call per stage; no natural accent claim",flush=True)
def main():
    key=os.getenv("SARVAM_API_KEY")
    if not key or os.getenv("KARYA_APPROVE_HINDI_STRUCTURED_VOICE_ONCE")!="yes":
        print("NOT RUN: explicit three-call Hindi voice approval and key required");return 2
    if not shutil.which("ffprobe"):
        print("NOT RUN: ffprobe preflight missing; zero calls");return 2
    try:run(key);return 0
    except SarvamError as e:print("FAIL:",str(e),json.dumps(e.diagnostics,sort_keys=True))
    except (TypeError,KeyError,ValueError) as e:
        safe=("Audio exceeds controlled clip limit","Saaras language mismatch","Saaras critical facts not verified","Reviewed synthetic facts not confirmed","Artifact existed before approval","Approved artifact or audit failed","Artifact mismatch")
        print("FAIL:",str(e) if isinstance(e,ValueError) and str(e).startswith(safe) else "Local voice or artifact validation")
    return 1
if __name__=="__main__":raise SystemExit(main())
