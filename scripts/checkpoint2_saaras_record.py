"""One explicitly authorized Saaras call with a generated, non-personal voice sample.
Browser captures the real KARYA microphone flow. Export raw video before validation.
No 105B, TTS, retries, credentials in recording, or personal audio.
"""
import base64, hashlib, os, subprocess, tempfile, threading, wave
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from server import make_server
from unittest.mock import patch

SAMPLE="Plan a free study session for ten students tomorrow."
def make_wav(d):
    src=d/"generated.wav"; out=d/"microphone.wav"
    subprocess.run(["espeak-ng","-v","en-us","-s","145","-w",str(src),SAMPLE],check=True)
    with wave.open(str(src),"rb") as f:
        params=f.getparams(); samples=f.readframes(f.getnframes())
    assert params.nchannels==1 and params.sampwidth==2
    with wave.open(str(out),"wb") as f:
        f.setparams(params)
        f.writeframes(b"\0"*(params.framerate*params.sampwidth//2)+samples+b"\0"*(params.framerate*params.sampwidth*5))
    return out, max(4500,int(len(samples)/params.sampwidth/params.framerate*1000)+1000)
def emit_raw(raw):
    clip=raw.read_bytes()
    if not clip or len(clip)>3000000:raise SystemExit("Raw recording unavailable or exceeds safe log size; no repeat.")
    print("SAARAS_RAW_SHA256="+hashlib.sha256(clip).hexdigest(),flush=True)
    encoded=base64.b64encode(clip).decode("ascii")
    for i in range(0,len(encoded),12000):print(f"SAARAS_RAW_{i//12000:03d}="+encoded[i:i+12000],flush=True)
    print("SAARAS_RAW_END="+str(len(encoded)),flush=True)
def main():
    if not os.getenv("SARVAM_API_KEY"):raise SystemExit("Key missing; no request made.")
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp);wav,record_ms=make_wav(d)
        server=make_server(0,d/"data")
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        try:
            # Defend against unintended other provider calls.
            with patch("server.sarvam.plan",side_effect=AssertionError("105B not authorized")), patch("server.sarvam.critique",side_effect=AssertionError("Prism not authorized")), patch("server.voice.speak",side_effect=AssertionError("Bulbul not authorized")):
                with sync_playwright() as pw:
                    browser=pw.chromium.launch(headless=True,args=["--use-fake-device-for-media-stream","--use-fake-ui-for-media-stream",f"--use-file-for-fake-audio-capture={wav}"])
                    ctx=browser.new_context(viewport={"width":630,"height":1120},record_video_dir=d/"video",record_video_size={"width":630,"height":1120},reduced_motion="reduce",permissions=["microphone"])
                    page=ctx.new_page();video=page.video;problem=None;transcript=""
                    try:
                        page.goto(f"http://127.0.0.1:{server.server_address[1]}")
                        expect(page.locator("#recordVoice")).to_be_enabled()
                        page.locator("#voiceLang").select_option("en-IN")
                        page.locator("#recordVoice").scroll_into_view_if_needed()
                        page.wait_for_timeout(1000)
                        page.locator("#recordVoice").click()
                        expect(page.locator("#recordVoice")).to_have_text("Stop recording")
                        page.wait_for_timeout(record_ms)
                        page.locator("#recordVoice").click()
                        expect(page.locator("#transcribeVoice")).to_be_enabled()
                        page.wait_for_timeout(500)
                        # The only permitted live request.
                        page.locator("#transcribeVoice").click()
                        expect(page.locator("#voiceReview")).to_be_visible(timeout=90000)
                        transcript=page.locator("#goal").input_value()
                        page.locator("#goal").scroll_into_view_if_needed()
                        page.wait_for_timeout(4500)
                        # Preserve this result unedited for honest review.
                    except Exception as exc:
                        problem=exc
                    finally:
                        ctx.close();raw=Path(video.path());browser.close()
                        emit_raw(raw)
                    if problem:raise problem
                    words="".join(c.casefold() for c in transcript if c.isalnum())
                    if len(words)<12 or "student" not in words or "study" not in words:
                        raise SystemExit("Actual transcript did not meet the synthetic semantic check; raw capture preserved, no repeat.")
                    print("SAARAS_SYNTHETIC_TRANSCRIPT="+transcript,flush=True)
                    print("PASS: one actual Saaras request from KARYA browser microphone; transcript displayed for user review. No other API calls.",flush=True)
        finally:
            server.shutdown();server.server_close()
if __name__=="__main__": main()
