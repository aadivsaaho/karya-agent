"""One owner-authorized live validation call on an isolated branch.
The synthetic test checks content before approval. No retries or other APIs.
"""
import base64, hashlib, os, re, tempfile, threading
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from server import make_server
from unittest.mock import patch
GOAL="Create a 45-minute free workshop agenda for 15 fictional college coding club beginners on Saturday. Allocate 5 minutes for introductions, 10 for demonstration, 20 for practice and 10 for questions. The venue is not confirmed. Provide a usable English Markdown agenda and a different useful alternative. Do not contact anyone."
def qualified(o):
    text=(o["title"]+" "+o["content"]).casefold()
    nums=re.findall(r"\b\d+\b",text)
    return o["tool"]=="markdown" and all(n in nums for n in ["45","15","5","10","20"]) and ("free" in text or "zero" in text) and "venue" in text and ("not confirmed" in text or "unconfirmed" in text or "not yet confirmed" in text) and ("agenda" in text or "workshop" in text) and len(o["content"])>=100
def emit(raw):
    b=raw.read_bytes()
    if not b or len(b)>3000000: raise RuntimeError("Raw recording missing or oversized; no retry.")
    enc=base64.b64encode(b).decode()
    print("QUALITY_RAW_SHA256="+hashlib.sha256(b).hexdigest(),flush=True)
    for i in range(0,len(enc),12000): print(f"QUALITY_RAW_{i//12000:03d}="+enc[i:i+12000],flush=True)
    print("QUALITY_RAW_END="+str(len(enc)),flush=True)
def main():
    if not os.getenv("SARVAM_API_KEY"): raise SystemExit("No key; no live request.")
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp);server=make_server(0,d/"data");thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        try:
            with patch("server.sarvam.critique",side_effect=AssertionError("Prism not authorized")),patch("server.voice.transcribe",side_effect=AssertionError("Saaras not authorized")),patch("server.voice.speak",side_effect=AssertionError("Bulbul not authorized")):
                with sync_playwright() as pw:
                    browser=pw.chromium.launch(headless=True)
                    ctx=browser.new_context(viewport={"width":630,"height":1120},record_video_dir=d/"video",record_video_size={"width":630,"height":1120},reduced_motion="reduce",accept_downloads=True)
                    page=ctx.new_page();v=page.video;problem=None;verified=None
                    try:
                        page.goto(f"http://127.0.0.1:{server.server_address[1]}")
                        expect(page.locator("#mode option[value=live]")).to_be_enabled()
                        page.locator("#goal").fill(GOAL)
                        page.locator("#mode").select_option("live")
                        with page.expect_response(lambda r:r.url.endswith("/api/plan"),timeout=50000) as result:
                            page.locator("#plan").click()
                        response=result.value
                        data=response.json()
                        if not response.ok:
                            print("QUALITY_REJECTED: live plan refused by local validation or provider error; no execution.",flush=True)
                            raise RuntimeError("Live quality validation did not produce an acceptable plan.")
                        expect(page.locator("#modeBadge")).to_have_text("SARVAM 105B")
                        qualifying=[(i,x) for i,x in enumerate(data["options"]) if qualified(x)]
                        if not qualifying:
                            print("QUALITY_REJECTED: valid structure but no agenda preserved all required synthetic facts.",flush=True)
                            raise RuntimeError("No qualifying artifact; no approval.")
                        idx,opt=qualifying[0]
                        page.evaluate("window.scrollTo(0,0)")
                        page.wait_for_timeout(2500)
                        page.locator("#strategy").scroll_into_view_if_needed()
                        page.wait_for_timeout(3000)
                        page.locator("#cards .option").nth(idx).click()
                        expect(page.locator("#preview")).to_have_text(opt["content"])
                        page.wait_for_timeout(3500)
                        page.locator("#execute").click()
                        expect(page.locator("#receipt")).to_contain_text("Verified local artifact")
                        expect(page.locator("#integrity")).to_have_text("CHAIN VERIFIED")
                        with page.expect_download() as download:
                            page.get_by_text("Download artifact").click()
                        actual=Path(download.value.path()).read_bytes()
                        if actual!=opt["content"].encode():raise RuntimeError("Downloaded bytes do not match approved draft.")
                        verified=hashlib.sha256(actual).hexdigest()
                        page.locator("#outcome").scroll_into_view_if_needed()
                        page.wait_for_timeout(5000)
                    except Exception as exc:
                        problem=exc
                    finally:
                        ctx.close();raw=Path(v.path());browser.close();emit(raw)
                    if problem:raise problem
                    print("QUALITY_VERIFIED_ARTIFACT_SHA256="+verified,flush=True)
                    print("PASS: one real 105B call; actual agenda preserved synthetic constraints and downloaded bytes matched.",flush=True)
        finally:
            server.shutdown();server.server_close()
if __name__=="__main__": main()
