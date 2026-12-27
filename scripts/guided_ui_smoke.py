"""First-visit usability regression: real browser, no Sarvam calls."""
import os, tempfile, threading, base64
from playwright.sync_api import sync_playwright, expect
from server import make_server
from unittest.mock import patch
from pathlib import Path

def capture(page,label):
    shot=page.screenshot(type="jpeg",quality=62,animations="disabled")
    print("KARYA_GUIDED_"+label+"_JPEG="+base64.b64encode(shot).decode(),flush=True)
with tempfile.TemporaryDirectory() as root:
    server=make_server(0,root);t=threading.Thread(target=server.serve_forever,daemon=True);t.start()
    base=f'http://127.0.0.1:{server.server_address[1]}'
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(headless=True,executable_path=os.getenv('KARYA_BROWSER_EXECUTABLE') or None,args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
            for size in [(390,844),(1366,900)]:
                page=browser.new_page(viewport={'width':size[0],'height':size[1]},accept_downloads=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(base)
                expect(page.locator('.example')).to_have_count(3);expect(page.locator('.hero-cta')).to_be_visible();expect(page.locator('#intent')).to_be_hidden();expect(page.locator('#aboutKaryaIntro')).to_be_hidden();page.locator('#aboutKaryaTitle').click();expect(page.locator('#aboutKaryaExamples li')).to_have_count(5);expect(page.locator('#aboutKaryaIntro')).to_be_visible();page.locator('#introLang').select_option('te');expect(page.locator('#aboutKaryaTitle')).to_contain_text('inka telusukondi');expect(page.locator('#introCopy')).to_contain_text('Digital pani');page.locator('#introScript').select_option('native');expect(page.locator('#introCopy')).to_contain_text('డిజిటల్');expect(page.locator('#aboutKaryaTitle')).to_contain_text('కార్య');page.locator('#introLang').select_option('hi');expect(page.locator('#aboutKaryaTitle')).to_contain_text('कार्य');page.locator('#introLang').select_option('en');page.locator('#aboutKaryaTitle').click();expect(page.locator('#aboutKaryaIntro')).to_be_hidden()
                if size[0]==390:
                    shot=page.screenshot(type='jpeg',quality=62,animations='disabled');print('KARYA_GUIDED_OPENING_JPEG='+base64.b64encode(shot).decode(),flush=True)
                page.locator('.example[data-example=email]').click();expect(page.locator('#goal')).to_have_value('I have kept delaying a polite email to my teacher asking for an extension on my college assignment. Draft it without inventing a reason.')
                assert page.locator('#goalCount').inner_text()==f"{len(page.locator('#goal').input_value())} / 2000";expect(page.locator('#strategy')).to_be_hidden();expect(page.locator('#mode')).to_be_hidden();expect(page.locator('#scopeNote')).to_be_hidden();page.locator('#taskHelp summary').click();expect(page.locator('#scopeNote')).to_be_visible();page.locator('#taskHelp summary').click();expect(page.locator('#scopeNote')).to_be_hidden();expect(page.locator('.expert-toggle')).to_be_hidden();expect(page.locator('.advancedSettings')).to_be_hidden();expect(page.locator('#plan')).to_be_visible()
                if size[0]==390:capture(page,'INPUT')
                page.locator('#plan').click();expect(page.locator('#strategy')).to_be_visible();expect(page.locator('#intent')).to_be_hidden();expect(page.locator('#cards .option .score').first).to_be_hidden();expect(page.locator('#chooseHelp p')).to_be_hidden();expect(page.locator('#cards .is-recommended .route-label')).to_contain_text('RECOMMENDED DRAFT')
                if size[0]==390:capture(page,'OPTIONS')
                page.locator('#backToTask').click();assert 'teacher' in page.locator('#goal').input_value()
                page.locator('#goal').fill('Prepare a polite extension email to my teacher. The reason is not confirmed.');page.locator('#plan').click();expect(page.locator('#strategy')).to_be_visible()
                page.locator('#cards .is-recommended').click();expect(page.locator('#approval')).to_be_visible();expect(page.locator('#strategy')).to_be_hidden();expect(page.locator('#preview')).to_be_visible();expect(page.locator('#reviewHelp p')).to_be_hidden()
                if size[0]==390:capture(page,'PREVIEW')
                page.locator('#execute').click();expect(page.locator('#outcome')).to_be_visible();expect(page.locator('#receipt')).to_contain_text('Your draft is saved')
                expect(page.locator('#receipt .final-document')).to_be_visible();expect(page.get_by_role('button',name='Save as PDF',exact=True)).to_be_visible();expect(page.locator('#approval')).to_be_hidden();expect(page.locator('#resultHelp p')).to_be_hidden();expect(page.locator('#integrityDetails')).to_be_hidden()
                if size[0]==390:
                    shot=page.screenshot(type='jpeg',quality=62,animations='disabled');print('KARYA_GUIDED_RESULT_JPEG='+base64.b64encode(shot).decode(),flush=True)
                with page.expect_download() as dl: page.get_by_text('Download text').click()
                assert dl.value.path().stat().st_size>0
                with page.expect_download() as formatted: page.get_by_text('Download formatted document').click()
                assert formatted.value.suggested_filename=='karya-draft.html';assert 'KARYA' in Path(formatted.value.path()).read_text(encoding='utf-8')
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1');assert not errors,errors
                page.locator('#newTask').click();expect(page.locator('#goal')).to_have_value('');page.close()
                print('PASS: guided first visit, examples, edit/back, output preview, verified download, no horizontal overflow',size,flush=True)
            # Actual recording state + dual script journey using a synthetic microphone and mock providers.
            with patch.dict(os.environ,{'SARVAM_API_KEY':'synthetic-test-key'}), patch('server.voice.transcribe',return_value={'transcript':'రేపటి ప్రాజెక్టు కోసం ఒక ప్రణాళిక తయారు చేయండి','language':'te-IN','reply_language':'te-IN','words':[]}) as stt, patch('server.voice.transliterate',return_value={'text':'Repati project kosam oka pranalika tayaru cheyandi'}) as translit:
                page=browser.new_page(viewport={'width':390,'height':844});page.goto(base);page.locator('.hero-cta').click();expect(page.locator('#voiceTask')).to_be_enabled();page.locator('#voiceTask').click();expect(page.locator('#recordHelpLimit')).to_be_hidden();page.locator('#recordHelp summary').click();expect(page.locator('#recordHelpLimit')).to_be_visible();page.locator('#recordHelp summary').click();expect(page.locator('#recordHelpLimit')).to_be_hidden()
                expect(page.locator('#voiceLang')).to_be_hidden();expect(page.locator('#voiceLang')).to_have_value('unknown');expect(page.locator('#voiceMax')).to_have_text('Max 20 sec');expect(page.locator('#recordIndicator')).to_be_visible();expect(page.locator('#recordVoice')).to_have_text('Stop');expect(page.locator('#voiceTask')).to_have_attribute('aria-pressed','true');expect(page.locator('#typeTask')).to_have_attribute('aria-pressed','false');assert page.locator('#voiceTask').evaluate('(el) => getComputedStyle(el).backgroundColor')=='rgb(219, 189, 114)';assert translit.call_count==0;capture(page,'RECORDING');page.wait_for_timeout(850);page.locator('#recordVoice').click()
                expect(page.locator('#goal')).to_have_value('రేపటి ప్రాజెక్టు కోసం ఒక ప్రణాళిక తయారు చేయండి');expect(page.locator('#scriptSwitch')).to_be_enabled();expect(page.locator('#voiceTask')).to_have_attribute('aria-pressed','true');expect(page.locator('#typeTask')).to_have_attribute('aria-pressed','false');capture(page,'TRANSCRIPT');assert stt.call_count==1 and translit.call_count==0;expect(page.locator('#goal')).to_be_visible();expect(page.locator('#romanGoal')).to_be_hidden();page.locator('#scriptSwitch').click();expect(page.locator('#goal')).to_be_hidden();expect(page.locator('#romanGoal')).to_be_visible();expect(page.locator('#romanGoal')).to_have_value('Repati project kosam oka pranalika tayaru cheyandi');expect(page.locator('#romanCount')).to_have_text(f"{len(page.locator('#romanGoal').input_value())} / 1000");capture(page,'ROMAN');page.locator('#scriptSwitch').click();expect(page.locator('#goal')).to_be_visible();expect(page.locator('#romanGoal')).to_be_hidden();assert translit.call_count==1
                page.locator('#quickReview').click();expect(page.locator('#voiceConfirmed')).to_be_checked();page.close()
                stt.return_value={'transcript':'कल के प्रोजेक्ट के लिए एक योजना बनाएं','language':'hi-IN','reply_language':'hi-IN','words':[]};translit.return_value={'text':'Kal ke project ke liye ek yojana banayein'}
                page=browser.new_page(viewport={'width':390,'height':844});page.goto(base);page.locator('.hero-cta').click();expect(page.locator('#voiceTask')).to_be_enabled();page.locator('#voiceTask').click();expect(page.locator('#recordIndicator')).to_be_visible();page.wait_for_timeout(850);page.locator('#recordVoice').click();expect(page.locator('#goal')).to_have_value('कल के प्रोजेक्ट के लिए एक योजना बनाएं');expect(page.locator('#scriptSwitch')).to_be_enabled();assert translit.call_count==1;expect(page.locator('#romanGoal')).to_be_hidden();page.locator('#scriptSwitch').click();expect(page.locator('#romanGoal')).to_be_visible();expect(page.locator('#romanGoal')).to_have_value('Kal ke project ke liye ek yojana banayein');expect(page.locator('#scriptSwitch')).to_contain_text('Hindi script');page.locator('#scriptSwitch').click();expect(page.locator('#goal')).to_have_value('कल के प्रोजेक्ट के लिए एक योजना बनाएं');expect(page.locator('#romanGoal')).to_be_hidden();assert stt.call_count==2 and translit.call_count==2;page.close()
                stt.return_value={'transcript':'Prepare a study plan for tomorrow','language':'en-IN','reply_language':'en-IN','words':[]}
                page=browser.new_page(viewport={'width':390,'height':844});page.goto(base);page.locator('.hero-cta').click();expect(page.locator('#voiceTask')).to_be_enabled();page.locator('#voiceTask').click();expect(page.locator('#recordIndicator')).to_be_visible();page.wait_for_timeout(850);page.locator('#recordVoice').click();expect(page.locator('#goal')).to_have_value('Prepare a study plan for tomorrow');expect(page.locator('#scriptControl')).to_be_hidden();assert stt.call_count==3 and translit.call_count==2;page.close()
            browser.close()
    finally:server.shutdown();server.server_close();t.join()
