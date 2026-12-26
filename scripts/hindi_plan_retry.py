"""Manually approved one-call Hindi 105B retest on known reviewed synthetic facts.

The previous audio and original transcript were not retained. This is a
text-only retest, not a second live Hindi voice chain. If model text omits
the verified day, render it in a labeled local header and reject contradictory
weekday text. No new Bulbul/Saaras calls, no raw contents logged, no retries.
"""
import os
import json
import re
import tempfile
from engine import digest,verify_chain
from sarvam import plan,SarvamError
from server import Store
from scripts.agenda_blocks import normalize,verify_agenda_minutes
from scripts.voice_goal_validation import PROFILES,fact_issues,reviewed_day_artifact

LANG="hi-IN"
SPEC=PROFILES[LANG]
CONFIRMED={"day":"Saturday","confirmed":True}

def run(key,planner=plan):
    source=SPEC["script"]
    if fact_issues(source,LANG):raise ValueError("Synthetic reviewed facts incomplete")
    prompt=source+SPEC["prompt"]+"\nएजेंडा की content में दिन की साफ पंक्ति 'दिन: शनिवार' लिखें, केवल शीर्षक में नहीं। कोई दूसरा दिन न लिखें। वास्तविक activities में 45 मिनट बाँटें और उनका योग जाँचें।"
    options=planner(prompt,key)
    agendas=[a for a in options if a.tool=="markdown" and re.search(SPEC["agenda"],normalize(a.title+" "+a.content))]
    if len(agendas)!=1:raise ValueError("105B did not return one identifiable Hindi agenda")
    chosen,added=reviewed_day_artifact(agendas[0],LANG,CONFIRMED)
    if added:print("INFO: 105B body did not verify day; rendered labeled date from verified synthetic record",flush=True)
    else:print("PASS: 105B body preserved Saturday without added header",flush=True)
    issues=fact_issues(chosen.content,LANG)
    timing_ok,timing=verify_agenda_minutes(chosen.content)
    if issues or not timing_ok:
        raise ValueError("Agenda not verified: "+", ".join(issues)+"; blocks="+str(timing["blocks"])+"; minutes_sum="+str(timing["minutes_sum"]))
    print("PASS: Hindi 105B agenda and reviewed fact preservation, blocks",timing["blocks"],"total",timing["minutes_sum"],flush=True)
    options=[chosen if a.id==chosen.id else a for a in options]
    with tempfile.TemporaryDirectory() as root:
        store=Store(root); result=store.create(source,"live",options)
        if result["receipt"]:raise ValueError("Artifact existed before approval")
        result=store.execute(result["id"],chosen.id,True)
        if not result["receipt"] or not verify_chain(result["events"],result["head"]):raise ValueError("Approved artifact or audit failed")
        data=store.artifact(result["id"],chosen.id)
        if data!=chosen.content.encode() or digest(data)!=result["receipt"]["sha256"]:raise ValueError("Artifact mismatch")
    print("PASS: Hindi approved file and audit; one text-only normalized 105B retest; voice chain not rerun",flush=True)

def main():
    key=os.getenv("SARVAM_API_KEY")
    if not key or os.getenv("KARYA_APPROVE_HINDI_PLAN_RETRY")!="yes":
        print("NOT RUN: explicit Hindi plan retry approval and key required")
        return 2
    try:
        run(key); return 0
    except SarvamError as e:
        print("FAIL:",str(e),json.dumps(e.diagnostics,sort_keys=True))
    except ValueError as e:
        if str(e).startswith(("Synthetic reviewed","105B did not return","Contradictory weekday","Day review not confirmed","Agenda not verified","Artifact existed","Approved artifact","Artifact mismatch")):
            print("FAIL:",str(e))
        else:print("FAIL: local quality validation error")
    return 1
if __name__=="__main__":raise SystemExit(main())
