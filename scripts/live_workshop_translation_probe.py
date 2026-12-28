"""Opt-in one-call diagnostic on the public fictional 331-byte workshop sample.

Run only in an explicitly authorized secret-bearing manual environment:
KARYA_APPROVE_WORKSHOP_TRANSLATION_PROBE=YES python scripts/live_workshop_translation_probe.py
Never run from no-credit CI. No retries, no user text, no production session.
"""
import hashlib, json, os, sys
from pathlib import Path
from urllib.request import urlopen
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from engine import english_workshop_candidates
from result_translation import translate
from sarvam import SarvamError, parse_structured_payload

SHA="066e2c7db4e783a6414fa4fb4cae50181e6c7386d25eb06bf9b578ed0765b0b1"
def main():
    if os.getenv("KARYA_APPROVE_WORKSHOP_TRANSLATION_PROBE")!="YES":
        print("Skipped: explicit one-call approval not set.")
        return 2
    key=os.getenv("SARVAM_API_KEY")
    if not key:
        print("Skipped: Sarvam key unavailable.")
        return 2
    source=english_workshop_candidates()[0].content
    if len(source.encode())!=331 or hashlib.sha256(source.encode()).hexdigest()!=SHA:
        print("Skipped: fictional source fixture changed.")
        return 2
    captured=[]; calls=0
    class Response:
        def __init__(self,raw):self.raw=raw
        def __enter__(self):return self
        def __exit__(self,*args):return False
        def read(self,n=-1):return self.raw if n<0 else self.raw[:n]
    def once(req,timeout):
        nonlocal calls
        if calls:raise RuntimeError("No retry allowed")
        calls+=1
        with urlopen(req,timeout=timeout) as res:
            raw=res.read(128001)
        if len(raw)<=128000:captured.append(raw)
        return Response(raw)
    try:
        result=translate(source,"te-IN",key,once)
    except SarvamError as exc:
        print("WORKSHOP_TRANSLATION_FAILED",exc.diagnostics.get("category","unknown"),str(exc)[:200])
        # Only fictional fixture content, not raw envelopes/keys/headers.
        if captured:
            try:
                payload,_=parse_structured_payload(json.loads(captured[0]))
                if isinstance(payload,dict) and isinstance(payload.get("content"),str):
                    print("WORKSHOP_TRANSLATION_FIXTURE",json.dumps(payload["content"][:7200],ensure_ascii=False))
            except (ValueError,TypeError,SarvamError):pass
        print("WORKSHOP_TRANSLATION_CALLS",calls)
        return 1
    print("WORKSHOP_TRANSLATION_PASS",SHA,hashlib.sha256(result.encode()).hexdigest())
    print("WORKSHOP_TRANSLATION_FIXTURE",json.dumps(result,ensure_ascii=False))
    print("WORKSHOP_TRANSLATION_CALLS",calls)
    return 0
if __name__=="__main__":raise SystemExit(main())
