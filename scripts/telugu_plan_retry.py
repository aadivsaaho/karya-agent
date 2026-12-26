"""One manually approved Telugu 105B-only retry on normalized synthetic facts.

Prior run 51927152757 verified speech and critical facts but could not verify
agenda timing. Its raw transcript was not retained: this is a text-only
retest on the same known synthetic facts, not a rerun of the original audio.
No voice requests, no automatic retries, no raw model logs.
"""
import json
import os
import re
import tempfile
from engine import digest, verify_chain
from sarvam import plan,SarvamError
from server import Store
from scripts.agenda_blocks import verify_agenda_minutes
from scripts.telugu_voice_validation import SCRIPT,AGENDA,norm,agenda_issues

def run(key,planner=plan):
    goal=SCRIPT+"\nధృవీకరించిన వివరాలు: శనివారం, 15 మంది, 45 నిమిషాలు, ఉచితం, వేదిక ఖరారు కాలేదు. ఒక తెలుగు అజెండా, ఒక వేరే చెక్‌లిస్ట్ ఇవ్వండి. అజెండా యొక్క content లోనే ఆ వివరాలు ఉండాలి. ప్రతి కార్యక్రమానికి పూర్తి పంక్తి '- N నిమిషాలు: కార్యాచరణ' (N అంకెల్లో). కనీసం 3 కార్యక్రమాలు; ప్రతి సమయం ధన సంఖ్య; మొత్తం 45. సమయాలను కలిపి చూసి సరిగా ఉన్నప్పుడు మాత్రమే JSON ఇవ్వండి."
    actions=planner(goal,key)
    candidates=[a for a in actions if a.tool=="markdown" and re.search(AGENDA,norm(a.title+" "+a.content))]
    if len(candidates)!=1:raise ValueError("105B did not return one explicit agenda")
    a=candidates[0]
    issues=agenda_issues(a.content)
    ok,timing=verify_agenda_minutes(a.content)
    if issues or not ok:
        raise ValueError("Agenda not verified: "+", ".join(issues)+"; blocks="+str(timing["blocks"])+"; minutes_sum="+str(timing["minutes_sum"]))
    print("PASS: Telugu 105B normalized synthetic facts, time blocks",timing["blocks"],"total",timing["minutes_sum"],flush=True)
    with tempfile.TemporaryDirectory() as root:
        store=Store(root)
        r=store.create(SCRIPT,"live",actions)
        if r["receipt"]:raise ValueError("Artifact existed before approval")
        r=store.execute(r["id"],a.id,True)
        if not r["receipt"] or not verify_chain(r["events"],r["head"]):raise ValueError("Approved artifact or audit failed")
        data=store.artifact(r["id"],a.id)
        if data!=a.content.encode() or digest(data)!=r["receipt"]["sha256"]:raise ValueError("Artifact mismatch")
    print("PASS: approved Telugu artifact verified; one text-only 105B retest; original voice chain not rerun",flush=True)

def main():
    key=os.getenv("SARVAM_API_KEY")
    if not key or os.getenv("KARYA_APPROVE_TELUGU_PLAN_RETRY")!="yes":
        print("NOT RUN: explicit Telugu plan retry approval and key required")
        return 2
    try:
        run(key)
        return 0
    except SarvamError as e:
        print("FAIL:",str(e),json.dumps(e.diagnostics,sort_keys=True))
    except ValueError as e:
        if str(e).startswith(("105B did not return","Agenda not verified","Artifact existed","Approved artifact","Artifact mismatch")):
            print("FAIL:",str(e))
        else:print("FAIL: local quality validation error")
    return 1
if __name__=="__main__":
    raise SystemExit(main())
