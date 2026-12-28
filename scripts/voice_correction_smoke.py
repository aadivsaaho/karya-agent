"""Synthetic microphone, blocked script conversion, and actual outgoing planner payload; zero provider calls."""
import os, tempfile, threading
from playwright.sync_api import sync_playwright, expect
from server import make_server
from unittest.mock import patch

cases=[('te-IN','రేపు 15 మంది కోసం ప్రణాళిక తయారు చేయండి','te-IN'),
       ('hi-IN','कल 15 लोगों के लिए योजना बनाएं','hi-IN')]
with tempfile.TemporaryDirectory() as root, patch.dict(os.environ,{'SARVAM_API_KEY':'synthetic-test-key'}):
    server=make_server(0,root);threading.Thread(target=server.serve_forever,daemon=True).start()
    base=f'http://127.0.0.1:{server.server_address[1]}'
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(headless=True,executable_path=os.getenv('KARYA_BROWSER_EXECUTABLE') or None,
                args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
            for (language,native,output),(w,h) in zip(cases,[(390,844),(1366,900)]):
                page=browser.new_page(viewport={'width':w,'height':h});errors=[];plans=[];conversions=[]
                page.on('pageerror',lambda e:errors.append(str(e)))
                def convert(route):
                    conversions.append(route.request.post_data_json)
                    route.fulfill(status=429,json={'error':'Synthetic script quota exhausted'})
                def plan(route):
                    plans.append(route.request.post_data_json)
                    route.fulfill(status=400,json={'error':'Synthetic payload capture; no plan generated'})
                page.route(base+'/api/voice/transliterate',convert)
                page.route(base+'/api/plan',plan)
                with patch('server.voice.transcribe',return_value={'transcript':native,'language':language,'reply_language':language,'words':[]}):
                    page.goto(base);page.locator('.hero-cta').click()
                    expect(page.locator('#voiceTask')).to_be_enabled();page.locator('#voiceTask').click()
                    expect(page.locator('#recordIndicator')).to_be_visible();page.wait_for_timeout(850);page.locator('#recordVoice').click()
                    expect(page.locator('#goal')).to_have_value(native)
                    page.locator('#quickReview').click();expect(page.locator('#voiceConfirmed')).to_be_checked()
                    page.locator('#scriptSwitch').click();expect(page.locator('#romanGoal')).to_be_visible()
                    roman=page.locator('#romanGoal').input_value();assert '15' in roman
                    corrected=roman.replace('15','12');page.locator('#romanGoal').fill(corrected)
                    page.locator('#scriptSwitch').click()
                    expect(page.locator('#syncNote')).to_contain_text('Synthetic script quota exhausted')
                    expect(page.locator('#romanGoal')).to_have_value(corrected)
                    assert len(conversions)==1 and conversions[0]['text']==corrected
                    page.locator('#quickReview').click();expect(page.locator('#voiceConfirmed')).not_to_be_checked()
                    page.locator('#plan').click();assert not plans
                    expect(page.locator('#useEditedRoman')).to_be_visible(timeout=3000)
                    page.locator('#useEditedRoman').click()
                    expect(page.locator('#goal')).to_have_value(corrected)
                    expect(page.locator('#romanGoal')).to_have_value(corrected)
                    expect(page.locator('#voiceNumbers')).to_contain_text('12')
                    expect(page.locator('#voiceConfirmed')).not_to_be_checked()
                    assert all(el.input_value()=='' for el in page.locator('[data-review]').all())
                    page.locator('#plan').click();assert not plans
                    page.locator('#mode').evaluate("(el)=>{el.value='live';el.dispatchEvent(new Event('change'))}")
                    expect(page.locator('#intent .expert-output')).to_be_hidden()
                    # The guided journey now selects result language after generation. Exercise the retained expert canonical selector independently of the corrected Roman input.
                    page.locator('#expertView').evaluate("(el)=>{el.checked=true;el.dispatchEvent(new Event('change'))}")
                    expect(page.locator('#intent .expert-output')).to_be_visible()
                    page.locator(f'[data-output-lang="{output}"]').click()
                    page.locator('#quickReview').click();expect(page.locator('#voiceConfirmed')).to_be_checked()
                    page.locator('#plan').click()
                    expect(page.locator('#error')).to_contain_text('Synthetic payload capture')
                    assert len(plans)==1 and plans[0]['goal']==corrected and '15' not in plans[0]['goal'],plans
                    assert plans[0]['output_language']==output and plans[0]['intent_source']=='voice' and plans[0]['transcript_reviewed'] is True,plans
                    assert len(plans[0]['critical_review'])==5 and all(v=='verified' for v in plans[0]['critical_review'].values())
                    assert len(conversions)==1 and not errors,errors
                page.close(); print(f'PASS {language} {w} corrected Roman critical quantity, quota failure, explicit review, independent output language and exact planner payload',flush=True)
            # Fictional mixed-script regression. This is not a human recording
            # or the founder's actual transcript; critical values are synthetic.
            raw="మా college-లో December 18వ తేదీ ఉదయం 09:30 AM-కు presentation ఉంది. 3 students, 5 slides, budget ₹800. ఒక slide online team role, final checklist తయారు చేయి. HTML CSS ProjectX https://example.org/budget"
            native="మా కాలేజీ-లో డిసెంబర్ 18వ తేదీ ఉదయం 09:30 AM-కు ప్రెజెంటేషన్ ఉంది. 3 స్టూడెంట్స్, 5 స్లైడ్స్, బడ్జెట్ ₹800. ఒక స్లైడ్ ఆన్‌లైన్ టీమ్ రోల్, ఫైనల్ చెక్‌లిస్ట్ తయారు చేయి. HTML CSS ProjectX https://example.org/budget"
            page=browser.new_page(viewport={'width':390,'height':844});errors=[];plans=[];conversions=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.route(base+'/api/voice/transliterate',convert);page.route(base+'/api/plan',plan)
            with patch('server.voice.transcribe',return_value={'transcript':raw,'language':'te-IN','reply_language':'te-IN','words':[]}):
                page.goto(base);page.locator('.hero-cta').click()
                expect(page.locator('#introLang')).to_have_value('en')
                page.locator('#voiceTask').click();expect(page.locator('#recordIndicator')).to_be_visible()
                page.wait_for_timeout(850);page.locator('#recordVoice').click()
                expect(page.locator('#goal')).to_have_value(native)
                expect(page.locator('#scriptSwitch')).to_be_enabled()
                expect(page.locator('#originalHeardTranscript')).to_be_hidden()
                page.locator('#reviewDetails > summary').click()
                expect(page.locator('#originalHeardTranscript summary')).to_be_visible()
                page.locator('#originalHeardTranscript summary').click()
                expect(page.locator('[data-original-speech]')).to_have_text(raw)
                assert page.locator('[data-original-speech]').text_content()==raw
                # Raw speech is user content, never part of interface localization.
                for ui_lang in ['te','hi','en']:
                    page.locator('#introLang').select_option(ui_lang)
                    assert page.locator('[data-original-speech]').text_content()==raw
                assert page.evaluate("teluguNativeLoanwords('మా HTML CSS AI AM PM ProjectX college.html https://example.org/budget budget@example.com `team roles` December budget. code_team final-checklist')")=="మా HTML CSS AI AM PM ProjectX college.html https://example.org/budget budget@example.com `team roles` డిసెంబర్ బడ్జెట్. code_team final-checklist"
                assert page.evaluate("teluguNativeLoanwords('college presentation budget')")=="college presentation budget"
                page.locator('#scriptSwitch').click();expect(page.locator('#romanGoal')).to_be_visible()
                roman=page.locator('#romanGoal').input_value()
                assert all(word in roman for word in ['college','December','09:30 AM','3 students','5 slides','budget ₹800','online','team role','final checklist'])
                assert 'outline' not in roman and not conversions
                page.locator('#scriptSwitch').click();expect(page.locator('#goal')).to_have_value(native)
                corrected=native.replace('ఆన్‌లైన్','అవుట్‌లైన్')
                page.locator('#goal').fill(corrected)
                expect(page.locator('#voiceConfirmed')).not_to_be_checked()
                assert page.locator('[data-original-speech]').text_content()==raw
                page.locator('#scriptSwitch').click();expect(page.locator('#romanGoal')).to_be_visible()
                page.locator('#scriptSwitch').click();expect(page.locator('#goal')).to_have_value(corrected)
                page.locator('#quickReview').click();expect(page.locator('#voiceConfirmed')).to_be_checked()
                page.locator('#plan').click();expect(page.locator('#error')).to_contain_text('Synthetic payload capture')
                assert len(plans)==1 and plans[0]['goal']==corrected and plans[0]['transcript_reviewed'] is True
                assert raw not in str(plans[0]) and not conversions and not errors,errors
            page.close()
            print('PASS Telugu native loanwords, unchanged original in collapsed review, explicit manual online correction, protected names/code/amounts, zero script requests',flush=True)
            browser.close()
    finally:
        server.shutdown();server.server_close()
