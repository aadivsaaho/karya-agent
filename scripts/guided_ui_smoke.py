"""First-visit usability regression: real browser, no Sarvam calls."""
import os, tempfile, threading, base64
from playwright.sync_api import sync_playwright, expect
from server import make_server
with tempfile.TemporaryDirectory() as root:
    server=make_server(0,root);t=threading.Thread(target=server.serve_forever,daemon=True);t.start()
    base=f'http://127.0.0.1:{server.server_address[1]}'
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(headless=True,executable_path=os.getenv('KARYA_BROWSER_EXECUTABLE') or None,args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
            for size in [(390,844),(1366,900)]:
                page=browser.new_page(viewport={'width':size[0],'height':size[1]},accept_downloads=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(base)
                expect(page.locator('.example')).to_have_count(3);expect(page.locator('.hero-cta')).to_be_visible();expect(page.locator('#intent')).to_be_hidden()
                if size[0]==390:
                    shot=page.screenshot(type='jpeg',quality=62,animations='disabled');print('KARYA_GUIDED_OPENING_JPEG='+base64.b64encode(shot).decode(),flush=True)
                page.locator('.example[data-example=email]').click();expect(page.locator('#goal')).to_have_value('I have kept delaying a polite email to my teacher asking for an extension on my college assignment. Draft it without inventing a reason.')
                expect(page.locator('#strategy')).to_be_hidden();expect(page.locator('#mode')).to_be_hidden();expect(page.locator('#plan')).to_be_visible()
                page.locator('#plan').click();expect(page.locator('#strategy')).to_be_visible();expect(page.locator('#intent')).to_be_hidden();expect(page.locator('#cards .option .score').first).to_be_hidden()
                page.locator('#backToTask').click();assert 'teacher' in page.locator('#goal').input_value()
                page.locator('#goal').fill('Prepare a polite extension email to my teacher. The reason is not confirmed.');page.locator('#plan').click();expect(page.locator('#strategy')).to_be_visible()
                page.locator('#cards .is-recommended').click();expect(page.locator('#approval')).to_be_visible();expect(page.locator('#strategy')).to_be_hidden();expect(page.locator('#preview')).to_be_visible()
                page.locator('#execute').click();expect(page.locator('#outcome')).to_be_visible();expect(page.locator('#receipt')).to_contain_text('Verified local artifact')
                expect(page.locator('#receipt .final-document')).to_be_visible();expect(page.get_by_text('Print / save PDF')).to_be_visible();expect(page.locator('#approval')).to_be_hidden()
                if size[0]==390:
                    shot=page.screenshot(type='jpeg',quality=62,animations='disabled');print('KARYA_GUIDED_RESULT_JPEG='+base64.b64encode(shot).decode(),flush=True)
                with page.expect_download() as dl: page.get_by_text('Download artifact').click()
                assert dl.value.path().stat().st_size>0
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1');assert not errors,errors
                page.locator('#newTask').click();expect(page.locator('#goal')).to_have_value('');page.close()
                print('PASS: guided first visit, examples, edit/back, output preview, verified download, no horizontal overflow',size,flush=True)
            browser.close()
    finally:server.shutdown();server.server_close();t.join()
