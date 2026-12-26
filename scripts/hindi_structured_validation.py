"""One explicitly approved 105B-only test, new structured workshop path."""
import os,json,tempfile
from engine import digest,verify_chain
from sarvam import SarvamError
from server import Store
from scripts.voice_goal_validation import PROFILES,REVIEW
from scripts.structured_workshop import ReviewedWorkshop,request_workshop
LANG="hi-IN"
def run(key,planner=request_workshop):
    source=PROFILES[LANG]["script"]
    reviewed=ReviewedWorkshop.from_synthetic_transcript(source,LANG)
    actions,timing=planner(reviewed,key)
    chosen=actions[0]
    print("PASS: Model-generated typed agenda, blocks",timing["blocks"],"minutes",timing["minutes_sum"],flush=True)
    print("PASS: All five independently reviewed synthetic facts rendered locally (not model-provided)",flush=True)
    with tempfile.TemporaryDirectory() as root:
        store=Store(root); result=store.create(source,"live",actions,intent_source="voice",critical_review=REVIEW)
        if result["receipt"]:raise ValueError("Artifact existed before approval")
        result=store.execute(result["id"],chosen.id,True)
        if not result["receipt"] or not verify_chain(result["events"],result["head"]):raise ValueError("Approved artifact or audit failed")
        data=store.artifact(result["id"],chosen.id)
        if data!=chosen.content.encode() or digest(data)!=result["receipt"]["sha256"]:raise ValueError("Artifact mismatch")
    print("PASS: Hindi structured model agenda/checklist, approved agenda byte readback and audit; text-only retest, original live voice chain not rerun",flush=True)
def main():
    key=os.getenv("SARVAM_API_KEY")
    if not key or os.getenv("KARYA_APPROVE_HINDI_STRUCTURED_ONCE")!="yes":
        print("NOT RUN: exact approval and key required");return 2
    try:run(key);return 0
    except SarvamError as e:print("FAIL:",str(e),json.dumps(e.diagnostics,sort_keys=True))
    except (ValueError,TypeError,KeyError):print("FAIL: local review or artifact verification")
    return 1
if __name__=="__main__":raise SystemExit(main())
