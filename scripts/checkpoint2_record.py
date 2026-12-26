"""One authorized live Sarvam 105B call, fictional goal, actual browser capture.
Never show or print credentials. No retry, no Prism, no voice calls.
"""
import base64, hashlib, os, subprocess, tempfile, threading, time
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from server import make_server

GOAL = "Create a brief, free 15-minute study session plan for two fictional college students. Allocate 5 minutes to introduction and 10 to practice. Venue not confirmed. Return a useful local Markdown draft; do not contact anyone."
def main():
    if not os.getenv("SARVAM_API_KEY"):
        raise SystemExit("Key unavailable; no request made.")
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        server=make_server(0,d/"data")
        thread=threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        try:
            with sync_playwright() as pw:
                browser=pw.chromium.launch(headless=True)
                ctx=browser.new_context(viewport={"width":630,"height":1120},record_video_dir=d/"video",record_video_size={"width":630,"height":1120},reduced_motion="reduce",accept_downloads=True)
                page=ctx.new_page()
                video=page.video
                page.goto(f"http://127.0.0.1:{server.server_address[1]}")
                expect(page.locator("#mode option[value=live]")).to_be_enabled()
                page.locator("#goal").fill(GOAL)
                page.locator("#mode").select_option("live")
                # Exactly one button click; no retry. Server has durable cap of one call.
                page.locator("#plan").click()
                expect(page.locator("#modeBadge")).to_have_text("SARVAM 105B",timeout=120000)
                expect(page.locator("#cards .option")).not_to_have_count(0)
                # This is continuous recorded browser footage, not a screenshot montage.
                # Hold the actual live badge, then review an option and approve a real file.
                page.evaluate("window.scrollTo(0,0)")
                page.wait_for_timeout(2700)
                page.locator("#strategy").scroll_into_view_if_needed()
                page.wait_for_timeout(3200)
                page.locator("#cards .is-recommended").click()
                expect(page.locator("#preview")).to_be_visible()
                page.locator("#approval").scroll_into_view_if_needed()
                page.wait_for_timeout(4100)
                page.locator("#execute").click()
                expect(page.locator("#receipt")).to_contain_text("Verified local artifact",timeout=10000)
                expect(page.locator("#integrity")).to_have_text("CHAIN VERIFIED")
                page.locator("#outcome").scroll_into_view_if_needed()
                page.wait_for_timeout(5200)
                ctx.close()
                raw=Path(video.path())
                browser.close()
            # Last 15 seconds contain the live result, user route review and verified artifact.
            output=d/"checkpoint2.mp4"
            subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-sseof","-15.4","-i",str(raw),"-t","15","-vf","fps=20,format=yuv420p","-an","-c:v","libx264","-preset","fast","-crf","28","-movflags","+faststart",str(output)],check=True)
            clip=output.read_bytes()
            if not clip or len(clip)>1200000:
                raise SystemExit("Recording exceeded safe log size; no retry.")
            print("CHECKPOINT2_RECORDING_SHA256="+hashlib.sha256(clip).hexdigest())
            encoded=base64.b64encode(clip).decode("ascii")
            for i in range(0,len(encoded),12000):
                print(f"CHECKPOINT2_VIDEO_{i//12000:03d}="+encoded[i:i+12000])
            print("CHECKPOINT2_VIDEO_END="+str(len(encoded)))
            print("PASS: one real Sarvam 105B plan, human-style browser approval and verified local artifact; 15-second actual Chromium video")
        finally:
            server.shutdown()
            server.server_close()
if __name__=="__main__":
    main()
