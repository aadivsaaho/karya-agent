"""Real browser checks of the no-key hosted entrypoint (loopback test origin)."""
import os,tempfile,threading,json
from playwright.sync_api import sync_playwright,expect
from public_demo import make_public_server

with tempfile.TemporaryDirectory() as root:
    server=make_public_server(0,"http://127.0.0.1:0",root)
    t=threading.Thread(target=server.serve_forever,daemon=True);t.start()
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(headless=True,executable_path=os.getenv("KARYA_BROWSER_EXECUTABLE") or None)
            for name,w,h in (("mobile",390,844),("desktop",1366,900)):
                first=browser.new_context(viewport={"width":w,"height":h},accept_downloads=True)
                other=browser.new_context(viewport={"width":w,"height":h})
                page=first.new_page();visitor=other.new_page()
                errors=[];page.on("pageerror",lambda err:errors.append(str(err)))
                page.goto(server.origin+"/?advanced=1");visitor.goto(server.origin+"/?advanced=1")
                expect(page.locator(".public-notice")).to_contain_text("NO API CREDITS")
                expect(page.locator(".voice-console")).to_be_hidden()
                expect(page.locator("#mode option[value=live]")).to_have_attribute("disabled","")
                expect(page.locator("#mode option[value=prism]")).to_have_attribute("disabled","")
                page.locator("#sampleTe").click()
                page.locator("#typedConfirmed").check();page.locator("#plan").click()
                expect(page.locator("#modeBadge")).to_have_text("LOCAL DEMO")
                page.locator("#cards .is-recommended").click()
                expect(page.locator("#approval")).to_be_visible()
                expect(page.locator("#outcome")).to_be_hidden()
                page.locator("#execute").click()
                expect(page.locator("#outcome")).to_be_visible()
                expect(page.locator("#integrity")).to_contain_text("VERIFIED")
                expect(page.locator("#actionCoach")).to_be_visible()
                expect(visitor.locator("#actionCoach")).to_be_hidden()
                assert page.evaluate("sessionStorage.getItem('karya-action-v1')") is None
                page.locator("#coachBlocker").select_option("information")
                expect(page.locator("#coachRecovery")).to_contain_text("Leave it marked unknown")
                assert page.evaluate("sessionStorage.getItem('karya-action-v1')") is None
                page.locator("#actionCoach > details > summary").click()
                page.locator("#coachEnable").click()
                expect(page.locator("#coachMetrics")).to_be_visible()
                assert json.loads(page.locator("#coachReport").text_content())["time_to_start_seconds"] is None
                expect(page.locator("#coachOutcome option[value=complete]")).to_be_disabled()
                page.locator("#coachStart").click()
                page.locator("#coachOutcome").select_option("partial")
                report=json.loads(page.locator("#coachReport").text_content())
                assert report["started_self_report"] and report["goal_completion_self_report"]=="partial"
                assert report["time_to_start_seconds"]>=0 and "run" not in report
                expect(page.locator("#coachProgress")).to_have_text("Partly complete")
                expect(page.locator("#coachElapsed")).to_contain_text("s from opt-in")
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                assert visitor.evaluate("sessionStorage.getItem('karya-action-v1')") is None
                audit=page.request.get(server.origin+page.locator("#auditDownload").get_attribute("href")).json()
                assert all(e["kind"] in ("planned","approved","verified") for e in audit["events"])

                download_link=page.locator("#receipt a").first
                href=download_link.get_attribute("href")
                with page.expect_download() as download:download_link.click()
                assert download.value.path().stat().st_size>0
                assert visitor.request.get(server.origin+href).status==404
                page.reload()
                expect(page.locator("#outcome")).to_be_visible()
                page.locator("#actionCoach > details > summary").click()
                expect(page.locator("#coachMetrics")).to_be_visible()
                assert json.loads(page.locator("#coachReport").text_content())==report
                page.locator("#coachClear").click()
                expect(page.locator("#coachMetrics")).to_be_hidden()
                assert page.evaluate("sessionStorage.getItem('karya-action-v1')") is None
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                assert not errors,errors
                other.close();first.close()
                print(f"PASS: public {name} demo, disabled live/voice, real download, private visitor session, opt-in momentum, deletion, reload")
            browser.close()
    finally:server.shutdown();server.server_close();t.join()
