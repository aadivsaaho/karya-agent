"""Manual six-call maximum speech wiring test using synthetic phrases.
No raw audio, prompts, keys or transcripts are logged. No real dialect claim.
"""
import os,sys
from voice import speak,transcribe
from sarvam import SarvamError
key=os.getenv("SARVAM_API_KEY")
if not key:
    print("SKIPPED: SARVAM_API_KEY secret missing")
    sys.exit(2)
run={"options":[{"title":"Workshop agenda"}],"attempted":[],"receipt":None,"valid_chain":True}
try:
    for lang in ("en-IN","te-IN","hi-IN"):
        audio=speak(run,lang,key)
        print("PASS: Bulbul",lang,"returned valid MP3")
        result=transcribe({"audio":audio["audio"],"mime":"audio/mpeg","language":lang},key)
        # Synthetic round-trip: verify a nonempty response, requested language,
        # and the common workshop keyword (native transliteration also accepted).
        value=result["transcript"].casefold()
        tokens=("workshop","వర్క్","वर्क","वर्कशॉप","వర్క్‌షాప్")
        if not any(t in value for t in tokens):
            print("FAIL: Saaras",lang,"did not preserve the synthetic workshop keyword")
            sys.exit(1)
        if result["reply_language"]!=lang:
            print("FAIL: language routing mismatch",lang)
            sys.exit(1)
        print("PASS: Saaras",lang,"transcribed synthetic speech and preserved keyword")
    print("PASS: 3 synthetic language round-trips; max 6 calls; not a real Hyderabadi accent test")
except SarvamError as e:
    print("FAIL:",str(e));sys.exit(1)
