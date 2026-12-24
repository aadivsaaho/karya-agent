"""Browser regression test of KARYA's local UI; no Sarvam requests or real user data."""
import tempfile, threading, base64
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from server import make_server

def check_mobile(page):
    page.goto(base)
    expect(page.locator("h1")).to_contain_text("Act with proof")
    expect(page.locator('.native-phrase')).to_be_visible()
    expect(page.locator('[data-step="1"]')).to_have_attribute('aria-current','step')
    assert page.locator(".mark").evaluate("(img) => img.complete && img.naturalWidth > 0"), "Brand mark did not load"
    page.locator("#sample").click()
    page.locator("#plan").click()
    expect(page.locator("#cards .option")).to_have_count(3)
    expect(page.locator('[data-step="2"]')).to_have_attribute("aria-current","step")
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"), page.evaluate("({width:innerWidth,scroll:document.documentElement.scrollWidth,offenders:[...document.querySelectorAll('body *')].filter(e=>e.getBoundingClientRect().right>innerWidth+1).slice(0,8).map(e=>({tag:e.tagName,class:e.className,right:e.getBoundingClientRect().right}))})")
    page.locator("#cards .option").first.click()
    expect(page.locator("#preview")).to_be_visible()
    expect(page.locator('[data-step="3"]')).to_have_attribute("aria-current","step")
    page.locator("#fail").check()
    page.locator("#execute").click()
    expect(page.locator("#receipt")).to_contain_text("Recommended recovery")
    page.locator("#cards .option:not(:disabled)").first.click()
    page.locator("#execute").click()
    expect(page.locator("#receipt")).to_contain_text("Verified local artifact")
    expect(page.locator("#integrity")).to_have_text("CHAIN VERIFIED")
    expect(page.locator('[data-step="4"]')).to_have_attribute("aria-current","step")
    page.reload()
    expect(page.locator("#receipt")).to_contain_text("Verified local artifact")
    expect(page.locator('[data-step="4"]')).to_have_attribute("aria-current","step")
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"), page.evaluate("({width:innerWidth,scroll:document.documentElement.scrollWidth,offenders:[...document.querySelectorAll('body *')].filter(e=>e.getBoundingClientRect().right>innerWidth+1).slice(0,8).map(e=>({tag:e.tagName,class:e.className,right:e.getBoundingClientRect().right}))})")
    with page.expect_download() as dl:
        page.get_by_text("Download artifact").click()
    assert dl.value.suggested_filename=="karya-artifact.md"

with tempfile.TemporaryDirectory() as data:
    server=make_server(0,data)
    t=threading.Thread(target=server.serve_forever,daemon=True);t.start()
    base=f"http://127.0.0.1:{server.server_address[1]}"
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(headless=True)
            for name,w,h in (("mobile",390,844),("desktop",1366,900)):
                page=browser.new_page(viewport={"width":w,"height":h})
                errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
                check_mobile(page)
                assert not errors, errors
                print(f"PASS: {name} ({w}x{h}) plan, approval, recovery, verification, persistence and download")
                if name == "mobile":
                    page.evaluate("window.scrollTo(0,0)")
                    screenshot=page.screenshot(type="jpeg",quality=65,full_page=True,animations="disabled")
                    if len(screenshot)<180000:
                        # Synthetic fixture only. Log-based evidence avoids artifact storage fees.
                        print("KARYA_SYNTHETIC_MOBILE_JPEG="+base64.b64encode(screenshot).decode())
                page.close()
            browser.close()
    finally:
        server.shutdown();server.server_close()
