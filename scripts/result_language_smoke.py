"""Actual result browser/exports with mocked translations, zero provider calls."""
import hashlib, os, tempfile, threading, json, base64, re
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from server import make_server
from unittest.mock import patch

GOAL='Create a 45-minute free workshop agenda for my college coding club on Saturday for 15 beginners. The venue is not confirmed.'
TE="# కోడింగ్ క్లబ్: బిగినర్ వర్క్‌షాప్ ఎజెండా\n\nశనివారం | 15 మంది బిగినర్స్ | ఉచితం\n\n- 5 నిమిషాలు: పరిచయాలు మరియు లక్ష్యాలు\n- 10 నిమిషాలు: చిన్న కోడ్ డెమోన్‌స్ట్రేషన్\n- 20 నిమిషాలు: జంటలుగా లేదా చిన్న గ్రూపులుగా ప్రాక్టీస్\n- 10 నిమిషాలు: ప్రశ్నలు మరియు తదుపరి దశలు\n\nమొత్తం: 45 నిమిషాలు.\nవేదిక: ఇంకా నిర్ధారించబడలేదు.\nతదుపరి దశ: వేదిక మరియు అందుబాటులో ఉన్న పరికరాలను నిర్ధారించడం." # exact normalized one-call fixture from run 52259743643
def digest(s):return hashlib.sha256(s.encode('utf-8')).hexdigest()

with tempfile.TemporaryDirectory() as root,patch.dict(os.environ,{'SARVAM_API_KEY':''}):
    server=make_server(0,root);threading.Thread(target=server.serve_forever,daemon=True).start()
    base=f'http://127.0.0.1:{server.server_address[1]}'
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(headless=True,executable_path=os.getenv('KARYA_BROWSER_EXECUTABLE') or None)
            for w,h in [(320,500),(390,844),(1366,900)]:
                page=browser.new_page(viewport={'width':w,'height':h},accept_downloads=True)
                errors=[];requests=[];plans=[];pending_translations=[];source={};page.on('pageerror',lambda e:errors.append(str(e)))
                page.route(base+'/api/status',lambda route:route.fulfill(json={'live_available':True,'voice_available':False,'transliteration_available':False,'translation_available':True,'public_demo':False,'limited_live':False,'max_options':4}))
                def plan_request(route):
                    plans.append(route.request.post_data_json);route.continue_()
                page.route(base+'/api/plan',plan_request)
                def translated(route):
                    req=route.request.post_data_json;requests.append(req)
                    assert req['run']==source['id'] and req['consent'] is True and set(req)=={'run','language','consent'}
                    if req['language']=='hi-IN' and sum(r['language']=='hi-IN' for r in requests)==1:
                        if w==1366:route.fulfill(status=502,json={'error':'Rate limit reached. No automatic retry.','diagnostics':{'category':'http_error','http_status':429}})
                        elif w==320:route.fulfill(status=502,json={'error':'Translation changed a number, link, currency or document structure; original unchanged.','diagnostics':{'category':'translation_validation'}})
                        else:route.fulfill(status=502,json={'error':'Translation did not preserve explicit uncertainty; original unchanged.','diagnostics':{'category':'translation_validation'}})
                    else:
                        content=TE if req['language']=='te-IN' else 'Unverified wrong-hash fixture'
                        payload={'content':content,'kind':'translation_preview','language':req['language'],'source_sha256':source['receipt']['sha256'],'sha256':digest(content) if req['language']=='te-IN' else '0'*64,'cached':False}
                        if req['language']=='te-IN' and w==1366:pending_translations.append((route,payload))
                        else:route.fulfill(json=payload)
                page.route(base+'/api/result/translate',translated)
                page.goto(base);page.locator('.hero-cta').click();page.locator('#goal').fill(GOAL)
                page.locator('#typedConfirmed').check();page.locator('#plan').click()
                page.locator('#cards .is-recommended').click()
                with page.expect_response(lambda r:r.url.endswith('/api/execute') and r.request.method=='POST') as executed:
                    page.locator('#execute').click()
                source=executed.value.json()
                expect(page.locator('#outcome')).to_be_visible()
                expect(page.locator('#outcome .section-head .kicker')).to_have_count(0)
                expect(page.locator('#resultHelp > summary')).to_have_text('Help')
                page.locator('#resultHelp > summary').click();expect(page.locator('#resultHelp p')).to_be_visible()
                page.locator('#resultHelp > summary').click();expect(page.locator('#resultHelp p')).to_be_hidden()
                article=page.locator('#receipt .final-document');original=article.inner_text()
                expect(page.locator('[data-result-language="auto"]')).to_be_checked()
                expect(page.locator('.result-language-inline input[type=radio]')).to_have_count(4)
                expect(page.locator('.result-language-note')).to_have_text('New language sends saved draft to Sarvam and may use live credits. Original stays unchanged.')
                expect(page.locator('.result-receipt-heading')).to_be_hidden()
                expect(page.locator('.result-language-guided-title')).to_be_visible();expect(page.locator('.result-language-guided-title')).to_have_text('Draft saved · Result language')
                expect(page.locator('.result-language-expert-title')).to_be_hidden()
                page.locator('.result-language-guided-title').scroll_into_view_if_needed()
                print(f'KARYA_COMPACT_RECEIPT_EN_{w}_JPEG='+base64.b64encode(page.screenshot(type='jpeg',quality=60,animations='disabled')).decode(),flush=True)
                expect(page.locator('#receipt .success button')).to_have_count(4)
                expect(page.locator('#receipt .technical-receipt')).to_be_attached()
                # Download the canonical PDF before translation; a derivative must
                # be generated from the visible translated document, not a stale copy.
                with page.expect_download() as original_pdf:
                    page.get_by_role('button',name='Save as PDF',exact=True).click()
                original_pdf_bytes=Path(original_pdf.value.path()).read_bytes()
                if w==1366:
                    with page.expect_request(lambda r:r.url.endswith('/api/result/translate')):
                        page.locator('[data-result-language="te-IN"]').click()
                    expect(page.locator('.result-language-status')).to_contain_text('Preparing a separate translated draft')
                    page.locator('#expertView').evaluate("el=>{el.checked=true;el.dispatchEvent(new Event('change'))}")
                    page.locator('#plan').click();page.wait_for_timeout(100)
                    assert len(plans)==1 and len(pending_translations)==1,'Overlapping planning or missing translation'
                    page.locator('#expertView').evaluate("el=>{el.checked=false;el.dispatchEvent(new Event('change'))}")
                    route,payload=pending_translations.pop();route.fulfill(json=payload)
                else:page.locator('[data-result-language="te-IN"]').click()
                expect(article).to_contain_text('బిగినర్ వర్క్‌షాప్ ఎజెండా')
                expect(article).to_have_attribute('data-translation-language','te-IN')
                for part in ['శనివారం','15 మంది','5 నిమిషాలు','10 నిమిషాలు','20 నిమిషాలు','45 నిమిషాలు','వేదిక: ఇంకా నిర్ధారించబడలేదు.','తదుపరి దశ:']:
                    expect(article).to_contain_text(part)
                expect(article).not_to_contain_text('Venue: not confirmed.')
                expect(page.locator('[data-result-language="te-IN"]')).to_be_checked()
                assert len(requests)==1
                expect(page.get_by_role('button',name='Download formatted document',exact=True)).to_be_disabled()
                expect(page.get_by_role('button',name='Save as PDF',exact=True)).to_be_disabled()
                page.locator('.original-translation-compare summary').click()
                expect(page.locator('.original-translation-reference')).to_be_visible()
                assert page.locator('.original-translation-reference').inner_text()==original
                expect(page.locator('.original-translation-reference')).to_contain_text('not confirmed')
                page.locator('.original-translation-compare summary').click()
                page.locator('.result-language-review input').check()
                with page.expect_download() as html:
                    page.get_by_role('button',name='Download formatted document',exact=True).click()
                html_body=Path(html.value.path()).read_text('utf-8')
                assert html.value.suggested_filename=='karya-translated-te-IN.html' and 'KARYA' in html_body and 'బిగినర్ వర్క్‌షాప్ ఎజెండా' in html_body and source['receipt']['sha256'] in html_body and digest(TE) in html_body
                with page.expect_download() as pdf:
                    page.get_by_role('button',name='Save as PDF',exact=True).click()
                translated_pdf_bytes=Path(pdf.value.path()).read_bytes()
                assert pdf.value.suggested_filename=='karya-translated-te-IN.pdf' and translated_pdf_bytes.startswith(b'%PDF-1.4') and translated_pdf_bytes!=original_pdf_bytes
                before=article.inner_text()
                page.locator('#backToWelcome').click();expect(page.locator('#approval')).to_be_visible()
                page.locator('#execute').click();expect(page.locator('#outcome')).to_be_visible()
                assert article.inner_text()==before and len(requests)==1
                page.locator('[data-result-language="hi-IN"]').click()
                message='Live translation quota reached.' if w==1366 else 'Translation unavailable or unverified: '+('a number, link, currency or document layout changed' if w==320 else 'an unconfirmed detail was not preserved')+'.'
                message+=' Your previous draft remains unchanged.'
                expect(page.locator('.result-language-status')).to_have_text(message)
                expect(page.locator('.result-language-status')).to_have_attribute('data-error','true')
                for lang,script,chars in [('te','native',r'[\u0c00-\u0c7f]'),('hi','native',r'[\u0900-\u097f]'),('te','roman',None),('hi','roman',None)]:
                    page.locator('#introLang').select_option(lang);page.locator('[data-intro-script='+script+']').click()
                    localized=page.evaluate('KaryaLocale.translated('+json.dumps(message)+')')
                    assert localized!=message
                    expect(page.locator('.result-language-status')).to_have_text(localized)
                    if chars:assert re.search(chars,localized)
                    else:assert not re.search(r'[\u0900-\u097f\u0c00-\u0c7f]',localized)
                    expect(page.locator('.result-language-guided-title')).to_have_text(page.evaluate("KaryaLocale.translated('Draft saved · Result language')"))
                    expect(page.locator('.result-receipt-heading')).to_be_hidden()
                    expect(page.locator('.result-language-note')).to_have_text(page.evaluate("KaryaLocale.translated('New language sends saved draft to Sarvam and may use live credits. Original stays unchanged.')"))
                    assert article.inner_text()==before
                    expect(page.locator('[data-result-language="te-IN"]')).to_be_checked()
                    expect(page.locator('#receipt .success button')).to_have_count(4)
                    if lang=='te' and script=='native':
                        page.locator('.result-language-guided-title').scroll_into_view_if_needed();print(f'KARYA_COMPACT_RECEIPT_TE_{w}_JPEG='+base64.b64encode(page.screenshot(type='jpeg',quality=60,animations='disabled')).decode(),flush=True)
                page.locator('#introLang').select_option('en');expect(page.locator('.result-language-status')).to_have_text(message)
                expect(page.locator('[data-result-language="te-IN"]')).to_be_checked()
                assert article.inner_text()==before
                expect(page.locator('.result-language-review input')).to_be_checked()
                page.locator('[data-result-language="hi-IN"]').click()
                expect(page.locator('.result-language-status')).to_contain_text('Translation unavailable or unverified')
                expect(page.locator('[data-result-language="te-IN"]')).to_be_checked()
                assert article.inner_text()==before
                page.locator('#introLang').select_option('hi');page.locator('#introLang').select_option('en')
                assert article.inner_text()==before
                page.locator('[data-result-language="en-IN"]').click()
                assert article.inner_text()==original and len(requests)==3
                expect(page.locator('[data-result-language="en-IN"]')).to_be_checked()
                page.locator('[data-result-language="auto"]').click()
                assert article.inner_text()==original
                expect(page.locator('.result-language-review')).to_be_hidden()
                expect(page.get_by_role('button',name='Download formatted document',exact=True)).to_be_enabled()
                page.locator('[data-result-language="te-IN"]').click()
                expect(article).to_contain_text('బిగినర్ వర్క్‌షాప్ ఎజెండా');assert len(requests)==3
                expect(page.locator('.result-language-review input')).not_to_be_checked()
                # The actual canonical artifact is unchanged despite translated view.
                real=page.request.get(base+source['receipt']['download']).body()
                assert hashlib.sha256(real).hexdigest()==source['receipt']['sha256']
                # Compact next-step coach stays grounded in the exact approved route.
                expect(page.locator('#actionCoach')).to_be_visible()
                expect(page.locator('#actionCoach h3')).to_have_text('Next step')
                expect(page.locator('#actionCoach .kicker')).to_have_count(0)
                expect(page.locator('#coachStep')).to_contain_text('two minutes')
                first_action=page.evaluate("KaryaAction.firstItem(run.options.find(o=>o.id===run.events.find(e=>e.kind==='verified').meta.action))")
                assert first_action
                expect(page.locator('#coachExcerpt')).to_contain_text(first_action)
                expect(page.locator('#coachStart')).to_have_text('Mark when you start')
                expect(page.locator('#coachStatus')).to_be_hidden()
                expect(page.locator('#coachBlocker')).to_have_value('')
                expect(page.locator('#coachBlocker option').first).to_have_text('Select if blocked')
                expect(page.locator('#actionCoach > details > summary')).to_have_text('Progress (optional)')
                assert page.evaluate("sessionStorage.getItem('karya-action-v1')") is None
                for lang in ('te','hi','en'):
                    page.locator('#introLang').select_option(lang)
                    if lang!='en':page.locator('[data-intro-script=native]').click()
                    for selector,copy in [('#actionCoach h3','Next step'),('#coachStart','Mark when you start'),('#coachBlocker option:first-child','Select if blocked'),('#actionCoach > details > summary','Progress (optional)')]:
                        expect(page.locator(selector)).to_have_text(page.evaluate('KaryaLocale.translated('+json.dumps(copy)+')'))
                    expect(page.locator('#coachExcerpt')).to_contain_text(first_action)
                    if lang=='te':
                        page.locator('#actionCoach h3').scroll_into_view_if_needed()
                        print(f'KARYA_COMPACT_COACH_TE_{w}_JPEG='+base64.b64encode(page.screenshot(type='jpeg',quality=60,animations='disabled')).decode(),flush=True)
                page.locator('#coachBlocker').select_option('information')
                expect(page.locator('#coachRecovery')).to_contain_text('Leave it marked unknown')
                assert page.evaluate("sessionStorage.getItem('karya-action-v1')") is None
                page.locator('#actionCoach > details > summary').click()
                page.locator('#coachEnable').click()
                expect(page.locator('#coachMetrics')).to_be_visible()
                expect(page.locator('#coachElapsed')).to_have_text('Not started')
                expect(page.locator('#coachOutcome option[value=complete]')).to_be_disabled()
                page.locator('#coachStart').click()
                expect(page.locator('#coachStart')).to_be_disabled()
                expect(page.locator('#coachStatus')).to_have_text('You reported starting; not proof of completion.')
                page.locator('#coachOutcome').select_option('partial')
                expect(page.locator('#coachProgress')).to_have_text('Partly complete')
                page.locator('#coachClear').click()
                assert page.evaluate("sessionStorage.getItem('karya-action-v1')") is None
                expect(page.locator('#coachBlocker')).to_have_value('')
                expect(page.locator('#coachStart')).to_be_disabled()
                page.locator('#newTask').click();expect(page.locator('#intent')).to_be_visible()
                assert page.evaluate('run') is None
                assert len(requests)==3 and len(plans)==1
                assert not errors,errors
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
                print(f'PASS {w}: result-language preview cached, bad hash and 429 retain prior view, review gates translated HTML/PDF, original receipt bytes intact',flush=True)
                page.close()
            # With no provider configured, original sample remains genuinely usable.
            page=browser.new_page(viewport={'width':390,'height':844})
            page.goto(base);page.locator('.hero-cta').click();page.locator('#goal').fill(GOAL);page.locator('#typedConfirmed').check();page.locator('#plan').click()
            page.locator('#cards .is-recommended').click();page.locator('#execute').click();expect(page.locator('#outcome')).to_be_visible()
            expect(page.locator('[data-result-language="auto"]')).to_be_checked()
            expect(page.locator('[data-result-language="te-IN"]')).to_be_disabled()
            expect(page.locator('.result-language-status')).to_contain_text('Original saved draft remains available',ignore_case=True)
            expect(page.get_by_role('button',name='Download formatted document',exact=True)).to_be_enabled()
            page.close()
            # The browser respects the advertised one-call source limit before
            # any request. A 331-character fixed sample exceeds this synthetic
            # 100-character status limit; original exports remain available.
            page=browser.new_page(viewport={'width':390,'height':844})
            requests=[]
            page.route(base+'/api/status',lambda route:route.fulfill(json={'live_available':True,'voice_available':False,'transliteration_available':False,'translation_available':True,'translation_max_source_chars':100,'public_demo':False,'limited_live':False,'max_options':4}))
            page.route(base+'/api/result/translate',lambda route:(requests.append(route.request),route.abort()))
            page.goto(base);page.locator('.hero-cta').click();page.locator('#goal').fill(GOAL);page.locator('#typedConfirmed').check();page.locator('#plan').click()
            page.locator('#cards .is-recommended').click();page.locator('#execute').click();expect(page.locator('#outcome')).to_be_visible()
            expect(page.locator('.result-language-status')).to_contain_text('100-character live translation limit')
            expect(page.locator('[data-result-language="te-IN"]')).to_be_disabled()
            expect(page.locator('[data-result-language="hi-IN"]')).to_be_disabled()
            expect(page.locator('[data-result-language="auto"]')).to_be_checked()
            expect(page.get_by_role('button',name='Download formatted document',exact=True)).to_be_enabled()
            assert not requests
            page.close()
            # A requested Telugu locale is not proof that the mixed document
            # is Telugu. Explicit same-target selection must request its own
            # verified derivative (mocked provider; actual PDF/HTML export).
            from engine import Action
            mixed="# College presentation\n**సందర్భం:** 3 మంది విద్యార్థులు, 5 స్లైడ్స్, ₹600.\n- Review slides; unknown venue."
            native="# కాలేజీ ప్రెజెంటేషన్\n**సందర్భం:** 3 మంది విద్యార్థులు, 5 స్లైడ్స్, ₹600.\n- స్లైడ్స్ సమీక్షించండి; వేదిక తెలియదు."
            options=[Action("0","Plan","markdown",mixed,.9,.9,2,.1,"Review"),
                     Action("1","Alternative","markdown",mixed.replace("College","Alternate"),.8,.8,3,.1,"Review")]
            run=server.store.create("Fictional presentation","prism",options,output_language="te-IN")
            saved=server.store.execute(run["id"],"0",True);assert saved["source_language"] is None
            page=browser.new_page(viewport={'width':390,'height':844},accept_downloads=True)
            requests=[]
            page.add_init_script("localStorage.setItem('karya-last-run','"+saved["id"]+"')")
            page.route(base+'/api/status',lambda route:route.fulfill(json={'live_available':True,'translation_available':True,'limited_live':False,'voice_available':False,'transliteration_available':False,'max_options':4}))
            def same_target(route):
                req=route.request.post_data_json;requests.append(req)
                assert req=={'run':saved['id'],'language':'te-IN','consent':True}
                route.fulfill(json={'kind':'translation_preview','language':'te-IN','content':native,'source_sha256':saved['receipt']['sha256'],'sha256':digest(native),'cached':False})
            page.route(base+'/api/result/translate',same_target)
            page.goto(base);expect(page.locator('#outcome')).to_be_visible()
            article=page.locator('#receipt .final-document')
            expect(article).to_contain_text('College presentation')
            page.locator('#introLang').select_option('te');page.locator('#introLang').select_option('en')
            assert not requests
            with page.expect_download() as original_pdf:
                page.get_by_role('button',name='Save as PDF',exact=True).click()
            original_bytes=Path(original_pdf.value.path()).read_bytes()
            page.locator('[data-result-language="te-IN"]').click()
            expect(article).to_have_attribute('data-translation-language','te-IN')
            expect(article).to_contain_text('కాలేజీ ప్రెజెంటేషన్')
            expect(article).not_to_contain_text('College presentation')
            assert len(requests)==1
            page.locator('.result-language-review input').check()
            with page.expect_download() as html:
                page.get_by_role('button',name='Download formatted document',exact=True).click()
            assert 'కాలేజీ ప్రెజెంటేషన్' in Path(html.value.path()).read_text('utf-8')
            with page.expect_download() as pdf:
                page.get_by_role('button',name='Save as PDF',exact=True).click()
            assert Path(pdf.value.path()).read_bytes()!=original_bytes
            page.locator('[data-result-language="auto"]').click()
            expect(article).to_contain_text('College presentation')
            page.locator('[data-result-language="te-IN"]').click()
            expect(article).to_contain_text('కాలేజీ ప్రెజెంటేషన్');assert len(requests)==1
            assert page.request.get(base+saved['receipt']['download']).body()==mixed.encode()
            print('PASS: mixed requested locale requires explicit same-target derivative; cached PDF/HTML and source SHA intact',flush=True)
            page.close()
            browser.close()
    finally:
        server.shutdown();server.server_close()
