"""Record a real KARYA browser session, using only synthetic local-demo inputs."""
import os,tempfile,threading,json
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from public_demo import make_public_server
from engine import verify_chain,digest

out=Path(os.environ.get("KARYA_DEMO_OUTPUT","/tmp/karya-demo-proof"))
out.mkdir(parents=True,exist_ok=True)
with tempfile.TemporaryDirectory() as data:
    server=make_public_server(0,"http://127.0.0.1:0",data)
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(headless=True)
            context=browser.new_context(viewport={"width":1280,"height":800},device_scale_factor=1,record_video_dir=str(out),record_video_size={"width":1280,"height":800},accept_downloads=True)
            page=context.new_page();errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
            page.goto(server.origin);expect(page.locator(".public-notice")).to_be_visible()
            page.wait_for_timeout(2300)
            page.locator(".hero-cta").click();page.wait_for_timeout(1300)
            goal="Plan a free 60-minute AI workshop on Tuesday for 24 beginner students. Include introduction, hands-on practice and questions. Venue not confirmed."
            page.locator("#goal").fill(goal)
            page.locator("#workshopUse").check()
            page.locator("#workshopDay").select_option("Tuesday")
            page.locator("#workshopCount").fill("24")
            page.locator("#workshopMinutes").fill("60")
            page.locator("#workshopLang").select_option("en-IN")
            page.locator("#workshopFree").check()
            page.locator("#workshopUnknown").check()
            page.locator("#workshopConfirmed").check()
            page.locator("#workshopFields").scroll_into_view_if_needed()
            page.wait_for_timeout(2800)
            page.locator("#plan").click();expect(page.locator("#modeBadge")).to_have_text("LOCAL DEMO")
            expect(page.locator("#cards .option")).to_have_count(2)
            page.wait_for_timeout(2600)
            page.locator("#cards .option").filter(has_text="Workshop agenda").first.click()
            expect(page.locator("#preview")).to_contain_text("24 people")
            expect(page.locator("#preview")).to_contain_text("60 minutes")
            expect(page.locator("#outcome")).to_be_hidden()
            preview=page.locator("#preview").inner_text()
            page.wait_for_timeout(3200)
            page.locator("#execute").click()
            expect(page.locator("#integrity")).to_have_text("CHAIN VERIFIED")
            page.wait_for_timeout(2600)
            with page.expect_download() as download:page.get_by_text("Download artifact").click()
            raw=Path(download.value.path()).read_bytes()
            assert raw.decode()==preview
            with page.expect_download() as download:page.locator("#auditDownload").click()
            audit=json.loads(Path(download.value.path()).read_bytes())
            assert verify_chain(audit["events"],audit["head"]) and digest(raw)==audit["receipt"]["sha256"]
            assert audit["events"][0]["meta"]["workshop_review"]["headcount"]==24
            page.wait_for_timeout(2200)
            page.locator("#outcome details summary").click();page.locator("#head").scroll_into_view_if_needed()
            page.wait_for_timeout(3500)
            assert not errors,errors
            video=page.video
            context.close()
            path=video.path(); Path(path).rename(out/"karya-browser.webm")
            browser.close()
            print("PASS actual local browser proof: typed review, 24 attendees, 60 minutes, approval, downloaded file bytes, independent audit; no API calls.")
    finally:server.shutdown();server.server_close();thread.join()
