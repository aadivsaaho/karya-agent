"""Manual, bounded 105B + Prism end-to-end integration smoke test.
Requires a key in environment; never prints key, raw model output or private data.
Uses only a fixed synthetic synthetic goal; at most two live calls, no retries.
"""
import os,sys,tempfile
from engine import apply_critique,verify_chain,digest
from sarvam import plan,critique,SarvamError
from server import Store
key=os.environ.get("SARVAM_API_KEY")
if not key:
    print("SKIPPED: repository SARVAM_API_KEY secret not configured.")
    sys.exit(2)
goal="Create a concise actionable brief to organize a fictional student study session on algebra. Given facts: Saturday, 3 learners, need a 30-minute agenda. This is synthetic data."
try:
    actions=plan(goal,key)
    print("PASS: live Sarvam 105B returned",len(actions),"valid candidates")
    judgments=critique(goal,actions,key)
    print("PASS: live Sarvam Prism returned",len(judgments),"valid candidate opinions")
    revised=apply_critique(actions,judgments)
    with tempfile.TemporaryDirectory() as path:
        store=Store(path);run=store.create(goal,"prism",revised,judgments)
        result=store.execute(run["id"],run["options"][0]["id"],True)
        assert result["receipt"] and verify_chain(result["events"])
        artifact=store.artifact(result["id"],result["options"][0]["id"])
        assert digest(artifact)==result["receipt"]["sha256"]
        print("PASS: approved synthetic artifact created, read-back verified, audit matches")
except SarvamError as e:
    print("FAIL:",str(e))
    sys.exit(1)
