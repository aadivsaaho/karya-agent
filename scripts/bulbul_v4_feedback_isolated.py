"""One isolated Bulbul-v4 feedback run. Never invoked by production or default CI."""
import argparse, hashlib, json, math, os, pathlib, re, subprocess, sys, time, wave
from urllib.request import build_opener, HTTPRedirectHandler, Request
import base64, voice

CASES = (
    ("en", "en-IN", "simran_en_customer", "Hyderabad workshop: 29 December at 10:30 AM, ₹2,450 budget; HTML/CSS and PDF"),
    ("te", "te-IN", None, "హైదరాబాద్ నుంచి యాదాద్రి ప్రయాణం: డిసెంబర్ 29, ఉదయం 10:30, ₹2,450; PDF మరియు checklist"),
    ("hi", "hi-IN", "simran_enhi_customer", "हैदराबाद की कार्यशाला: 29 दिसंबर, सुबह 10:30 बजे, ₹2,450; HTML/CSS और PDF"),
)
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise RuntimeError("Unexpected redirect; stopped without retry")
def data(lang, title):
    return {"options":[{"title":title},{"title":"Alternative"}]}
def preflight():
    for label,lang,speaker,title in CASES:
        text=voice.summary(data(lang,title),lang)
        assert 0<len(text)<=voice.MAX_SPEECH
        assert all(x in text for x in ("29","10:30","2,450","PDF"))
        print(json.dumps({"case":label,"language":lang,"speaker":speaker,"text":text,"chars":len(text)},ensure_ascii=False))
    print("No credentials or provider calls used.")
def run(te_voice):
    key=os.environ.get("SARVAM_API_KEY")
    if not key: raise RuntimeError("Missing secret")
    if not re.fullmatch(r"[a-z0-9]+_te_[a-z0-9_]+",te_voice):raise ValueError("Select a confirmed Telugu persona ID")
    out=pathlib.Path("tts-feedback-evidence");out.mkdir(exist_ok=True)
    manifest={"model":"bulbul:v4-flash","note":"Synthetic KARYA voice-summary cases; isolated evaluation, not deployed. Exactly one attempted call per case; stop on first failure; no retries.","attempts":[]}
    opener=build_opener(NoRedirect())
    voice.TTS_MODEL="bulbul:v4-flash"
    for label,lang,speaker,title in CASES:
        voice.SPEAKER=speaker or te_voice
        item={"case":label,"language":lang,"speaker":voice.SPEAKER,"text":voice.summary(data(lang,title),lang)}
        manifest["attempts"].append(item)
        def open_fn(req, timeout):
            # Same KARYA REST integration, with explicit numeric normalisation for this evaluation.
            assert req.full_url=="https://api.sarvam.ai/text-to-speech"
            payload=json.loads(req.data)
            assert payload["model"]=="bulbul:v4-flash"
            payload["enable_preprocessing"]=True
            item["payload"]=payload
            safe_req=Request(req.full_url,data=json.dumps(payload,ensure_ascii=False).encode(),headers={"api-subscription-key":key,"Content-Type":"application/json"},method="POST")
            return opener.open(safe_req,timeout=timeout)
        start=time.monotonic()
        try:
            result=voice.speak(data(lang,title),lang,key,open_fn)
            item["rest_elapsed_s"]=round(time.monotonic()-start,3)
            audio=base64.b64decode(result["audio"],validate=True)
            p=out/(label+".mp3");p.write_bytes(audio)
            item.update({"bytes":len(audio),"sha256":hashlib.sha256(audio).hexdigest(),"mime":result["mime"]})
            # Decode locally only, using ffmpeg; never synthesise or transcribe with another service.
            wav=out/(label+".wav")
            subprocess.run(["ffmpeg","-nostdin","-loglevel","error","-i",str(p),"-ac","1","-c:a","pcm_s16le",str(wav)],check=True)
            with wave.open(str(wav),"rb") as w:
                import array
                samples=array.array("h",w.readframes(w.getnframes()))
                if sys.byteorder!="little":samples.byteswap()
                assert samples
                n=len(samples)
                rate=w.getframerate()
                item.update({"decoded_duration_s":round(n/rate,3),"decoded_sample_rate":rate,"peak_pcm":max(abs(x) for x in samples),"clipped_pcm_samples":sum(abs(x)>=32767 for x in samples),"rms_pcm":round(math.sqrt(sum(x*x for x in samples)/n),2)})
            item["status"]="success"
        except Exception as exc:
            item["rest_elapsed_s"]=round(time.monotonic()-start,3)
            item["status"]="failed"
            item["failure_category"]=str(getattr(exc,"diagnostics",{}).get("category",type(exc).__name__))[:80]
            (out/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
            print(json.dumps({k:v for k,v in item.items() if k!="payload"},ensure_ascii=False))
            raise SystemExit("Stopped; no retry or later calls.")
        (out/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
        print(json.dumps({k:v for k,v in item.items() if k!="payload"},ensure_ascii=False))
    print("Completed three calls; no retries.")
if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--preflight",action="store_true")
    parser.add_argument("--live-confirmed-telugu-voice")
    args=parser.parse_args()
    if args.preflight and not args.live_confirmed_telugu_voice:preflight()
    elif args.live_confirmed_telugu_voice and not args.preflight:run(args.live_confirmed_telugu_voice)
    else:parser.error("Choose exactly one explicit mode.")
