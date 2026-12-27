"""No-credit UI-language continuity through the user's complete guided workflow."""
import os, tempfile, threading, re
from playwright.sync_api import sync_playwright, expect
from server import make_server
from unittest.mock import patch
with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, {'SARVAM_API_KEY':''}):
    server=make_server(0,directory); threading.Thread(target=server.serve_forever,daemon=True).start()
    base=f'http://127.0.0.1:{server.server_address[1]}'
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(headless=True,executable_path=os.getenv('KARYA_BROWSER_EXECUTABLE') or None)
            for width,height in [(390,844),(1366,900)]:
                page=browser.new_page(viewport={'width':width,'height':height});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
                page.goto(base)
                for lang,script,needle in [('te','native',re.compile('[\u0c00-\u0c7f]')),('hi','native',re.compile('[\u0900-\u097f]')),('te','roman',re.compile('^[^\u0c00-\u0c7f\u0900-\u097f]+$')),('hi','roman',re.compile('^[^\u0c00-\u0c7f\u0900-\u097f]+$'))]:
                    page.locator('#introLang').select_option(lang);page.locator('#introScript').select_option(script)
                    if not page.locator('#intent').is_visible():page.locator('.hero-cta').click()
                    expect(page.locator('#typeTask')).to_have_text(needle)
                    expect(page.locator('#typeTask')).not_to_have_text('Type your task')
                    page.locator('#goal').fill('I need a college project tomorrow')
                    expect(page.locator('#smartContext')).to_be_visible();expect(page.locator('#smartContextQuestions li')).to_have_count(2)
                    expect(page.locator('#smartContextQuestions li').first).to_have_text(needle)
                    expect(page.locator('#smartContextQuestions li').first).not_to_have_text('Which subject or project topic?')
                    expect(page.locator('#strategy')).to_be_hidden()
                    goal='Create a polite email to my teacher asking for an extension. No reason confirmed.'
                    page.locator('#goal').fill(goal)
                    expect(page.locator('#smartContext')).to_be_hidden()
                    page.locator('#plan').click()
                    expect(page.locator('#strategy')).to_be_visible();expect(page.locator('#strategy h2')).to_have_text(needle)
                    expect(page.locator('.route-label').first).not_to_contain_text('RECOMMENDED DRAFT')
                    page.locator('#cards .is-recommended').click()
                    expect(page.locator('#approval')).to_be_visible();expect(page.locator('#execute')).to_have_text(needle)
                    before=page.locator('#preview').inner_text()
                    page.locator('#introLang').select_option('en');expect(page.locator('#execute')).to_contain_text('Approve & save result')
                    expect(page.locator('#goal')).to_have_value(goal);assert page.locator('#preview').inner_text()==before
                    page.locator('#introLang').select_option(lang);page.locator('#introScript').select_option(script)
                    expect(page.locator('#execute')).to_have_text(needle);page.locator('#execute').click()
                    expect(page.locator('#outcome')).to_be_visible();expect(page.locator('#outcome h2')).to_have_text(needle)
                    expect(page.locator('#newTask')).not_to_have_text('Start another task')
                    page.locator('#newTask').click()
                    expect(page.locator('#typeTask')).to_have_text(needle)
                    page.locator('#introLang').select_option('en');expect(page.locator('#typeTask')).to_have_text('Type your task')
                    assert not errors,errors
                    print(f'PASS {width} {lang}/{script}: intro, task, choose, review, result and English restore; content preserved',flush=True)
                page.locator('#introLang').select_option('te');page.locator('#introScript').select_option('native');page.reload();expect(page.locator('#introLang')).to_have_value('te');expect(page.locator('#introScript')).to_have_value('native')
                page.close()
            browser.close()
    finally:server.shutdown(); server.server_close()
