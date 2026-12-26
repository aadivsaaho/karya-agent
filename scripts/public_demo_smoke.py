"""Real browser checks of the no-key hosted entrypoint (loopback test origin)."""
import os,tempfile,threading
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
                page.goto(server.origin);visitor.goto(server.origin)
                expect(page.locator(".public-notice")).to_contain_text("NO API CREDITS")
                expect(page.locator(".voice-console")).to_be_hidden()
                expect(page.locator("#mode option[value=live]")).to_have_attribute("disabled","")
                expect(page.locator("#mode option[value=prism]")).to_have_attribute("disabled","")
                page.locator("#sampleTe").click()
                page.locator("#plan").click()
                expect(page.locator("#modeBadge")).to_have_text("LOCAL DEMO")
                page.locator("#cards .is-recommended").click()
                expect(page.locator("#approval")).to_be_visible()
                expect(page.locator("#outcome")).to_be_hidden()
                page.locator("#execute").click()
                expect(page.locator("#outcome")).to_be_visible()
                expect(page.locator("#integrity")).to_contain_text("VERIFIED")
                download_link=page.locator("#receipt a").first
                href=download_link.get_attribute("href")
                with page.expect_download() as download:download_link.click()
                assert download.value.path().stat().st_size>0
                assert visitor.request.get(server.origin+href).status==404
                page.reload()
                expect(page.locator("#outcome")).to_be_visible()
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                assert not errors,errors
                other.close();first.close()
                print(f"PASS: public {name} demo, disabled live/voice, real download, private visitor session, reload")
            browser.close()
    finally:server.shutdown();server.server_close();t.join()
