"""One per-stage approved synthetic Telugu or English, using Hindi-proven planner."""
import argparse,os,shutil,json
from sarvam import SarvamError
from scripts.hindi_structured_voice_validation import run
def main():
    parser=argparse.ArgumentParser();parser.add_argument("language",choices=["te-IN","en-IN"]);args=parser.parse_args()
    key=os.getenv("SARVAM_API_KEY")
    if not key or os.getenv("KARYA_APPROVE_STRUCTURED_VOICE_LANGUAGE")!=args.language:
        print("NOT RUN: exact language-specific approval and key required");return 2
    if not shutil.which("ffprobe"):
        print("NOT RUN: ffprobe preflight missing; zero calls");return 2
    try:run(key,lang=args.language);return 0
    except SarvamError as e:print("FAIL:",str(e),json.dumps(e.diagnostics,sort_keys=True))
    except (TypeError,KeyError,ValueError) as e:
        safe=("Audio exceeds controlled clip limit","Saaras language mismatch","Saaras critical facts not verified","Reviewed synthetic facts not confirmed","Artifact existed before approval","Approved artifact or audit failed","Artifact mismatch")
        print("FAIL:",str(e) if isinstance(e,ValueError) and str(e).startswith(safe) else "Local voice or artifact validation")
    return 1
if __name__=="__main__":raise SystemExit(main())
