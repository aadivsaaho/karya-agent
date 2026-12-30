"""First-visit usability regression: real browser, no Sarvam calls."""
import os, tempfile, threading, base64
from playwright.sync_api import sync_playwright, expect
from server import make_server
from unittest.mock import patch
from pathlib import Path

def legacy_companion_page(browser, **options):
    """Mount retired controls only in historical companion tests. Use real app.js."""
    page = browser.new_page(**options)
    old_controls = "<div id=\"voiceCompact\" class=\"voice-compact\" hidden><p id=\"voiceCompactStatus\" role=\"status\"></p><p id=\"voiceCompactWords\" data-guide-model-answer hidden></p><p id=\"voiceCompactPrompt\" hidden></p><p id=\"voiceCompactAnswer\" data-guide-model-answer hidden></p></div><button id=\"aiVoiceToggle\" type=\"button\" aria-pressed=\"false\" aria-label=\"Start KARYA Assistant\" class=\"ai-voice-toggle\"><svg viewBox=\"0 0 24 24\" width=\"20\" height=\"20\" aria-hidden=\"true\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\"><path d=\"M12 3a3 3 0 0 0-3 3v6a3 3 0 0 0 6 0V6a3 3 0 0 0-3-3z\"/><path d=\"M5 11v1a7 7 0 0 0 14 0v-1M12 19v3M9 22h6\"/></svg><span id=\"aiVoiceLabel\">KARYA Assistant</span><span class=\"ai-voice-dot\" aria-hidden=\"true\"></span></button>"
    def mount(route):
        response = route.fetch()
        original = response.text()
        start = original.index('<div id="voiceCompact"')
        end = original.index('<button id="backToWelcome"', start)
        route.fulfill(response=response, body=original[:start] + old_controls + original[end:])
    page.route(hf_base + '/', mount)
    return page

def reveal_legacy_guide_for_regression(page):
    # Legacy guide controls are now advanced-only. Reveal their DOM solely
    # for the preexisting state-machine regression cases in guided layout;
    # The page guide has its own smoke test against unmodified markup.
    page.locator('#guideShell').evaluate("el=>el.style.setProperty('display','block','important')")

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
                expect(page.locator('.example')).to_have_count(1);expect(page.locator('.hero-cta')).to_be_visible();expect(page.locator('#intent')).to_be_hidden();expect(page.locator('#aboutKaryaIntro')).to_be_hidden();page.locator('#aboutKaryaTitle').click();expect(page.locator('#aboutKaryaExamples li')).to_have_count(5);expect(page.locator('#aboutKaryaIntro')).to_be_visible();page.locator('#introLang').select_option('te');expect(page.locator('#introScript')).to_have_value('native');page.locator('[data-intro-script=roman]').click();expect(page.locator('#aboutKaryaTitle')).to_contain_text('inka telusukondi');expect(page.locator('#introCopy')).to_contain_text('Digital pani');page.locator('[data-intro-script="'+'native'+'"]').click();expect(page.locator('#introCopy')).to_contain_text('డిజిటల్');expect(page.locator('#aboutKaryaTitle')).to_contain_text('కార్య');page.locator('#introLang').select_option('hi');expect(page.locator('#aboutKaryaTitle')).to_contain_text('कार्य');page.locator('#introLang').select_option('en');page.locator('#aboutKaryaTitle').click();expect(page.locator('#aboutKaryaIntro')).to_be_hidden()
                if size[0]==390:
                    shot=page.screenshot(type='jpeg',quality=62,animations='disabled');print('KARYA_GUIDED_OPENING_JPEG='+base64.b64encode(shot).decode(),flush=True)
                sample=page.locator('#exampleCard span').inner_text();page.locator('#exampleCard').click();expect(page.locator('#goal')).to_have_value(sample)
                assert page.locator('#goalCount').inner_text()==f"{len(page.locator('#goal').input_value())} / 2000";expect(page.locator('#strategy')).to_be_hidden();expect(page.locator('#mode')).to_be_hidden();expect(page.locator('#scopeNote')).to_be_hidden();page.locator('#taskHelp summary').click();expect(page.locator('#scopeNote')).to_be_visible();page.locator('#taskHelp summary').click();expect(page.locator('#scopeNote')).to_be_hidden();expect(page.locator('.expert-toggle')).to_be_hidden();expect(page.locator('.advancedSettings')).to_be_hidden();expect(page.locator('#plan')).to_be_visible()
                expect(page.locator('#plan')).to_be_disabled();expect(page.locator('#typedConfirmed')).not_to_be_checked();expect(page.locator('#intent .output-language')).to_be_hidden()
                if size[0]==390:capture(page,'INPUT')
                page.locator('#typedConfirmed').check();page.locator('#plan').click();expect(page.locator('#strategy')).to_be_visible();expect(page.locator('#intent')).to_be_hidden();expect(page.locator('#cards .option .score').first).to_be_hidden();expect(page.locator('#chooseHelp p')).to_be_hidden();expect(page.locator('#cards .is-recommended .route-label')).to_contain_text('RECOMMENDED DRAFT')
                if size[0]==390:capture(page,'OPTIONS')
                page.locator('#backToWelcome').click();assert 'Ramanujan' in page.locator('#goal').input_value()
                page.locator('#goal').fill('Prepare a polite extension email to my teacher. The reason is not confirmed.');page.locator('#typedConfirmed').check();page.locator('#plan').click();expect(page.locator('#strategy')).to_be_visible()
                page.locator('#cards .is-recommended').click();expect(page.locator('#approval')).to_be_visible();expect(page.locator('#strategy')).to_be_visible();expect(page.locator('#preview')).to_be_visible();expect(page.locator('#reviewHelp p')).to_be_hidden()
                if size[0]==390:capture(page,'PREVIEW')
                page.locator('#execute').click();expect(page.locator('#outcome')).to_be_visible();expect(page.locator('#receipt')).to_contain_text('Your draft is saved')
                expect(page.locator('#receipt .final-document')).to_be_visible();expect(page.get_by_role('button',name='Save as PDF',exact=True)).to_be_visible();expect(page.locator('#approval')).to_be_hidden();expect(page.locator('#resultHelp p')).to_be_hidden();expect(page.locator('#integrityDetails')).to_be_hidden()
                if size[0]==390:
                    shot=page.screenshot(type='jpeg',quality=62,animations='disabled');print('KARYA_GUIDED_RESULT_JPEG='+base64.b64encode(shot).decode(),flush=True)
                expect(page.get_by_text('Download text',exact=False)).to_have_count(0)
                expect(page.locator('#receipt .success button')).to_have_count(4)
                with page.expect_download() as dl: page.get_by_role('button',name='Save as PDF',exact=True).click()
                assert dl.value.suggested_filename=='karya-draft.pdf' and dl.value.path().read_bytes().startswith(b'%PDF-1.4')
                with page.expect_download() as formatted: page.get_by_text('Download formatted document').click()
                assert formatted.value.suggested_filename=='karya-draft.html';assert 'KARYA' in Path(formatted.value.path()).read_text(encoding='utf-8')
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1');assert not errors,errors
                expect(page.locator('#actionCoach')).to_be_visible()
                expect(page.locator('#actionCoach h3')).to_have_text('Next step')
                assert page.evaluate("sessionStorage.getItem('karya-action-v1')") is None
                page.locator('#coachBlocker').select_option('information');expect(page.locator('#coachRecovery')).to_contain_text('Leave it marked unknown')
                page.locator('#actionCoach > details > summary').click();expect(page.locator('#coachEnable')).to_be_visible()
                page.locator('#coachEnable').click();expect(page.locator('#coachMetrics')).to_be_visible()
                page.locator('#coachStart').click();page.locator('#coachOutcome').select_option('partial')
                expect(page.locator('#coachProgress')).to_have_text('Partly complete')
                expect(page.locator('#coachReport')).to_contain_text('self_report')
                page.locator('#coachClear').click();assert page.evaluate("sessionStorage.getItem('karya-action-v1')") is None
                # Verify exact stage-by-stage navigation and no extra plan/save requests during return.
                original=page.locator('#receipt .final-document').inner_text()
                calls=[];page.on('request',lambda request:calls.append(request.url) if request.method=='POST' and (request.url.endswith('/api/plan') or request.url.endswith('/api/execute')) else None)
                for step,visible in [(3,'#approval'),(1,'#intent'),(0,'.hero')]:
                    page.locator('#backToWelcome').click();expect(page.locator(visible)).to_be_visible()
                    if step:
                        box=page.locator('#flowNav').bounding_box();page.evaluate("document.querySelector('main').scrollTo(0,document.querySelector('main').scrollHeight)");page.wait_for_timeout(400)
                        assert page.locator('#flowNav').bounding_box()==box
                        expect(page.locator('#editTask')).to_be_visible()
                page.locator('.hero-cta').click();expect(page.locator('#typedConfirmed')).to_be_checked()
                page.locator('#plan').click();expect(page.locator('#viewSaved')).to_be_visible();page.locator('#viewSaved').click();expect(page.locator('#execute')).to_have_text('View saved result');page.locator('#execute').click()
                assert page.locator('#receipt .final-document').inner_text()==original;assert not calls,calls
                page.locator('#editTask').click();expect(page.locator('#typedConfirmed')).to_be_checked();page.locator('#introLang').select_option('te');expect(page.locator('#typedConfirmed')).to_be_checked();page.locator('#introLang').select_option('en')
                page.locator('#goal').fill('A different task');expect(page.locator('#typedConfirmed')).not_to_be_checked();expect(page.locator('#plan')).to_be_disabled()
                page.locator('#plan').evaluate('(el)=>el.disabled=false');page.locator('#plan').click();assert not calls,calls
                page.close()
                print('PASS: guided first visit, examples, edit/back, output preview, verified download, no horizontal overflow',size,flush=True)
            # Actual recording state + dual script journey using a synthetic microphone and mock providers.
            with patch.dict(os.environ,{'SARVAM_API_KEY':'synthetic-test-key','KARYA_MAX_VOICE_CALLS_PER_DAY':'12','KARYA_MAX_CALLS_PER_DAY':'50'}), patch('server.voice.transcribe',return_value={'transcript':'రేపటి ప్రాజెక్టు కోసం ఒక ప్రణాళిక తయారు చేయండి','language':'te-IN','reply_language':'te-IN','words':[]}) as stt, patch('server.voice.transliterate',return_value={'text':'Repati project kosam oka pranalika tayaru cheyandi'}) as translit:
                page=browser.new_page(viewport={'width':390,'height':844});page.goto(base);page.locator('.hero-cta').click();expect(page.locator('#voiceTask')).to_be_enabled();page.locator('#voiceTask').click();expect(page.locator('#recordHelpLimit')).to_be_hidden();page.locator('#recordHelp summary').click();expect(page.locator('#recordHelpLimit')).to_be_visible();page.locator('#recordHelp summary').click();expect(page.locator('#recordHelpLimit')).to_be_hidden()
                expect(page.locator('#voiceLang')).to_be_hidden();expect(page.locator('#voiceLang')).to_have_value('unknown');expect(page.locator('#voiceMax')).to_have_text('Max 20 sec');expect(page.locator('#recordIndicator')).to_be_visible();expect(page.locator('#recordVoice')).to_have_text('Stop');expect(page.locator('#voiceTask')).to_have_attribute('aria-pressed','true');expect(page.locator('#typeTask')).to_have_attribute('aria-pressed','false');assert page.locator('#voiceTask').evaluate('(el) => getComputedStyle(el).backgroundColor')=='rgb(219, 189, 114)';assert translit.call_count==0;capture(page,'RECORDING');page.wait_for_timeout(850);page.locator('#recordVoice').click()
                expect(page.locator('#goal')).to_have_value('రేపటి ప్రాజెక్టు కోసం ఒక ప్రణాళిక తయారు చేయండి');assert page.evaluate("romanizeNative('మీరు అనుమతించిన file సిద్ధంగా ఉంది. దాని content మరియు audit record-ను ధృవీకరించాను. ఇప్పుడు download చేసుకోవచ్చు.','te-IN')")=='meeru anumatinchina file siddhangaa undi. daani content mariyu audit record-nu dhruveekarinchaanu. ippudu download cheesukoovachchu.';expect(page.locator('#scriptSwitch')).to_be_enabled();expect(page.locator('#voiceTask')).to_have_attribute('aria-pressed','true');expect(page.locator('#typeTask')).to_have_attribute('aria-pressed','false');capture(page,'TRANSCRIPT');assert stt.call_count==1 and translit.call_count==0;expect(page.locator('#goal')).to_be_visible();expect(page.locator('#romanGoal')).to_be_hidden();page.locator('#scriptSwitch').click();expect(page.locator('#goal')).to_be_hidden();expect(page.locator('#romanGoal')).to_be_visible();expect(page.locator('#romanGoal')).to_have_value('reepati praajektu koosam oka pranaalika tayaaru cheeyandi');expect(page.locator('#romanCount')).to_have_text(f"{len(page.locator('#romanGoal').input_value())} / 1000");capture(page,'ROMAN');page.locator('#scriptSwitch').click();expect(page.locator('#goal')).to_be_visible();expect(page.locator('#romanGoal')).to_be_hidden();assert translit.call_count==0
                expect(page.locator('#quickReview')).to_have_text('Confirm task');expect(page.locator('#criticalReview')).to_be_hidden();page.locator('#quickReview').click();expect(page.locator('#quickReview')).to_have_text('Confirmed ✓');expect(page.locator('#voiceConfirmed')).to_be_checked();page.close()
                stt.return_value={'transcript':'कल के प्रोजेक्ट के लिए एक योजना बनाएं','language':'hi-IN','reply_language':'hi-IN','words':[]};translit.return_value={'text':'Kal ke project ke liye ek yojana banayein'}
                page=browser.new_page(viewport={'width':390,'height':844});page.goto(base);page.locator('.hero-cta').click();expect(page.locator('#voiceTask')).to_be_enabled();page.locator('#voiceTask').click();expect(page.locator('#recordIndicator')).to_be_visible();page.wait_for_timeout(850);page.locator('#recordVoice').click();expect(page.locator('#goal')).to_have_value('कल के प्रोजेक्ट के लिए एक योजना बनाएं');expect(page.locator('#scriptSwitch')).to_be_enabled();assert translit.call_count==0;expect(page.locator('#romanGoal')).to_be_hidden();page.locator('#scriptSwitch').click();expect(page.locator('#romanGoal')).to_be_visible();expect(page.locator('#romanGoal')).to_have_value('kal ke projekt ke lie ek yojanaa banaaen');expect(page.locator('#scriptSwitch')).to_contain_text('Hindi script');page.locator('#scriptSwitch').click();expect(page.locator('#goal')).to_have_value('कल के प्रोजेक्ट के लिए एक योजना बनाएं');expect(page.locator('#romanGoal')).to_be_hidden();assert stt.call_count==2 and translit.call_count==0;page.close()
                stt.return_value={'transcript':'Prepare a study plan for tomorrow','language':'en-IN','reply_language':'en-IN','words':[]}
                page=browser.new_page(viewport={'width':390,'height':844});page.goto(base);page.locator('.hero-cta').click();expect(page.locator('#voiceTask')).to_be_enabled();page.locator('#voiceTask').click();expect(page.locator('#recordIndicator')).to_be_visible();page.wait_for_timeout(850);page.locator('#recordVoice').click();expect(page.locator('#goal')).to_have_value('Prepare a study plan for tomorrow');expect(page.locator('#scriptControl')).to_be_hidden();assert stt.call_count==3 and translit.call_count==0;expect(page.locator('[data-voice-retry="te-IN"]')).to_be_hidden();page.locator('#reviewDetails > summary').click();page.locator('#wrongLanguage summary').click();expect(page.locator('[data-voice-retry="te-IN"]')).to_be_visible();stt.return_value={'transcript':'Repati chaduvu kosam oka pranalika tayaru cheyandi','language':'te-IN','reply_language':'te-IN','words':[]};translit.return_value={'text':'రేపటి చదువు కోసం ఒక ప్రణాళిక తయారు చేయండి'};page.on('dialog',lambda d:d.accept());page.locator('[data-voice-retry="te-IN"]').click();expect(page.locator('#recordIndicator')).to_be_visible();page.wait_for_timeout(850);page.locator('#recordVoice').click();expect(page.locator('#romanGoal')).to_have_value('Repati chaduvu kosam oka pranalika tayaru cheyandi');expect(page.locator('#romanGoal')).to_be_visible();expect(page.locator('#goal')).to_be_hidden();expect(page.locator('#scriptSwitch')).to_be_enabled();expect(page.locator('#syncNote')).to_contain_text('returned English letters');assert stt.call_count==4 and stt.call_args.args[0]['language']=='te-IN' and translit.call_count==0;expect(page.locator('[data-voice-retry="te-IN"]')).to_be_hidden();page.locator('#scriptSwitch').click();expect(page.locator('#goal')).to_be_visible();expect(page.locator('#goal')).to_have_value('రేపటి చదువు కోసం ఒక ప్రణాళిక తయారు చేయండి');assert translit.call_count==1 and translit.call_args.args[0]['source']=='en-IN' and translit.call_args.args[0]['target']=='te-IN';page.close()

                # Founder screenshot 1: preserve useful context and the real review gate,
                # while keeping successful transcript UI compact on narrow mobile screens.
                cases=[
                    ('en','en-IN','English','I need a college project tomorrow'),
                    ('te','te-IN','Telugu','నాకు రేపు కాలేజీ ప్రాజెక్టు చేయాలి'),
                    ('hi','hi-IN','Hindi','कल कॉलेज प्रोजेक्ट बनाना है'),
                ]
                for w,h in [(320,500),(390,844)]:
                    for lang,detected,name,transcript in cases:
                        stt.return_value={'transcript':transcript,'language':detected,'reply_language':detected,'language_probability':.82,'words':[]}
                        page=browser.new_page(viewport={'width':w,'height':h});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
                        plans=[]
                        def track_plan(route):
                            payload=route.request.post_data_json;plans.append(payload)
                            if payload['mode']=='demo':route.continue_()
                            else:route.abort()
                        page.route(base+'/api/plan',track_plan)
                        page.goto(base);page.locator('#introLang').select_option(lang);page.locator('.hero-cta').click()
                        page.locator('#voiceTask').click();expect(page.locator('#recordIndicator')).to_be_visible();page.wait_for_timeout(850);page.locator('#recordVoice').click()
                        expect(page.locator('#goal')).to_have_value(transcript);expect(page.locator('#voiceReview')).to_be_visible()
                        expect(page.locator('#smartContext')).to_be_visible();expect(page.locator('#smartContextQuestions li')).to_have_count(2)
                        expect(page.locator('#voiceReview > strong')).to_have_text(page.evaluate("KaryaLocale.translated('Review what you said')"))
                        expect(page.locator('#voiceReviewWarning')).to_be_hidden();expect(page.locator('#voiceReviewInfo')).to_be_hidden();expect(page.locator('#voiceReview .review-short')).to_be_hidden()
                        summary=page.locator('#reviewDetails > summary');confirm=page.locator('#quickReview')
                        page.wait_for_timeout(350)
                        geometry=summary.evaluate("""el=>{const a=el.getBoundingClientRect(),b=document.querySelector('#quickReview').getBoundingClientRect();return {bottom:a.bottom,top:b.top,ordered:!!(el.compareDocumentPosition(document.querySelector('#quickReview'))&Node.DOCUMENT_POSITION_FOLLOWING)}}""")
                        assert geometry['ordered'] and geometry['bottom']<geometry['top'],geometry
                        if lang=='en':
                            page.locator('#voiceReview').scroll_into_view_if_needed();capture(page,'COMPACT_REVIEW_'+str(w))
                        expect(page.locator('#voiceConfirmed')).not_to_be_checked()
                        page.locator('#plan').click();expect(page.locator('#error')).to_be_visible();assert not plans
                        summary.click();expect(page.locator('#voiceReviewInfo')).to_be_visible()
                        expected=page.evaluate("(s)=>KaryaLocale.translated(s)",f'Detected language: {name}.')
                        expect(page.locator('#voiceReviewInfo')).to_have_text(expected);expect(page.locator('#voiceDetectionScore')).to_contain_text('82%')
                        expect(page.locator('#voiceReview .review-short')).to_be_visible();expect(page.locator('#wrongLanguage summary')).to_be_visible()
                        page.locator('#wrongLanguage summary').click()
                        expect(page.locator('[data-voice-retry="te-IN"]')).to_be_visible();expect(page.locator('[data-voice-retry="hi-IN"]')).to_be_visible();expect(page.locator('[data-voice-retry="en-IN"]')).to_be_visible()
                        page.locator('#wrongLanguage summary').click();expect(page.locator('[data-voice-retry="te-IN"]')).to_be_hidden()
                        summary.click();expect(page.locator('#voiceReviewInfo')).to_be_hidden()
                        if lang!='en':
                            page.locator('#scriptSwitch').click();expect(page.locator('#romanGoal')).to_be_visible()
                            expect(page.locator('#syncNote')).to_have_text('');expect(page.locator('#syncNote')).to_be_hidden();expect(page.locator('#voiceConfirmed')).not_to_be_checked()
                            page.locator('#scriptSwitch').click();expect(page.locator('#goal')).to_have_value(transcript)
                        confirm.scroll_into_view_if_needed()
                        assert confirm.evaluate("""el=>{const r=el.getBoundingClientRect();const t=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);return t===el||el.contains(t)}""")
                        confirm.click();expect(page.locator('#voiceConfirmed')).to_be_checked()
                        expect(page.locator('#mode')).to_have_value('demo');page.locator('#plan').click();expect(page.locator('#strategy')).to_be_visible()
                        assert len(plans)==1 and plans[0]['intent_source']=='voice' and plans[0]['transcript_reviewed'] and len(plans[0]['critical_review'])==5
                        page.locator('#backToWelcome').click();expect(page.locator('#intent')).to_be_visible();expect(page.locator('#goal')).to_have_value(transcript);expect(page.locator('#voiceConfirmed')).to_be_checked()
                        page.locator('#plan').click();expect(page.locator('#strategy')).to_be_visible();assert len(plans)==1
                        page.locator('#editTask').click();expect(page.locator('#intent')).to_be_visible();expect(page.locator('#goal')).to_have_value(transcript);expect(page.locator('#voiceConfirmed')).to_be_checked()
                        page.locator('#goal').fill(transcript+' 10');expect(page.locator('#voiceConfirmed')).not_to_be_checked()
                        page.locator('#plan').click();expect(page.locator('#error')).to_be_visible();assert len(plans)==1
                        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1') and not errors
                        page.close();print('PASS compact transcript review',w,h,lang,'context retained, disclosure before confirm, safety gate',flush=True)
                # An unrecognized language remains a visible, actionable warning rather than silent success.
                stt.return_value={'transcript':'Prepare a study plan for tomorrow','language':'unknown','reply_language':'en-IN','words':[]}
                page=browser.new_page(viewport={'width':320,'height':500});page.goto(base);page.locator('.hero-cta').click();page.locator('#voiceTask').click();expect(page.locator('#recordIndicator')).to_be_visible();page.wait_for_timeout(850);page.locator('#recordVoice').click()
                expect(page.locator('#voiceReviewWarning')).to_be_visible();expect(page.locator('#voiceReviewWarning')).to_have_text('Check the detected language in Review details, or record again.')
                expect(page.locator('#voiceConfirmed')).not_to_be_checked();page.close()

            # No-credit failure-path audit of the guided hosted experience.
            page=browser.new_page(viewport={'width':390,'height':844},accept_downloads=True)
            failures=[];page.on('pageerror',lambda e:failures.append(str(e)))
            def hosted_html(route):
                resp=route.fetch()
                route.fulfill(response=resp,body=resp.text().replace('<option value="prism">','<option selected value="prism">').replace('<main>','<main><aside class="public-notice"><strong>Internal quota</strong><p id="limitedQuota">Remaining</p></aside>'))
            page.route(base+"/",hosted_html)
            page.route(base+"/api/status",lambda route:route.fulfill(json={'public_demo':True,'limited_live':True,'live_available':True,'voice_available':False,'transliteration_available':False,'remaining':{'saaras':2,'105b':2,'prism':2,'bulbul':2,'translit':2,'research':2},'max_options':4}))
            plan_modes=[];execute_attempts=[]
            plan_failure=[502,{'error':'Sarvam planning candidates failed local schema validation. No action executed.','diagnostics':{'category':'invalid_schema','completion_id':'synthetic-internal-id','shape_issues':[{'path':'candidates[0].content','code':'text_too_long'}]}}]
            def plan_fault(route):
                mode=route.request.post_data_json['mode'];plan_modes.append(mode)
                if mode=='prism':
                    route.fulfill(status=plan_failure[0],json=plan_failure[1])
                else:route.continue_()
            def execute_fault(route):
                execute_attempts.append(1)
                if len(execute_attempts)==1:route.fulfill(status=500,json={'error':'Local operation failed; verify available storage'})
                else:route.continue_()
            page.route(base+"/api/plan",plan_fault)
            page.route(base+"/api/execute",execute_fault)
            page.goto(base)
            expect(page.locator('#providerBrand')).to_have_text('Powered by Sarvam AI INDIA');expect(page.locator('.public-notice')).to_be_hidden();page.locator('#introLang').select_option('hi');expect(page.locator('#introScript')).to_be_enabled();expect(page.locator('#introScript')).to_have_value('native')
            page.locator('[data-intro-script="'+'native'+'"]').click();expect(page.locator('#aboutKaryaTitle')).to_contain_text('कार्य')
            page.locator('#introLang').select_option('en');expect(page.locator('#introScript')).to_be_disabled()
            page.locator('.hero-cta').click()
            page.locator('#typedConfirmed').check();page.locator('#plan').click();expect(page.locator('#error')).to_contain_text('Describe your goal first');assert not plan_modes
            page.locator('#goal').fill('Prepare a project');page.locator('#typedConfirmed').check();page.locator('#plan').click();expect(page.locator('#clarifyHint')).to_contain_text('One quick question');assert not plan_modes
            page.locator('#goal').fill('ప్రాజెక్ట్ చేయి');page.locator('#typedConfirmed').check();page.locator('#plan').click();expect(page.locator('#clarifyHint')).to_contain_text('ఏ విషయం గురించి');assert not plan_modes
            page.locator('#goal').fill('प्रोजेक्ट बनाओ');page.locator('#typedConfirmed').check();page.locator('#plan').click();expect(page.locator('#clarifyHint')).to_contain_text('किस विषय');assert not plan_modes
            page.locator('#goal').fill('Hello I am under the water please help');page.locator('#typedConfirmed').check();page.locator('#plan').click();expect(page.locator('#clarifyHint')).to_contain_text('not emergency assistance');assert not plan_modes
            goal='Prepare a short email to my teacher about an assignment extension.'
            page.locator('#goal').fill(goal);page.locator('#researchDetails summary').click();page.locator('#researchQuery').fill('Srinivasa Ramanujan');page.locator('#typedConfirmed').check();page.locator('#plan').click();expect(page.locator('#error')).to_contain_text('Confirm the public topic lookup');assert not plan_modes
            page.locator('#researchQuery').fill('');page.locator('#typedConfirmed').check();page.locator('#plan').click();expect(page.locator('#error')).to_contain_text('could not prepare a reliable result');expect(page.locator('#error')).not_to_contain_text('synthetic-internal-id');expect(page.locator('#goal')).to_have_value(goal);expect(page.locator('#fallbackDemo')).to_be_visible();expect(page.locator('#plan')).to_be_enabled()
            assert plan_modes==['prism']
            # Every failure is an explicit synthetic user click, never an
            # automatic retry. Provider text/IDs must not appear in guided UI.
            private_marker='synthetic-private-diagnostic-marker'
            cases=[
                (502,{'category':'http_error','http_status':402},'The live AI limit has been reached.'),
                (502,{'category':'http_error','http_status':429},'The live AI limit has been reached.'),
                (502,{'category':'transport_error'},'Live AI is temporarily unavailable or did not respond in time.'),
                (502,{'category':'http_error','http_status':503},'Live AI is temporarily unavailable or did not respond in time.'),
                (502,{'category':'token_cap','finish_reason':'length'},'Live AI reached its response limit before finishing the drafts.'),
                (502,{'category':'format_contract'},'A draft did not meet the requested format or include all required parts.'),
                (502,{'category':'format_contract','presentation_issues':[{'candidate':0,'issues':[private_marker]}]},'A presentation draft did not meet the requested details.'),
                (502,{'category':'format_contract','presentation_issues':[{'candidate':0,'issues':['first_action_language']}]},'A presentation first action was in a different language.'),
                (502,{'category':'format_contract','presentation_pair_issue':'duplicate_outline_roles'},'The presentation drafts repeat the same outline and team responsibilities.'),
                (502,{'category':'deadline_contract'},'A draft did not preserve a deadline or unconfirmed detail.'),
                (502,{'category':'feasibility_contract'},'A draft did not preserve a deadline or unconfirmed detail.'),
                (502,{'category':'invalid_drafts'},'Live AI returned placeholder or duplicate drafts.'),
                (502,{'category':'missing_key'},'Live AI is currently unavailable.'),
                (503,{'category':private_marker},'KARYA could not complete this step.'),
            ]
            for status,diagnostics,expected in cases:
                plan_failure[:]=[status,{'error':private_marker,'diagnostics':{**diagnostics,'request_id':private_marker}}]
                count=len(plan_modes)
                page.locator('#plan').click()
                expect(page.locator('#error')).to_contain_text(expected)
                expect(page.locator('#error')).not_to_contain_text(private_marker)
                expect(page.locator('#goal')).to_have_value(goal)
                expect(page.locator('#typedConfirmed')).to_be_checked()
                expect(page.locator('#plan')).to_be_enabled()
                expect(page.locator('#fallbackDemo')).to_be_visible()
                assert len(plan_modes)==count+1 and plan_modes[-1]=='prism'
            # Telugu users see the same safe presentation-specific message,
            # not an untranslated provider error. No new call on UI locale change.
            page.locator('#introLang').select_option('te')
            count=len(plan_modes)
            plan_failure[:]=[502,{'error':private_marker,'diagnostics':{'category':'format_contract','presentation_issues':[{'candidate':1,'issues':[private_marker]}]}}]
            page.locator('#plan').click()
            english='A presentation draft did not meet the requested details. Your task is unchanged; no incomplete result was saved.'
            expected=page.evaluate("(message)=>KaryaLocale.translated(message)",english)
            expect(page.locator('#error')).to_have_text(expected)
            expect(page.locator('#error')).not_to_contain_text(private_marker)
            expect(page.locator('#goal')).to_have_value(goal);expect(page.locator('#plan')).to_be_enabled()
            assert len(plan_modes)==count+1
            page.locator('#introLang').select_option('en')
            before_demo=len(plan_modes)
            page.wait_for_timeout(100)
            assert len(plan_modes)==before_demo
            page.locator('#fallbackDemo').click();expect(page.locator('#strategy')).to_be_visible();expect(page.locator('#strategyReason')).to_contain_text('Sample draft (not AI-generated)');assert plan_modes==['prism']*before_demo+['demo']
            page.locator('#cards .is-recommended').click();expect(page.locator('#approval')).to_be_visible();page.locator('#execute').click();expect(page.locator('#reviewError')).to_be_visible();expect(page.locator('#reviewError')).to_contain_text('could not complete this step');expect(page.locator('#preview')).to_be_visible();expect(page.locator('#execute')).to_be_enabled()
            page.locator('#execute').click();expect(page.locator('#outcome')).to_be_visible();expect(page.locator('#receipt')).to_contain_text('Your draft is saved');assert len(execute_attempts)==2
            page.context.grant_permissions(['clipboard-read','clipboard-write'])
            page.get_by_role('button',name='Copy text',exact=True).click();expect(page.get_by_role('button',name='Copied',exact=True)).to_be_visible()
            page.evaluate("window.print=()=>{window.__printed=true}")
            page.get_by_role('button',name='Save as Print PDF',exact=True).click();assert page.evaluate('window.__printed===true')
            with page.expect_download() as d: page.get_by_text('Download formatted document').click()
            assert d.value.path().stat().st_size>0
            page.locator('#newTask').click();expect(page.locator('#goalCount')).to_have_text('0 / 2000');expect(page.locator('#mode')).to_have_value('prism')
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1');assert not failures, failures
            page.close()
            print('PASS: guided empty/vague/emergency, consent checks, no-credit fallback, visible save error, copy, print, download, reset',flush=True)
            # Opt-in guide: genuine browser microphone controls with intercepted
            # speech responses, real local approval/export, no provider requests.
            from engine import demo_candidates
            guide_audio=base64.b64encode(b"ID3"+bytes(32)).decode()
            spoken_cases=[
                (320,500,'en','What can KARYA do?','Prepare a study plan for my exam on Friday. Create an outline and a checklist.','create my result','choose second','approve and save result','save as pdf'),
                (390,844,'te','కార్య ఏం చేయగలదు?','నా పరీక్ష కోసం శుక్రవారం చదువు ప్రణాళిక, రూపురేఖలు, చెక్‌లిస్ట్ తయారు చేయండి.','ఫలితం తయారు చేయండి','రెండో డ్రాఫ్ట్ ఎంచుకోండి','ఆమోదించి సేవ్ చేయండి','pdf డౌన్‌లోడ్ చేయండి'),
                (1366,900,'hi','कार्य क्या कर सकता है?','शुक्रवार की परीक्षा के लिए अध्ययन योजना, रूपरेखा और चेकलिस्ट बनाएं।','नतीजा तैयार करें','दूसरा मसौदा चुनें','मंज़ूर करके सहेजें','पीडीएफ डाउनलोड करें')]
            for w,h,lang,question,task,continue_cmd,choose_cmd,approve_cmd,pdf_cmd in spoken_cases:
                page=browser.new_page(viewport={'width':w,'height':h},accept_downloads=True)
                errors=[];calls=[];speech=[];executions=[];plans=[];hold_guide=[];held_guide=[];hold_plan=[];held_plan=[]
                page.on('pageerror',lambda e:errors.append(str(e)))
                page.route(base+'/api/status',lambda r:r.fulfill(json={'live_available':True,'voice_available':True,'translation_available':True,'transliteration_available':False,'limited_live':False,'public_demo':False,'max_options':4}))
                def stt_local(route):
                    b=route.request.post_data_json;calls.append('stt')
                    assert b['consent'] is True and b['audio'] and b['mime']
                    transcript=speech.pop(0)
                    code={'en':'en-IN','te':'te-IN','hi':'hi-IN'}[lang]
                    route.fulfill(json={'transcript':transcript,'language':code,'reply_language':code,'language_probability':.92,'words':[]})
                def guide_local(route):
                    b=route.request.post_data_json;calls.append('guide')
                    assert set(b)=={'answer','language','consent'} and b['consent'] is True
                    if hold_guide:held_guide.append(route)
                    else:route.fulfill(json={'audio':guide_audio,'mime':'audio/mpeg','text':'synthetic guide audio'})
                def summary_local(route):
                    b=route.request.post_data_json;calls.append('speak');assert b['consent'] is True
                    route.fulfill(json={'audio':guide_audio,'mime':'audio/mpeg','text':'synthetic result summary'})
                page.route(base+'/api/voice/transcribe',stt_local);page.route(base+'/api/voice/guide',guide_local);page.route(base+'/api/voice/speak',summary_local)
                def guide_plan(route):
                    plans.append(route.request.post_data_json)
                    if hold_plan:held_plan.append(route)
                    else:route.continue_()
                page.route(base+'/api/plan',guide_plan)
                page.route(base+'/api/execute',lambda r:(executions.append(r.request.post_data_json),r.continue_()))
                with patch.dict(os.environ,{'SARVAM_API_KEY':'fake-guide-fixture','KARYA_MAX_CALLS_PER_DAY':'50','KARYA_MAX_VOICE_CALLS_PER_DAY':'12'}),patch('sarvam.plan',side_effect=lambda g,k,*args,**kwargs:demo_candidates(g)) as planner,patch('sarvam.critique',side_effect=lambda g,actions,k:{a.id:{'goal_fit':.8,'needs_context':.1} for a in actions}) as prism:
                    page.goto(base);expect(page.locator('#guideShell')).to_be_hidden();reveal_legacy_guide_for_regression(page);expect(page.locator('#guideBody')).to_be_hidden();assert not calls
                    page.locator('#introLang').select_option(lang)
                    if lang!='en':page.locator('[data-intro-script=native]').click()
                    page.locator('#guideToggle').click();expect(page.locator('#guideBody')).to_be_visible();assert not calls
                    page.locator('#guideToggle').scroll_into_view_if_needed();capture(page,'VOICE_GUIDE_HOME_'+str(w))
                    expect(page.locator('#guideListen')).to_be_enabled()
                    page.locator('#guideListen').click();expect(page.locator('#guideAudio')).to_be_visible();assert calls==['guide']
                    page.locator('#guideListen').click();assert calls==['guide']
                    # A stale guide audio response cannot reopen/play after OFF.
                    page.locator('[data-guide-answer=details]').click();hold_guide.append(True)
                    page.locator('#guideListen').click();expect(page.locator('#guideListen')).to_be_disabled()
                    assert len(held_guide)==1 and calls==['guide','guide']
                    page.locator('#guideToggle').click();expect(page.locator('#guideBody')).to_be_hidden()
                    hold_guide.clear();held_guide.pop().fulfill(json={'audio':guide_audio,'mime':'audio/mpeg','text':'late synthetic audio'})
                    page.locator('#guideToggle').click();expect(page.locator('#guideAudio')).to_be_hidden();assert calls==['guide','guide']
                    # OFF while recording discards locally: no request and tracks stop.
                    page.locator('#guideMic').click();expect(page.locator('#guideMic')).to_have_text(page.evaluate("KaryaLocale.translated('Stop and show text')"))
                    page.locator('#guideToggle').click();expect(page.locator('#guideBody')).to_be_hidden();assert calls==['guide','guide']
                    page.locator('#guideToggle').click();expect(page.locator('#guideMic')).to_be_enabled()
                    def say(value):
                        count=len(calls);speech.append(value)
                        page.locator('#guideMic').click();expect(page.locator('#guideMic')).to_have_text(page.evaluate("KaryaLocale.translated('Stop and show text')"))
                        page.wait_for_timeout(350)
                        page.locator('#guideMic').click();expect(page.locator('#guideWords')).to_have_value(value)
                        expect(page.locator('#guideConfirm')).to_be_enabled()
                        assert len(calls)==count+1 and calls[-1]=='stt'
                        page.locator('#guideConfirm').click()
                    say(question);expect(page.locator('#guideAnswer')).to_be_visible();expect(page.locator('#guideApply')).to_be_hidden()
                    page.locator('#guideWords').fill('What is the weather in London?');page.locator('#guideConfirm').click()
                    expect(page.locator('#guideApply')).to_be_hidden();assert not plans and not executions
                    # A spoken full task can be handed into the existing voice review.
                    say(task);expect(page.locator('#guideUseTask')).to_be_visible();page.locator('#guideUseTask').click()
                    expect(page.locator('#intent')).to_be_visible();expect(page.locator('#voiceReview')).to_be_visible()
                    expect(page.locator('#saarasProof')).to_be_visible();expect(page.locator('#goal')).to_have_value(task)
                    assert not plans
                    page.locator('#mode').evaluate("el=>{el.value='prism';el.dispatchEvent(new Event('change'))}")
                    page.locator('#quickReview').click();expect(page.locator('#voiceConfirmed')).to_be_checked()
                    say(continue_cmd);expect(page.locator('#guideApply')).to_be_visible();assert not plans
                    expected_plans=1
                    if w==320:
                        hold_plan.append(True);page.locator('#guideApply').click();expect(page.locator('#plan')).to_be_disabled()
                        assert len(held_plan)==1
                        page.locator('#guideToggle').click();expect(page.locator('#guideBody')).to_be_hidden()
                        hold_plan.clear();held_plan.pop().continue_()
                        expect(page.locator('#plan')).to_be_enabled();expect(page.locator('#strategy')).to_be_hidden()
                        expect(page.locator('#clarifyHint')).to_have_text('The guide was turned off. The planning response was not shown; your task is unchanged.')
                        assert not executions
                        page.locator('#backToWelcome').click();expect(page.locator('.hero')).to_be_visible()
                        page.locator('#guideToggle').click();page.locator('.hero-cta').click()
                        expect(page.locator('#voiceConfirmed')).to_be_checked()
                        say(continue_cmd);expect(page.locator('#guideApply')).to_be_visible();expected_plans=2
                    page.locator('#guideApply').click();expect(page.locator('#strategy')).to_be_visible()
                    assert len(plans)==expected_plans and plans[-1]['intent_source']=='voice' and plans[-1]['transcript_reviewed'] is True
                    expect(page.locator('#planningProof')).to_be_visible();expect(page.locator('#prismProof')).to_be_visible()
                    expect(page.locator('#guideListenCurrent')).to_be_enabled();page.locator('#guideListenCurrent').click();expect(page.locator('#guideSpeechAudioSlot #voiceAudio')).to_be_visible()
                    say(choose_cmd);expect(page.locator('#guideApply')).to_be_visible();page.locator('#guideApply').click();expect(page.locator('#approval')).to_be_visible()
                    expect(page.locator('#cards .option').nth(1)).to_have_attribute('aria-pressed','true')
                    for ambiguous in ('yes',"don't save",page.locator('#guideAnswer').inner_text()):
                        say(ambiguous);expect(page.locator('#guideApply')).to_be_hidden();assert not executions
                    say(approve_cmd);expect(page.locator('#guideApply')).to_be_visible()
                    if w==320:
                        page.locator('#editTask').click();expect(page.locator('#intent')).to_be_visible()
                        expect(page.locator('#guideApply')).to_be_hidden();assert not executions
                        page.locator('#plan').click();expect(page.locator('#strategy')).to_be_visible()
                        assert len(plans)==expected_plans
                        page.locator('#cards .option').nth(1).click();expect(page.locator('#approval')).to_be_visible()
                        say(approve_cmd);expect(page.locator('#guideApply')).to_be_visible()
                    page.locator('#guideApply').click();assert not executions
                    page.locator('#execute').click();expect(page.locator('#outcome')).to_be_visible();assert len(executions)==1 and executions[0]['approve'] is True
                    expect(page.locator('#resultSpeech')).to_be_visible();expect(page.locator('#receipt .success button')).to_have_count(4)
                    page.locator('#resultSpeak').click();expect(page.locator('#resultAudioSlot #voiceAudio')).to_be_visible();n=calls.count('speak')
                    page.locator('#resultSpeak').click();assert calls.count('speak')==n
                    say(pdf_cmd);expect(page.locator('#guideApply')).to_be_visible()
                    with page.expect_download() as pdf:page.locator('#guideApply').click()
                    assert pdf.value.path().read_bytes().startswith(b'%PDF')
                    assert len(executions)==1 and len(plans)==expected_plans and not speech
                    expect(page.locator('#actionCoach')).to_be_visible();assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
                    page.locator('#guideToggle').click();expect(page.locator('#guideBody')).to_be_hidden()
                    page.wait_for_timeout(250);assert page.evaluate('document.querySelector(\"#outcome\").getBoundingClientRect().top < innerHeight')
                    assert not errors,errors
                    capture(page,'VOICE_GUIDE_'+str(w));page.close()
                print(f'PASS {w}: bounded voice guide, consent, actual microphone UI with synthetic transcript, safe commands/approval, mocked Bulbul replay, real PDF',flush=True)
            # No-key mode: written guide works, voice/AI unavailable, zero requests.
            page=browser.new_page(viewport={'width':320,'height':500});no_key_calls=[]
            page.route(base+'/api/status',lambda r:r.fulfill(json={'live_available':False,'voice_available':False,'translation_available':False,'transliteration_available':False,'max_options':4}))
            page.route(base+'/api/guide/**',lambda r:(no_key_calls.append(r.request.url),r.abort()))
            page.route(base+'/api/voice/**',lambda r:(no_key_calls.append(r.request.url),r.abort()))
            page.add_init_script("Object.defineProperty(window,'speechSynthesis',{value:undefined,configurable:true});window.pageGuideMicRequests=0;Object.defineProperty(navigator.mediaDevices,'getUserMedia',{value:()=>{window.pageGuideMicRequests++;return Promise.reject(new Error('unexpected microphone'))},configurable:true});")
            page.goto(base);expect(page.locator('#guideShell')).to_be_hidden();expect(page.locator('#aiVoiceToggle')).to_have_count(0);page.locator('#pageGuide').click();expect(page.locator('#voiceCompact')).to_be_visible();expect(page.locator('#pageGuideText')).to_contain_text('Welcome to Karya');assert not no_key_calls and page.evaluate('window.pageGuideMicRequests')==0
            reveal_legacy_guide_for_regression(page);page.locator('#guideToggle').click();expect(page.locator('#guideAnswer')).to_be_visible()
            expect(page.locator('#guideMic')).to_be_disabled();expect(page.locator('#guideListen')).to_be_disabled()
            page.locator('#guideWords').fill('What can KARYA do?');page.locator('#guideConfirm').click()
            expect(page.locator('#guideAskAi')).to_be_disabled();assert not no_key_calls
            page.close()
            # Isolate dynamic browser fixtures from earlier private daily voice
            # usage; production caps are unchanged and independently tested.
            with tempfile.TemporaryDirectory() as dynamic_root:
                dynamic_server=make_server(0,dynamic_root)
                dynamic_thread=threading.Thread(target=dynamic_server.serve_forever,daemon=True);dynamic_thread.start()
                original_base=base;base=f'http://127.0.0.1:{dynamic_server.server_address[1]}'
                try:
                    # Dynamic guide uses actual server entry points with mocked 105B/Bulbul
                    # (signed session token, explicit context, reviewed task reset).
                    dynamic_cases=[
                        (320,500,'en','What is this?','What detail is missing?','KARYA prepares a draft for you to review.','What date is the presentation due?'),
                        (390,844,'te','ఇది ఏంటి?','ఇంకా ఏ వివరాలు కావాలి?','కార్య మీరు సమీక్షించడానికి డ్రాఫ్ట్ తయారు చేస్తుంది.','ప్రెజెంటేషన్ తేదీ ఏమిటి?'),
                        (1366,900,'hi','ye kya hai?','और क्या विवरण चाहिए?','कार्य आपके लिए जाँचने वाला मसौदा बनाता है।','प्रेजेंटेशन की तारीख क्या है?')]
                    for w,h,lang,q,clarify,help_answer,clarify_answer in dynamic_cases:
                        page=browser.new_page(viewport={'width':w,'height':h});errors=[];plans=[];execs=[];speech_status=[]
                        page.on('response',lambda r:speech_status.append(r.status) if r.url.endswith('/api/guide/speak') else None)
                        page.on('pageerror',lambda e:errors.append(str(e)))
                        page.route(base+'/api/plan',lambda r:(plans.append(r.request),r.abort()))
                        page.route(base+'/api/execute',lambda r:(execs.append(r.request),r.abort()))
                        def ai_reply(req,key):
                            return {'kind':'clarify','message':clarify_answer,'field':'deadline'} if req['context'] else {'kind':'help','message':help_answer,'field':'none'}
                        with patch.dict(os.environ,{'SARVAM_API_KEY':'fake-dynamic-guide','KARYA_MAX_CALLS_PER_DAY':'50','KARYA_MAX_VOICE_CALLS_PER_DAY':'12'}),patch('guide_ai.ask',side_effect=ai_reply) as dynamic,patch('voice.synthesize',return_value={'audio':guide_audio,'mime':'audio/mpeg','text':'synthetic guide'}) as dynamic_tts:
                            page.goto(base);reveal_legacy_guide_for_regression(page);page.locator('#introLang').select_option(lang)
                            if lang!='en':page.locator('[data-intro-script=native]').click()
                            page.locator('#guideToggle').click()
                            page.locator('#guideWords').fill('What is the weather in London?');page.locator('#guideConfirm').click();page.locator('#guideAskAi').click()
                            expect(page.locator('#guideAiAnswer')).to_be_visible();assert dynamic.call_count==0;expect(page.locator('#guideAiProof')).to_be_hidden()
                            page.locator('#guideWords').fill(q);page.locator('#guideConfirm').click()
                            assert dynamic.call_count==0
                            page.locator('#guideAskAi').click();expect(page.locator('#guideAiAnswer')).to_have_text(help_answer)
                            expect(page.locator('#guideAiProof')).to_be_visible();expect(page.locator('#guideAudio')).to_be_hidden()
                            assert dynamic.call_count==1 and dynamic.call_args.args[0]['context']==''
                            page.locator('#guideAiSpeak').click()
                            try:expect(page.locator('#guideAudio')).to_be_visible()
                            except AssertionError:raise AssertionError('Dynamic guide speech response status: '+str(speech_status)+'; status text: '+page.locator('#guideStatus').inner_text()) from None
                            assert dynamic_tts.call_count==1 and dynamic_tts.call_args.args[0]==help_answer
                            page.locator('#guideAiSpeak').click();assert dynamic_tts.call_count==1
                            page.locator('#guideAiAnswer').scroll_into_view_if_needed();capture(page,'DYNAMIC_GUIDE_'+str(w))
                            page.locator('#guideTypeTask').click();expect(page.locator('#intent')).to_be_visible()
                            goal='Prepare my college presentation outline and checklist. The date is unknown.'
                            page.locator('#goal').fill(goal)
                            page.locator('#guideWords').fill(clarify);page.locator('#guideConfirm').click()
                            expect(page.locator('#guideAiContextLabel')).to_be_hidden()
                            page.locator('#typedConfirmed').check()
                            page.locator('#guideWords').fill(clarify);page.locator('#guideConfirm').click()
                            expect(page.locator('#guideAiContextLabel')).to_be_visible();page.locator('#guideAiContext').check()
                            page.locator('#guideAskAi').click();expect(page.locator('#guideAiAnswer')).to_have_text(clarify_answer)
                            assert dynamic.call_count==2 and dynamic.call_args.args[0]['context']==goal
                            expect(page.locator('#guideSkipDetail')).to_be_visible()
                            if w==390:
                                # Code-mixed spoken detail, real Chromium fake microphone,
                                # intercepted Saaras response, no live speech request.
                                page.route(base+'/api/voice/transcribe',lambda r:r.fulfill(json={'transcript':'Friday at 10 AM','language':'te-IN','reply_language':'te-IN','language_probability':.9,'words':[]}))
                                page.locator('#guideMic').click();expect(page.locator('#guideMic')).to_have_text(page.evaluate("KaryaLocale.translated('Stop and show text')"))
                                page.wait_for_timeout(350);page.locator('#guideMic').click();expect(page.locator('#guideWords')).to_have_value('Friday at 10 AM')
                            else:page.locator('#guideWords').fill('Friday at 10 AM')
                            page.locator('#guideConfirm').click()
                            expect(page.locator('#guideAddDetail')).to_be_visible();expect(page.locator('#goal')).to_have_value(goal)
                            page.locator('#guideAddDetail').click();expect(page.locator('#goal')).to_have_value(goal+'\nDate/time: Friday at 10 AM')
                            expect(page.locator('#typedConfirmed')).not_to_be_checked();assert not plans and not execs
                            if w==320:
                                # Simulated late dynamic response cannot change a closed guide.
                                held=[]
                                page.route(base+'/api/guide/ask',lambda r:held.append(r))
                                page.locator('#guideWords').fill(q);page.locator('#guideConfirm').click();page.locator('#guideAskAi').click()
                                expect(page.locator('#guideAskAi')).to_be_disabled();assert len(held)==1
                                page.locator('#guideToggle').click();expect(page.locator('#guideBody')).to_be_hidden()
                                held.pop().fulfill(json={'kind':'help','message':'STALE ANSWER','field':'none','token':None,'model_used':True})
                                page.locator('#backToWelcome').click();page.locator('#guideToggle').click()
                                expect(page.locator('#guideAiAnswer')).to_be_hidden();expect(page.locator('#guideAnswer')).not_to_contain_text('STALE ANSWER')
                            assert not plans and not execs and not errors,errors
                            page.close()
                        print(f'PASS {w}: dynamic scoped 105B guide, explicit reviewed task consent, signed Bulbul replay, no auto action, clarification re-review',flush=True)
                finally:
                    dynamic_server.shutdown();dynamic_server.server_close();dynamic_thread.join();base=original_base
            # Foreground opt-in prototype: real browser microphone track lifetime
            # and actual audio playback; deterministic analyser signal/transcripts
            # are test fixtures, not a natural-speech accuracy claim.
            with tempfile.TemporaryDirectory() as handsfree_root:
                hf_server=make_server(0,handsfree_root)
                hf_thread=threading.Thread(target=hf_server.serve_forever,daemon=True);hf_thread.start()
                hf_base=f'http://127.0.0.1:{hf_server.server_address[1]}'
                try:
                    import io, wave
                    sample=io.BytesIO()
                    with wave.open(sample,'wb') as wav:
                        wav.setnchannels(1);wav.setsampwidth(2);wav.setframerate(16000);wav.writeframes(b'\x00\x00'*6400)
                    hf_audio=base64.b64encode(sample.getvalue()).decode()
                    hf_vad="""(() => {
                        window.hfTracks=[];window.hfVadSilent=false;window.hfWatch=[];
                        const original=MediaDevices.prototype.getUserMedia;
                        MediaDevices.prototype.getUserMedia=async function(...args){
                            const stream=await original.apply(this,args);
                            window.hfTracks.push(...stream.getAudioTracks());
                            window.hfWatch.push(['mic',document.querySelector('#guideAudio').paused]);
                            return stream;
                        };
                        const native=AudioContext.prototype.createAnalyser;
                        AudioContext.prototype.createAnalyser=function(){
                            const node=native.call(this);let count=0;
                            node.getFloatTimeDomainData=values=>values.fill(!window.hfVadSilent&&++count<=5?.1:0);
                            return node;
                        };
                        document.addEventListener('play',e=>{if(e.target.id==='guideAudio')
                            window.hfWatch.push(['audio',window.hfTracks.every(t=>t.readyState==='ended')])},true);
                    })()"""
                    import time
                    def hf_wait(page,expr,milliseconds=30000):
                        deadline=time.monotonic()+milliseconds/1000
                        while time.monotonic()<deadline:
                            if page.evaluate(expr):return
                            page.wait_for_timeout(100)
                        raise AssertionError("Foreground wait failed: "+expr+"; events="+str(page.evaluate('hfWatch'))+"; status="+page.locator('#guideStatus').inner_text()+"; audio error="+str(page.evaluate("document.querySelector('#guideAudio').error?.code")))
                    cases=[(320,500,'en',['What is this?','Use these words','Explain simply','Use these words','What is this?']),
                           (390,844,'te',['ఇది ఏంటి?','yes']),(1366,900,'hi',[])]
                    for w,h,lang,transcripts in cases:
                        page=browser.new_page(viewport={'width':w,'height':h});errors=[];speech=[];uploads=[];plans=[];execs=[]
                        page.add_init_script(hf_vad);page.on('pageerror',lambda e:errors.append(str(e)))
                        page.route(hf_base+'/api/voice/guide',lambda r:(speech.append(r.request.post_data_json),r.fulfill(json={'audio':hf_audio,'mime':'audio/mpeg'})))
                        def hf_transcribe(r):
                            uploads.append(r.request.post_data_json)
                            value=transcripts[len(uploads)-1] if len(uploads)<=len(transcripts) else 'UNEXPECTED'
                            r.fulfill(json={'transcript':value,'language':{'en':'en-IN','te':'te-IN','hi':'hi-IN'}[lang],'reply_language':{'en':'en-IN','te':'te-IN','hi':'hi-IN'}[lang],'language_probability':.9,'words':[]})
                        page.route(hf_base+'/api/voice/transcribe',hf_transcribe)
                        page.route(hf_base+'/api/plan',lambda r:(plans.append(r.request),r.abort()))
                        page.route(hf_base+'/api/execute',lambda r:(execs.append(r.request),r.abort()))
                        with patch.dict(os.environ,{'SARVAM_API_KEY':'fake-foreground-guide','KARYA_MAX_CALLS_PER_DAY':'50','KARYA_MAX_VOICE_CALLS_PER_DAY':'30'}):
                            page.goto(hf_base);reveal_legacy_guide_for_regression(page);page.locator('#introLang').select_option(lang);page.locator('#guideToggle').click()
                            assert not uploads and not speech and page.evaluate('hfTracks.length')==0
                            expect(page.locator('#guideHandsFree')).to_be_enabled();page.locator('#guideHandsFree').click()
                            expect(page.locator('#guideHandsFree')).to_have_attribute('aria-pressed','true')
                            if w==320:
                                # Initial audio must finish before mic opens. Re-arm only
                                # after exact spoken confirmation and actual answer playback.
                                hf_wait(page,'hfTracks.length>=2')
                                expect(page.locator('#guideWords')).to_have_value('What is this?')
                                assert len(uploads)==1
                                hf_wait(page,'hfTracks.length>=5',20000)
                                expect(page.locator('#guideHandsFree')).to_have_attribute('aria-pressed','false',timeout=10000)
                                assert len(uploads)==5 and len(speech)==2,(len(uploads),len(speech))
                                expect(page.locator('#guideWords')).to_have_value('What is this?')
                                expect(page.locator('#guideConfirm')).to_be_enabled()
                                page.wait_for_timeout(600);assert len(uploads)==5
                                capture(page,'HANDSFREE_'+str(w))
                            elif w==390:
                                expect(page.locator('#guideHandsFree')).to_have_attribute('aria-pressed','false',timeout=18000)
                                assert len(uploads)==2 and len(speech)==1
                                expect(page.locator('#guideWords')).to_have_value('ఇది ఏంటి?')
                                expect(page.locator('#guideConfirm')).to_be_enabled()
                                # Silence sends nothing. Stop while mic actually open.
                                page.evaluate('window.hfVadSilent=true');page.locator('#guideHandsFree').click()
                                hf_wait(page,'hfTracks.length>=3')
                                expect(page.locator('#guideHandsFree')).to_have_attribute('aria-pressed','false',timeout=12000)
                                assert len(uploads)==2
                                expect(page.locator('#guideStatus')).to_have_text(page.evaluate("KaryaLocale.translated('No clear speech detected. Nothing was sent.')"))
                            else:
                                # Actual mic is open; blur cancellation closes every
                                # track and never sends the discarded recording.
                                hf_wait(page,'hfTracks.some(t=>t.readyState==="live")')
                                page.evaluate("window.dispatchEvent(new Event('blur'))")
                                expect(page.locator('#guideHandsFree')).to_have_attribute('aria-pressed','false')
                                page.wait_for_timeout(1800);assert not uploads
                            assert page.evaluate('hfTracks.every(t=>t.readyState==="ended")')
                            assert page.evaluate('hfWatch.every(x=>x[1]===true)'),page.evaluate('hfWatch')
                            assert not plans and not execs and not errors,errors
                        page.close();print(f'PASS {w}: bounded foreground hands-free guide, audio/mic exclusion, explicit confirmation, no save',flush=True)
                    # Historical companion fixture, staged voice work: actual existing plan/execute/PDF
                    # entry points with synthetic speech/audio interception only.
                    # No real model or transcription call, no natural voice claim.
                    task="Prepare a presentation outline and checklist for a fictional three-student renewable energy class on Friday."
                    sequence=["English","switch to Telugu","keep current language","Give me some examples","What will I get?",task,"use these words as my task","confirm task and create my result","confirm reviewed details and create results","choose first draft","confirm option one","approve and save option one","confirm save option one","save as pdf","confirm pdf download"]
                    page=legacy_companion_page(browser,viewport={'width':390,'height':844},accept_downloads=True);errors=[];uploads=[];plans=[];execs=[];reads=[]
                    page.add_init_script(hf_vad);page.on('pageerror',lambda e:errors.append(str(e)))
                    def work_stt(r):
                        payload=r.request.post_data_json;uploads.append(payload)
                        if len(uploads)>len(sequence):raise AssertionError("Unexpected voice-work capture")
                        value=sequence[len(uploads)-1]
                        result={'transcript':value,'language':'en-IN','reply_language':'en-IN','language_probability':.9,'words':[]}
                        if payload.get('guide_readback'):
                            from voice import work_task_readback
                            result['guide_readback_token']='mock-signed-task'
                            result['guide_readback_message']=work_task_readback(value,'en-IN')
                        r.fulfill(json=result)
                    def work_read(r):
                        payload=r.request.post_data_json;reads.append(payload)
                        run=hf_server.store.get_run(payload['run'])
                        row={'audio':hf_audio,'mime':'audio/mpeg'}
                        if payload.get('review_choice'):
                            o=next(o for o in run['options'] if o['id']==payload['review_choice'])
                            from voice import selected_review_summary
                            message,context_read=selected_review_summary(run,o['id'],run['head'],payload['language'])
                            row.update(text=message,review_choice=o['id'],head=run['head'],context_read=context_read)
                        elif payload.get('work_stage'):
                            from voice import work_run_summary
                            msg,complete=work_run_summary(run,payload['head'],payload['work_stage'],payload['language'])
                            row.update(text=msg,context_read=complete,work_stage=payload['work_stage'],head=run['head'])
                        else:
                            from voice import summary
                            row['text']=summary(run,payload['language'])
                        r.fulfill(json=row)
                    page.route(hf_base+'/api/voice/transcribe',work_stt)
                    page.route(hf_base+'/api/voice/guide',lambda r:r.fulfill(json={'audio':hf_audio,'mime':'audio/mpeg'}))
                    from voice import work_task_readback
                    page.route(hf_base+'/api/guide/speak',lambda r:r.fulfill(json={'audio':hf_audio,'mime':'audio/mpeg','text':work_task_readback(task,'en-IN')}))
                    page.route(hf_base+'/api/voice/speak',work_read)
                    page.route(hf_base+'/api/plan',lambda r:(plans.append(r.request.post_data_json),r.continue_()))
                    page.route(hf_base+'/api/execute',lambda r:(execs.append(r.request.post_data_json),r.continue_()))
                    with patch.dict(os.environ,{'SARVAM_API_KEY':'fake-voice-work'}),patch('server.sarvam.plan',side_effect=AssertionError('No live model request')),patch('server.sarvam.critique',side_effect=AssertionError('No Prism request')):
                        page.goto(hf_base);expect(page.locator('#guideShell')).to_be_hidden();expect(page.locator('#aiVoiceToggle')).to_be_visible();expect(page.locator('#voiceCompact')).to_be_hidden()
                        for control in ('#guideToggle','#guideMic','#guideWords','#guideHandsFree','#guideWork','#guideSpeakTask','#guideTypeTask'):expect(page.locator(control)).to_be_hidden()
                        expect(page.locator('#backToWelcome')).to_be_hidden();expect(page.locator('#editTask')).to_be_hidden()
                        page.evaluate("document.querySelector('#mode').value='demo';document.querySelector('#mode').dispatchEvent(new Event('change'))")
                        assert not plans and not execs and not uploads and page.evaluate('hfTracks.length')==0
                        with page.expect_download(timeout=90000) as download:
                            page.locator('#aiVoiceToggle').click()
                            expect(page.locator('#aiVoiceToggle')).to_have_attribute('aria-pressed','true')
                            hf_wait(page,"hfTracks.length>=8",45000)
                            expect(page.locator('#voiceCompactWords')).to_have_text(task)
                            expect(page.locator('#guideShell')).to_be_hidden()
                            hf_wait(page,"hfTracks.length>=10",45000)
                            expect(page.locator('#goal')).to_have_value(task)
                            assert not execs
                            voice_box=page.locator('#aiVoiceToggle').bounding_box();back_box=page.locator('#backToWelcome').bounding_box()
                            assert voice_box['x']+voice_box['width']<=back_box['x']
                            page.set_viewport_size({'width':320,'height':500})
                            rail=page.locator('#flowNav').bounding_box();main=page.locator('main').bounding_box()
                            assert main['y']+main['height']<=rail['y']+.5
                            for control in ('#aiVoiceToggle','#backToWelcome','#editTask'):
                                expect(page.locator(control)).to_be_visible();box=page.locator(control).bounding_box();assert box['y']>=0 and box['y']+box['height']<=500
                            page.set_viewport_size({'width':390,'height':844})
                            expect(page.locator('#aiVoiceToggle')).to_be_visible()
                            hf_wait(page,"hfTracks.length>=14",45000)
                            assert len(plans)==1 and not execs
                            expect(page.locator('#preview')).to_be_visible()
                            expect(page.locator('#outcome')).to_be_visible(timeout=15000)
                            expect(page.locator('#aiVoiceToggle')).to_have_attribute('aria-pressed','false',timeout=25000)
                        expect(page.locator('#guideShell')).to_be_hidden();expect(page.locator('#aiVoiceToggle')).to_be_visible()
                        assert page.evaluate('hfTracks.length')==16 # preflight + language + two switch turns + two help + ten work turns
                        assert len(uploads)==15 and len(plans)==1 and len(execs)==1,(len(uploads),len(plans),len(execs))
                        assert plans[0]['goal']==task and plans[0]['intent_source']=='voice' and plans[0]['transcript_reviewed'] is True
                        assert all(v=='verified' for v in plans[0]['critical_review'].values())
                        saved=hf_server.store.get_run(execs[0]['run'])
                        assert saved['receipt'] and saved['valid_chain'] and execs[0]['approve'] is True
                        assert execs[0]['action']==saved['options'][0]['id']
                        assert reads[1]['review_choice']==execs[0]['action']
                        assert page.evaluate('hfTracks.every(t=>t.readyState==="ended")') and page.evaluate('hfWatch.every(x=>x[1]===true)')
                        assert Path(download.value.path()).read_bytes().startswith(b'%PDF-')
                        assert not errors,errors
                        page.locator('#receipt').scroll_into_view_if_needed();capture(page,'LEGACY_VOICE_WORK_RECEIPT')
                    page.close();print('PASS legacy fixture 390: normal single AI voice button, two natural help questions then task, permission preflight, signed task readback, exact review/choose/save/export, real local receipt and spoken-request PDF',flush=True)

                    # Normal-view single-button permission, actual playback-end
                    # auto-mic, stop and late response protection at 320/desktop.
                    for w,h,lang in [(320,500,'en'),(390,844,'en'),(1366,900,'hi')]:
                        page=legacy_companion_page(browser,viewport={'width':w,'height':h});errors=[];uploads=[];held=[];welcomes=[];plans=[];execs=[]
                        page.add_init_script(hf_vad);page.on('pageerror',lambda e:errors.append(str(e)))
                        hold=[True]
                        def welcome(r):
                            payload=r.request.post_data_json;welcomes.append(payload)
                            assert payload['answer']=='work_language_offer' and payload['consent'] is True
                            assert page.evaluate('hfTracks.every(t=>t.readyState==="ended")')
                            if hold:held.append(r)
                            else:r.fulfill(json={'audio':hf_audio,'mime':'audio/mpeg'})
                        page.route(hf_base+'/api/voice/guide',welcome)
                        page.route(hf_base+'/api/voice/transcribe',lambda r:(uploads.append(r.request),r.abort()))
                        page.route(hf_base+'/api/plan',lambda r:(plans.append(r.request),r.abort()))
                        page.route(hf_base+'/api/execute',lambda r:(execs.append(r.request),r.abort()))
                        with patch.dict(os.environ,{'SARVAM_API_KEY':'fake-single-voice'}):
                            page.goto(hf_base);page.locator('#introLang').select_option(lang)
                            expect(page.locator('#guideShell')).to_be_hidden();expect(page.locator('#aiVoiceToggle')).to_be_visible()
                            expect(page.locator('#voiceCompact')).to_be_hidden();assert not uploads and not welcomes
                            expect(page.locator('#aiVoiceLabel')).to_have_text('KARYA Assistant');expect(page.locator('#aiVoiceToggle')).to_have_attribute('aria-label','Start KARYA Assistant')
                            # Home is scrollable inside its reserved rail; CTA can
                            # never be obscured by the one fixed-control equivalent.
                            page.locator('.hero-cta').scroll_into_view_if_needed()
                            rail=page.locator('#flowNav').bounding_box();main=page.locator('main').bounding_box();cta=page.locator('.hero-cta').bounding_box()
                            assert main['y']+main['height']<=rail['y']+.5
                            assert cta['y']+cta['height']<=rail['y']+.5
                            assert cta['y']>=main['y']-.5
                            if w<500:capture(page,f'LEGACY_SINGLE_VOICE_WELCOME_{w}')
                            page.locator('.hero-cta').click();expect(page.locator('#intent')).to_be_visible()
                            page.locator('#backToWelcome').click();expect(page.locator('.hero-cta')).to_be_visible()
                            assert page.locator('main').evaluate('el=>el.scrollTop')==0
                            page.locator('main').evaluate('el=>el.scrollTo(0,0)')
                            page.locator('#aiVoiceToggle').click();expect(page.locator('#aiVoiceToggle')).to_have_attribute('aria-pressed','true');expect(page.locator('#aiVoiceToggle')).to_have_attribute('aria-label','Stop KARYA Assistant')
                            hf_wait(page,'hfTracks.length>=1')
                            expect(page.locator('#voiceCompact')).to_be_visible()
                            # Await the deliberately held welcome response, then
                            # stop and prove it cannot re-open the mic.
                            deadline=time.monotonic()+5
                            while not held and time.monotonic()<deadline:page.wait_for_timeout(100)
                            assert len(held)==1 and page.evaluate('hfTracks.length')==1
                            page.locator('#aiVoiceToggle').click();expect(page.locator('#aiVoiceToggle')).to_have_attribute('aria-pressed','false')
                            expect(page.locator('#voiceCompact')).to_be_hidden()
                            expect(page.locator('#aiVoiceLabel')).to_have_text('KARYA Assistant')
                            held.pop().fulfill(json={'audio':hf_audio,'mime':'audio/mpeg'})
                            page.wait_for_timeout(1500);assert page.evaluate('hfTracks.length')==1 and not uploads
                            hold.clear();page.evaluate('window.hfVadSilent=true')
                            page.locator('#aiVoiceToggle').click()
                            hf_wait(page,'hfTracks.length>=3',20000) # second permission preflight, then actual mic after ended
                            expect(page.locator('#aiVoiceToggle')).to_have_attribute('aria-label','Stop KARYA Assistant')
                            assert page.evaluate('hfTracks.some(t=>t.readyState==="live")')
                            assert page.evaluate('hfWatch.every(x=>x[1]===true)'),page.evaluate('hfWatch')
                            page.locator('#aiVoiceToggle').click();expect(page.locator('#aiVoiceToggle')).to_have_attribute('aria-pressed','false')
                            page.wait_for_timeout(1800)
                            expect(page.locator('#aiVoiceLabel')).to_have_text('KARYA Assistant')
                            assert page.evaluate('hfTracks.every(t=>t.readyState==="ended")') and not uploads and not plans and not execs and not errors
                            expect(page.locator('#guideShell')).to_be_hidden()
                        page.close();print(f'PASS legacy fixture {w}: single normal AI voice control, permission before welcome, playback-end auto-listen, same-button stop/late response discard',flush=True)
                    # Denied permission never makes a paid welcome or microphone request.
                    page=legacy_companion_page(browser,viewport={'width':390,'height':844});calls=[];errors=[]
                    page.add_init_script("MediaDevices.prototype.getUserMedia=()=>Promise.reject(new DOMException('denied','NotAllowedError'))")
                    page.on('pageerror',lambda e:errors.append(str(e)))
                    page.route(hf_base+'/api/voice/**',lambda r:(calls.append(r.request.url),r.abort()))
                    with patch.dict(os.environ,{'SARVAM_API_KEY':'fake-single-voice'}):
                        page.goto(hf_base);expect(page.locator('#aiVoiceToggle')).to_be_visible()
                        page.locator('#aiVoiceToggle').click()
                        expect(page.locator('#aiVoiceToggle')).to_have_attribute('aria-pressed','false')
                        expect(page.locator('#voiceCompactStatus')).to_contain_text('Microphone permission unavailable')
                        assert not calls and not errors
                        expect(page.locator('#guideShell')).to_be_hidden()
                        page.locator('.hero-cta').click();page.locator('#goal').fill('Prepare a simple fictional study agenda.')
                        expect(page.locator('#typedConfirmed')).to_be_visible()
                    page.close();print('PASS legacy fixture 390: denied permission preserves normal typed fallback; zero voice calls',flush=True)

                    # Same normal floating session naturally answers a clear
                    # product example question without an extra tap or command.
                    for w,h,lang,question,answer in [(320,500,'en','Can you give me some examples?','examples'),(390,844,'te','ఉదాహరణలు చెప్పండి','examples'),(1366,900,'hi','उदाहरण बताएं','examples'),(390,844,'te','నాకు సరే దీని గురించి ఇంకా అర్థం కాలేదు. ఒకసారి full details-గా చెప్తావా కార్య గురించి?','more_details'),(320,500,'hi','Karya kaise kaam karta hai?','welcome'),(1366,900,'en','When can I use KARYA?','welcome')]:
                        page=legacy_companion_page(browser,viewport={'width':w,'height':h});errors=[];uploads=[];speech=[];actions=[]
                        page.add_init_script(hf_vad);page.on('pageerror',lambda e:errors.append(str(e)))
                        def spoken_help(r):
                            uploads.append(r.request.post_data_json)
                            code={'en':'en-IN','te':'te-IN','hi':'hi-IN'}[lang]
                            r.fulfill(json={'transcript':{'en':'English, English','te':'తెలుగు తెలుగు','hi':'हिंदी हिंदी'}[lang] if len(uploads)==1 else question,'language':code,'reply_language':code,'words':[]})
                        page.route(hf_base+'/api/voice/transcribe',spoken_help)
                        page.route(hf_base+'/api/voice/guide',lambda r:(speech.append(r.request.post_data_json),r.fulfill(json={'audio':hf_audio,'mime':'audio/mpeg'})))
                        page.route(hf_base+'/api/guide/speak',lambda r:(actions.append(r.request.url),r.abort()))
                        page.route(hf_base+'/api/plan',lambda r:(actions.append(r.request.url),r.abort()))
                        page.route(hf_base+'/api/execute',lambda r:(actions.append(r.request.url),r.abort()))
                        with patch.dict(os.environ,{'SARVAM_API_KEY':'fake-natural-help'}):
                            page.goto(hf_base);page.locator('#introLang').select_option(lang)
                            expect(page.locator('#guideShell')).to_be_hidden()
                            page.locator('#aiVoiceToggle').click()
                            hf_wait(page,'hfTracks.length>=4',20000)
                            page.evaluate('window.hfVadSilent=true')
                            assert len(uploads)==2 and [x['answer'] for x in speech]==['work_language_offer','work_welcome',answer] and not actions
                            assert uploads[0]['language']=='unknown' and uploads[1]['language']=={'en':'en-IN','te':'te-IN','hi':'hi-IN'}[lang]
                            expect(page.locator('#voiceCompactAnswer')).to_be_visible()
                            page.locator('#aiVoiceToggle').click();expect(page.locator('#voiceCompact')).to_be_hidden()
                            page.wait_for_timeout(1000)
                            assert len(uploads)==2 and page.evaluate('hfTracks.every(t=>t.readyState==="ended")') and not errors
                        page.close();print(f'PASS legacy fixture {w}: natural {lang} examples question answered and listening resumes with one visible control, no extra action',flush=True)


                    # Founder-style Telugu intake from the normal Tell us screen.
                    # Actual browser mic controls, synthetic transcript fixture,
                    # wrong language reply, explicit natural task alias after
                    # vague yes, no mutation before the reviewed readback.
                    page=legacy_companion_page(browser,viewport={'width':390,'height':844});errors=[];uploads=[];speech=[];readbacks=[];plans=[];execs=[];reads=[]
                    page.add_init_script(hf_vad);page.on('pageerror',lambda e:errors.append(str(e)))
                    task_te='నాకు Friday presentation ఉంది, 3 మంది students, 5 slides, budget 600 rupees. Outline, team roles and checklist కావాలి.'
                    turns=['Telugu Hindi','తెలుగు తెలుగు',task_te,'అవును','అవును, ఇదే నా పని','రిజల్ట్ ఇవ్వండి','వివరాలు చూశాను, ఫలితం తయారు చేయండి']
                    def recovery_stt(r):
                        data=r.request.post_data_json;uploads.append(data)
                        assert len(uploads)<=len(turns),'Unexpected recovery recording'
                        value=turns[len(uploads)-1]
                        result={'transcript':value,'language':'en-IN','reply_language':'en-IN','words':[]}
                        if data.get('guide_readback'):
                            assert data['guide_reply_language']=='te-IN'
                            result.update(guide_readback_token='mock-recovery-token',guide_readback_language='te-IN',guide_readback_message=work_task_readback(value,'te-IN'))
                        r.fulfill(json=result)
                    def recovery_read(r):
                        readbacks.append(r.request.post_data_json)
                        assert readbacks[-1]['language']=='te-IN'
                        r.fulfill(json={'audio':hf_audio,'mime':'audio/mpeg','text':work_task_readback(task_te,'te-IN')})
                    page.route(hf_base+'/api/voice/transcribe',recovery_stt)
                    page.route(hf_base+'/api/voice/guide',lambda r:(speech.append(r.request.post_data_json),r.fulfill(json={'audio':hf_audio,'mime':'audio/mpeg'})))
                    page.route(hf_base+'/api/guide/speak',recovery_read)
                    page.route(hf_base+'/api/plan',lambda r:(plans.append(r.request.post_data_json),r.continue_()))
                    page.route(hf_base+'/api/voice/speak',work_read)
                    page.route(hf_base+'/api/execute',lambda r:(execs.append(r.request),r.abort()))
                    with patch.dict(os.environ,{'SARVAM_API_KEY':'fake-recovery'}),patch('server.sarvam.plan',side_effect=AssertionError('No live model request')):
                        page.goto(hf_base);page.locator('.hero-cta').click()
                        page.evaluate("document.querySelector('#mode').value='demo';document.querySelector('#mode').dispatchEvent(new Event('change'))")
                        expect(page.locator('#goal')).to_have_value('')
                        page.locator('#aiVoiceToggle').click()
                        hf_wait(page,'hfTracks.length>=4',35000)
                        expect(page.locator('#voiceCompactPrompt')).to_contain_text('కార్యను అడగండి')
                        hf_wait(page,'hfTracks.length>=6',35000)
                        # Language choice + invalid generic acknowledgement have
                        # both triggered a single bounded rephrase, no mutation.
                        expect(page.locator('#goal')).to_have_value('')
                        expect(page.locator('#aiVoiceToggle')).to_have_attribute('aria-pressed','true')
                        assert len(uploads)==4 and not plans and not execs
                        expect(page.locator('#voiceCompactWords')).to_have_text(task_te)
                        hf_wait(page,'hfTracks.length>=7',35000)
                        expect(page.locator('#goal')).to_have_value(task_te)
                        assert page.locator('#introLang').input_value()=='en'
                        assert speech[0]['answer']=='work_language_offer'
                        assert speech[1]['answer']=='work_recover_language'
                        assert all(x['language']=='te-IN' for x in speech[2:])
                        assert [x['answer'] for x in speech][2:]==['work_welcome','work_recover_confirm','work_confirm']
                        assert len(readbacks)==1 and len(uploads)==5 and not plans and not execs
                        expect(page.locator('#cards')).to_be_visible(timeout=25000)
                        page.evaluate('window.hfVadSilent=true')
                        assert len(plans)==1 and plans[0]['goal']==task_te and plans[0]['transcript_reviewed'] is True and not execs
                        assert all(v=='verified' for v in plans[0]['critical_review'].values())
                        assert len(uploads)==7 and page.locator('#introLang').input_value()=='en'
                        page.locator('#aiVoiceToggle').click()
                        expect(page.locator('#voiceCompact')).to_be_hidden()
                        assert page.evaluate('hfTracks.every(t=>t.readyState==="ended")') and not errors
                    page.close();print('PASS legacy fixture 390: ambiguous mixed-language reply rejected then repeated Telugu accepted; Telugu code-mix task and generic yes recovery, natural explicit task adoption + reviewed local plan, selected spoken language preserved without changing UI',flush=True)


                    # Language switch is explicit, session-local and cannot
                    # alter the current task. Read-only help stays in scope.
                    page=legacy_companion_page(browser,viewport={'width':390,'height':844});errors=[];uploads=[];speech=[];actions=[]
                    page.add_init_script(hf_vad);page.on('pageerror',lambda e:errors.append(str(e)))
                    words_switch=['English','switch to Telugu','తెలుగు తెలుగు','మరిన్ని వివరాలు చెప్పండి','switch to Hindi']
                    def switched_stt(r):
                        uploads.append(r.request.post_data_json);assert len(uploads)<=len(words_switch)
                        r.fulfill(json={'transcript':words_switch[len(uploads)-1],'language':'en-IN','reply_language':'en-IN','words':[]})
                    page.route(hf_base+'/api/voice/transcribe',switched_stt)
                    page.route(hf_base+'/api/voice/guide',lambda r:(speech.append(r.request.post_data_json),r.fulfill(json={'audio':hf_audio,'mime':'audio/mpeg'})))
                    for endpoint in ('plan','execute','guide/speak'):
                        page.route(hf_base+'/api/'+endpoint,lambda r:(actions.append(r.request),r.abort()))
                    with patch.dict(os.environ,{'SARVAM_API_KEY':'fake-switch'}):
                        page.goto(hf_base);page.locator('#aiVoiceToggle').click()
                        expect(page.locator('#aiVoiceToggle')).to_have_attribute('aria-pressed','false',timeout=30000)
                        assert len(uploads)==5 and not actions and not errors
                        assert [x['language'] for x in uploads]==['unknown','en-IN','unknown','te-IN','te-IN']
                        assert [(x['answer'],x['language']) for x in speech]==[('work_language_offer','en-IN'),('work_welcome','en-IN'),('work_confirm_language_switch','en-IN'),('work_welcome','te-IN'),('more_details','te-IN')]
                        expect(page.locator('#goal')).to_have_value('')
                        assert page.locator('#introLang').input_value()=='en'
                        assert page.evaluate('hfTracks.every(t=>t.readyState==="ended")')
                    page.close();print('PASS legacy fixture 390: explicit one-time conversation language switch requested and separately confirmed before native more-details answer, second switch safely stops; no task or action',flush=True)


                    # Explicit decline must not change conversation language or task.
                    page=legacy_companion_page(browser,viewport={'width':390,'height':844});uploads=[];speech=[];actions=[];errors=[]
                    page.add_init_script(hf_vad);page.on('pageerror',lambda e:errors.append(str(e)))
                    decline=['English, English','switch to Hindi','keep current language','Can you give me some examples?']
                    def decline_stt(r):
                        uploads.append(r.request.post_data_json);assert len(uploads)<=len(decline)
                        r.fulfill(json={'transcript':decline[len(uploads)-1],'language':'en-IN','reply_language':'en-IN','words':[]})
                    page.route(hf_base+'/api/voice/transcribe',decline_stt)
                    page.route(hf_base+'/api/voice/guide',lambda r:(speech.append(r.request.post_data_json),r.fulfill(json={'audio':hf_audio,'mime':'audio/mpeg'})))
                    for endpoint in ('plan','execute','guide/speak'):
                        page.route(hf_base+'/api/'+endpoint,lambda r:(actions.append(r.request),r.abort()))
                    with patch.dict(os.environ,{'SARVAM_API_KEY':'fake-switch-decline'}):
                        page.goto(hf_base);page.locator('#aiVoiceToggle').click()
                        hf_wait(page,'hfTracks.length>=6',35000);page.evaluate('window.hfVadSilent=true')
                        assert len(uploads)==4 and not actions and not errors
                        assert [(x['answer'],x['language']) for x in speech]==[('work_language_offer','en-IN'),('work_welcome','en-IN'),('work_confirm_language_switch','en-IN'),('examples','en-IN')],speech # same-language welcome is replayed from the session cache
                        expect(page.locator('#goal')).to_have_value('')
                        page.locator('#aiVoiceToggle').click()
                    page.close();print('PASS legacy fixture 390: declined language switch preserves original language and empty task',flush=True)

                    # An actual empty STT response is not converted to a goal
                    # or replayed automatically; user may speak once more.
                    page=legacy_companion_page(browser,viewport={'width':390,'height':844});uploads=[];speech=[];actions=[];errors=[]
                    page.add_init_script(hf_vad);page.on('pageerror',lambda e:errors.append(str(e)))
                    def empty_stt(r):
                        uploads.append(r.request.post_data_json)
                        assert uploads[-1].get('guide_allow_empty') is True
                        r.continue_()
                    provider=[]
                    def mock_blank_provider(req,opener,cap,service):
                        assert service=='Saaras'
                        provider.append(req.full_url)
                        return {'transcript':'   ' if len(provider)==1 else 'English, English','language_code':'en-IN'}
                    page.route(hf_base+'/api/voice/transcribe',empty_stt)
                    page.route(hf_base+'/api/voice/guide',lambda r:(speech.append(r.request.post_data_json),r.fulfill(json={'audio':hf_audio,'mime':'audio/mpeg'})))
                    page.route(hf_base+'/api/plan',lambda r:(actions.append(r.request),r.abort()))
                    page.route(hf_base+'/api/execute',lambda r:(actions.append(r.request),r.abort()))
                    with patch.dict(os.environ,{'SARVAM_API_KEY':'fake-empty','KARYA_MAX_CALLS_PER_DAY':'50','KARYA_MAX_VOICE_CALLS_PER_DAY':'12'}),patch('voice._request',side_effect=mock_blank_provider):
                        page.goto(hf_base);page.locator('#aiVoiceToggle').click()
                        hf_wait(page,'hfTracks.length>=4',25000);page.evaluate('window.hfVadSilent=true')
                        assert len(uploads)==len(provider)==2 and [x['answer'] for x in speech]==['work_language_offer','work_recover_language','work_welcome']
                        expect(page.locator('#goal')).to_have_value('')
                        page.locator('#aiVoiceToggle').click();assert not actions and not errors
                    page.close();print('PASS legacy fixture 390: successful blank provider response through actual HTTP handler prompts fresh speech only, no task or automatic plan',flush=True)

                    # One narrow contextual follow-up for a sparse task. Its
                    # separate signed readback and explicit addition preserve Task A.
                    page=legacy_companion_page(browser,viewport={'width':390,'height':844});uploads=[];speech=[];actions=[];errors=[];readbacks=[]
                    page.add_init_script(hf_vad);page.on('pageerror',lambda e:errors.append(str(e)))
                    sparse='I need a college presentation'
                    extra='Renewable energy'
                    detail_turns=['తెలుగు',sparse,'ఇదే నా పని',extra,'ఈ వివరాన్ని చేర్చండి']
                    def detail_stt(r):
                        payload=r.request.post_data_json;uploads.append(payload)
                        assert len(uploads)<=len(detail_turns)
                        value=detail_turns[len(uploads)-1]
                        data={'transcript':value,'language':'en-IN','reply_language':'en-IN','words':[]}
                        if payload.get('guide_readback'):
                            kind=payload.get('guide_readback_kind','task')
                            assert kind==('detail' if value==extra else 'task')
                            message=work_task_readback(value,'te-IN',kind)
                            data.update(guide_readback_token='mock-detail',guide_readback_language='te-IN',guide_readback_message=message)
                            readbacks.append(message)
                        r.fulfill(json=data)
                    page.route(hf_base+'/api/voice/transcribe',detail_stt)
                    page.route(hf_base+'/api/voice/guide',lambda r:(speech.append(r.request.post_data_json),r.fulfill(json={'audio':hf_audio,'mime':'audio/mpeg'})))
                    page.route(hf_base+'/api/guide/speak',lambda r:r.fulfill(json={'audio':hf_audio,'mime':'audio/mpeg','text':readbacks[-1]}))
                    page.route(hf_base+'/api/plan',lambda r:(actions.append(r.request),r.abort()))
                    page.route(hf_base+'/api/execute',lambda r:(actions.append(r.request),r.abort()))
                    with patch.dict(os.environ,{'SARVAM_API_KEY':'fake-detail'}):
                        page.goto(hf_base);page.locator('#aiVoiceToggle').click()
                        hf_wait(page,'hfTracks.length>=6',35000)
                        expect(page.locator('#goal')).to_have_value(sparse)
                        assert not actions and len(readbacks)==2
                        assert speech[-1]['answer']=='work_detail_topic' and speech[-1]['language']=='te-IN'
                        hf_wait(page,'hfTracks.length>=7',20000)
                        page.evaluate('window.hfVadSilent=true')
                        expect(page.locator('#goal')).to_have_value(sparse+'\nTopic: '+extra)
                        assert len(uploads)==5 and not actions and not errors
                        expect(page.locator('#voiceConfirmed')).not_to_be_checked()
                        page.locator('#aiVoiceToggle').click()
                        assert page.evaluate('hfTracks.every(t=>t.readyState==="ended")')
                    page.close();print('PASS legacy fixture 390: one localized missing-topic question, separately read-back details added only after explicit confirmation; original task preserved',flush=True)

                    # An old recorder's late error or stop cannot cancel a new voice session.
                    page=legacy_companion_page(browser,viewport={'width':390,'height':844});errors=[];uploads=[]
                    page.add_init_script(hf_vad+";window.hfRecorders=[];const NativeRecorder=window.MediaRecorder;window.MediaRecorder=class extends NativeRecorder{constructor(...a){super(...a);hfRecorders.push(this)}};")
                    page.on('pageerror',lambda e:errors.append(str(e)))
                    page.route(hf_base+'/api/voice/transcribe',lambda r:(uploads.append(r.request),r.abort()))
                    page.route(hf_base+'/api/voice/guide',lambda r:r.fulfill(json={'audio':hf_audio,'mime':'audio/mpeg'}))
                    with patch.dict(os.environ,{'SARVAM_API_KEY':'fake-stale-recorder'}):
                        page.goto(hf_base);page.evaluate('window.hfVadSilent=true')
                        page.locator('#aiVoiceToggle').click()
                        hf_wait(page,'hfRecorders.length===1&&hfRecorders[0].state==="recording"')
                        page.locator('#aiVoiceToggle').click()
                        page.locator('#aiVoiceToggle').click()
                        hf_wait(page,'hfRecorders.length===2&&hfRecorders[1].state==="recording"')
                        page.evaluate("hfRecorders[0].dispatchEvent(new Event('error'));hfRecorders[0].dispatchEvent(new Event('stop'))")
                        expect(page.locator('#aiVoiceToggle')).to_have_attribute('aria-pressed','true')
                        assert page.evaluate('hfRecorders[1].state==="recording"&&hfTracks.at(-1).readyState==="live"')
                        page.locator('#aiVoiceToggle').click()
                        assert page.evaluate('hfTracks.every(t=>t.readyState==="ended")') and not uploads and not errors
                    page.close();print('PASS legacy fixture: stale recorder error/stop cannot cancel newer voice session',flush=True)

                    # Pending manual permission result after navigation must be disposed.
                    page=browser.new_page(viewport={'width':390,'height':844});errors=[];uploads=[]
                    page.add_init_script(hf_vad+";const real=MediaDevices.prototype.getUserMedia;MediaDevices.prototype.getUserMedia=function(...args){return new Promise((resolve,reject)=>{window.releaseManual=()=>real.apply(this,args).then(resolve,reject)})};")
                    page.on('pageerror',lambda e:errors.append(str(e)))
                    page.route(hf_base+'/api/voice/transcribe',lambda r:(uploads.append(r.request),r.abort()))
                    with patch.dict(os.environ,{'SARVAM_API_KEY':'fake-manual-privacy'}):
                        page.goto(hf_base);page.locator('.hero-cta').click();page.locator('#goal').fill('Keep my draft')
                        page.locator('#voiceTask').click()
                        hf_wait(page,'typeof releaseManual==="function"')
                        page.evaluate("window.dispatchEvent(new Event('pagehide'))")
                        page.evaluate('releaseManual()')
                        hf_wait(page,'hfTracks.length===1&&hfTracks.every(t=>t.readyState==="ended")')
                        expect(page.locator('#goal')).to_have_value('Keep my draft')
                        assert not uploads and not errors
                    page.close();print('PASS 390: late manual permission never records or transcribes after pagehide',flush=True)

                    # Force continuous speech at the bounded recording ceiling.
                    page=legacy_companion_page(browser,viewport={'width':390,'height':844});errors=[];uploads=[];speech=[]
                    page.add_init_script(hf_vad+";const create=AudioContext.prototype.createAnalyser;AudioContext.prototype.createAnalyser=function(){const n=create.call(this);n.getFloatTimeDomainData=v=>v.fill(.1);return n};const nativeTimeout=window.setTimeout;window.setTimeout=(f,ms,...a)=>nativeTimeout(f,ms===12000?1200:ms,...a);")
                    page.on('pageerror',lambda e:errors.append(str(e)))
                    page.route(hf_base+'/api/voice/transcribe',lambda r:(uploads.append(r.request),r.abort()))
                    page.route(hf_base+'/api/voice/guide',lambda r:(speech.append(r.request.post_data_json),r.fulfill(json={'audio':hf_audio,'mime':'audio/mpeg'})))
                    with patch.dict(os.environ,{'SARVAM_API_KEY':'fake-cap'}):
                        page.goto(hf_base);page.locator('#aiVoiceToggle').click()
                        expect(page.locator('#aiVoiceToggle')).to_have_attribute('aria-pressed','false',timeout=15000)
                        expect(page.locator('#voiceCompactStatus')).to_contain_text('Recording reached the time limit')
                        assert [x['answer'] for x in speech]==['work_language_offer','work_recover_duration'] and not uploads and not errors
                    page.close();print('PASS legacy fixture: continuous speech duration distinguished from silence; no partial upload',flush=True)

                    # Silence is not uploaded; exactly one bounded recovery,
                    # then safe stop if still no speech. No plan or save.
                    page=legacy_companion_page(browser,viewport={'width':320,'height':500});speech=[];uploads=[];errors=[]
                    page.add_init_script(hf_vad);page.on('pageerror',lambda e:errors.append(str(e)))
                    page.route(hf_base+'/api/voice/transcribe',lambda r:(uploads.append(r.request),r.abort()))
                    page.route(hf_base+'/api/voice/guide',lambda r:(speech.append(r.request.post_data_json),r.fulfill(json={'audio':hf_audio,'mime':'audio/mpeg'})))
                    with patch.dict(os.environ,{'SARVAM_API_KEY':'fake-silence'}):
                        page.goto(hf_base);page.evaluate('window.hfVadSilent=true')
                        page.locator('#aiVoiceToggle').click()
                        expect(page.locator('#aiVoiceToggle')).to_have_attribute('aria-pressed','false',timeout=25000)
                        assert [x['answer'] for x in speech]==['work_language_offer','work_recover_language'] and not uploads and not errors
                        assert page.evaluate('hfTracks.every(t=>t.readyState==="ended")')
                        expect(page.locator('#voiceCompactStatus')).to_contain_text('No clear microphone speech was detected')
                        # No language choice yet: retry must ask again, not silently adopt default English.
                        page.locator('#aiVoiceToggle').click()
                        hf_wait(page,'hfTracks.length>=5',20000)
                        expect(page.locator('#voiceCompactPrompt')).to_contain_text('English / తెలుగు / हिन्दी')
                        assert not uploads
                        page.locator('#aiVoiceToggle').click()
                        page.locator('#introLang').select_option('te');page.locator('#aiVoiceToggle').click()
                        hf_wait(page,'hfTracks.length>=7',20000)
                        assert speech[-1]['answer']=='work_welcome' and speech[-1]['language']=='te-IN' and not uploads
                        page.locator('#aiVoiceToggle').click();assert page.evaluate('hfTracks.every(t=>t.readyState==="ended")')
                    page.close();print('PASS legacy fixture 320: silence sends no audio, one bounded recovery then stop; existing language menu provides explicit fallback without new control',flush=True)

                    # First-time user can ask a known product question in the
                    # same work journey without creating a task; exact second
                    # phrase confirms only fixed help and re-arms after playback.
                    page=browser.new_page(viewport={'width':320,'height':500});errors=[];uploads=[];speech=[];plans=[];execs=[]
                    page.add_init_script(hf_vad);page.on('pageerror',lambda e:errors.append(str(e)))
                    faq_words=['What is KARYA?','ask this question']
                    def faq_stt(r):
                        payload=r.request.post_data_json;uploads.append(payload)
                        value=faq_words[min(len(uploads)-1,1)]
                        data={'transcript':value,'language':'en-IN','reply_language':'en-IN','words':[]}
                        if payload.get('guide_readback'):data.update(guide_readback_token='mock-faq',guide_readback_message=work_task_readback(value,'en-IN'))
                        r.fulfill(json=data)
                    page.route(hf_base+'/api/voice/transcribe',faq_stt)
                    page.route(hf_base+'/api/voice/guide',lambda r:(speech.append(r.request.post_data_json),r.fulfill(json={'audio':hf_audio,'mime':'audio/mpeg'})))
                    page.route(hf_base+'/api/guide/speak',lambda r:r.fulfill(json={'audio':hf_audio,'mime':'audio/mpeg','text':work_task_readback(faq_words[0],'en-IN')}))
                    page.route(hf_base+'/api/plan',lambda r:(plans.append(r.request),r.abort()))
                    page.route(hf_base+'/api/execute',lambda r:(execs.append(r.request),r.abort()))
                    with patch.dict(os.environ,{'SARVAM_API_KEY':'fake-voice-work'}):
                        page.goto(hf_base);reveal_legacy_guide_for_regression(page);page.locator('#guideToggle').click();expect(page.locator('#guideWork')).to_be_enabled()
                        page.locator('#guideWork').click()
                        hf_wait(page,'hfTracks.length>=3',25000)
                        assert len(uploads)==2 and not plans and not execs
                        expect(page.locator('#goal')).to_have_value('')
                        expect(page.locator('#intent')).to_be_hidden()
                        page.locator('#guideWork').click()
                        assert page.evaluate('hfTracks.every(t=>t.readyState==="ended")') and not errors,errors
                    page.close();print('PASS 320: known voice question answered without creating task; next foreground turn re-armed',flush=True)

                    # Explicit scoped dynamic voice question (actual request
                    # validation/token route, mocked provider answer/readout).
                    # Out-of-scope follow-up must remain a question, not a task.
                    page=browser.new_page(viewport={'width':390,'height':844});errors=[];uploads=[];asks=[];plans=[];execs=[]
                    page.add_init_script(hf_vad);page.on('pageerror',lambda e:errors.append(str(e)))
                    questions=['కార్యలో ఏ భాషలు మరియు డ్రాఫ్ట్ ఎగుమతి ఉన్నాయి?','ఈ ప్రశ్న అడగండి','Ask KARYA what is the weather in London?','ఈ ప్రశ్న అడగండి']
                    answer='కార్య తెలుగు, హిందీ, ఇంగ్లీష్‌లో డిజిటల్ డ్రాఫ్ట్ తయారు చేస్తుంది. చూసి ఆమోదించిన తర్వాత PDF తీసుకోండి.'
                    latest_readback={}
                    def dynamic_work_stt(r):
                        payload=r.request.post_data_json;uploads.append(payload)
                        if len(uploads)>len(questions):raise AssertionError('Unexpected dynamic work capture')
                        value=questions[len(uploads)-1]
                        data={'transcript':value,'language':'te-IN','reply_language':'te-IN','words':[]}
                        if payload.get('guide_readback'):
                            token='mock-work-readback-'+str(len(uploads))
                            latest_readback[token]=work_task_readback(value,'te-IN')
                            data.update(guide_readback_token=token,guide_readback_message=latest_readback[token])
                        r.fulfill(json=data)
                    def dynamic_work_speak(r):
                        token=r.request.post_data_json['token']
                        if token in latest_readback:r.fulfill(json={'audio':hf_audio,'mime':'audio/mpeg','text':latest_readback[token]})
                        else:r.continue_()
                    page.route(hf_base+'/api/voice/transcribe',dynamic_work_stt)
                    page.route(hf_base+'/api/voice/guide',lambda r:r.fulfill(json={'audio':hf_audio,'mime':'audio/mpeg'}))
                    page.route(hf_base+'/api/guide/speak',dynamic_work_speak)
                    page.route(hf_base+'/api/guide/ask',lambda r:(asks.append(r.request.post_data_json),r.continue_()))
                    page.route(hf_base+'/api/plan',lambda r:(plans.append(r.request),r.abort()))
                    page.route(hf_base+'/api/execute',lambda r:(execs.append(r.request),r.abort()))
                    with patch.dict(os.environ,{'SARVAM_API_KEY':'fake-voice-work','KARYA_MAX_CALLS_PER_DAY':'50','KARYA_MAX_VOICE_CALLS_PER_DAY':'12'}),patch('guide_ai.ask',return_value={'kind':'help','message':answer,'field':'none'}) as asked,patch('voice.synthesize',side_effect=lambda text,lang,key:{'audio':hf_audio,'mime':'audio/mpeg','text':text}) as spoken_answer:
                        page.goto(hf_base);reveal_legacy_guide_for_regression(page);page.locator('#introLang').select_option('te');page.locator('#guideToggle').click();expect(page.locator('#guideWork')).to_be_enabled()
                        page.locator('#guideWork').click();expect(page.locator('#guideAiAnswer')).to_have_text(answer,timeout=20000)
                        expect(page.locator('#guideAiProof')).to_be_visible()
                        hf_wait(page,'hfTracks.length>=3',20000)
                        assert asked.call_count==spoken_answer.call_count==1 and asks[0]['context']=='' and asks[0]['previous']==''
                        expect(page.locator('#guideWork')).to_have_attribute('aria-pressed','false',timeout=20000)
                        assert len(uploads)==4 and len(asks)==2 and asked.call_count==spoken_answer.call_count==1
                        assert asks[1]['context']=='' and asks[1]['previous']==answer
                        expect(page.locator('#guideAiProof')).to_be_hidden()
                        expect(page.locator('#intent')).to_be_hidden();expect(page.locator('#goal')).to_have_value('')
                        assert not plans and not execs and not errors,errors
                    page.close();print('PASS 390: explicit native scoped voice Q&A uses signed answer route, no task context, out-of-scope no model call',flush=True)


                    # Rejected local guide questions can recover once in the retired floating
                    # assistant, without a model call, language switch, or implicit task adoption.
                    from voice import guide_text
                    for language,say_language,confirm_question,faq_text,task_text,confirm_task in [
                        ('en-IN','English','ask this question','Give me some examples','Can you draft a slide on how KARYA works for my class of 20 students on Friday?','use these words as my task'),
                        ('te-IN','తెలుగు','ఈ ప్రశ్న అడగండి','ఉదాహరణలు చెప్పండి','శుక్రవారం నాలుగు విద్యార్థులకు presentation checklist తయారు చేయండి','ఇదే నా పని'),
                        ('hi-IN','हिंदी','यह सवाल पूछें','Give me some examples','शुक्रवार को चार छात्रों के लिए presentation checklist बनाएं','इन शब्दों को मेरा काम बनाएं')]:
                        page=legacy_companion_page(browser,viewport={'width':390,'height':844});uploads=[];speech=[];asks=[];plans=[];execs=[];errors=[];tokens={}
                        page.add_init_script(hf_vad);page.on('pageerror',lambda e:errors.append(str(e)))
                        turns=[say_language,'Ask KARYA what is the weather in London?',confirm_question,faq_text,task_text,confirm_task]
                        def scope_stt(r):
                            payload=r.request.post_data_json;uploads.append(payload)
                            assert len(uploads)<=len(turns),'Unexpected extra capture'
                            value=turns[len(uploads)-1]
                            data={'transcript':value,'language':language,'reply_language':language,'words':[]}
                            if payload.get('guide_readback'):
                                token='scope-readback-'+str(len(uploads))
                                tokens[token]=work_task_readback(value,language)
                                data.update(guide_readback_token=token,guide_readback_message=tokens[token],guide_readback_language=language)
                            r.fulfill(json=data)
                        page.route(hf_base+'/api/voice/transcribe',scope_stt)
                        page.route(hf_base+'/api/voice/guide',lambda r:(speech.append(r.request.post_data_json),r.fulfill(json={'audio':hf_audio,'mime':'audio/mpeg'})))
                        page.route(hf_base+'/api/guide/speak',lambda r:r.fulfill(json={'audio':hf_audio,'mime':'audio/mpeg','text':tokens[r.request.post_data_json['token']]}))
                        page.route(hf_base+'/api/guide/ask',lambda r:(asks.append(r.request.post_data_json),r.continue_()))
                        page.route(hf_base+'/api/plan',lambda r:(plans.append(r.request),r.abort()))
                        page.route(hf_base+'/api/execute',lambda r:(execs.append(r.request),r.abort()))
                        with patch.dict(os.environ,{'SARVAM_API_KEY':'fake-scoped-recovery','KARYA_MAX_CALLS_PER_DAY':'50','KARYA_MAX_VOICE_CALLS_PER_DAY':'20'}),patch('guide_ai.ask',side_effect=AssertionError('Unsupported must not use 105B')) as provider_ask:
                            page.goto(hf_base);page.locator('#aiVoiceToggle').click()
                            expect(page.locator('#voiceCompactAnswer')).to_have_text(guide_text('work_scope_retry',language),timeout=30000)
                            expect(page.locator('#goal')).to_have_value('')
                            expect(page.locator('#aiVoiceToggle')).to_have_attribute('aria-pressed','true')
                            expect(page.locator('#voiceCompactAnswer')).to_have_text(guide_text('examples',language),timeout=25000)
                            expect(page.locator('#goal')).to_have_value('',timeout=1000)
                            expected_task=task_text.replace('presentation','ప్రెజెంటేషన్').replace('checklist','చెక్‌లిస్ట్') if language=='te-IN' else task_text
                            expect(page.locator('#goal')).to_have_value(expected_task,timeout=30000)
                            page.evaluate('window.hfVadSilent=true')
                            assert len(uploads)==6 and len(asks)==1 and not plans and not execs and not errors,errors
                            assert all(x['language']==language for x in speech[1:]) and speech[0]['answer']=='work_language_offer'
                            provider_ask.assert_not_called()
                            page.locator('#aiVoiceToggle').click()
                            assert page.evaluate('hfTracks.every(t=>t.readyState==="ended")')
                        page.close();print('PASS legacy fixture: normal floating scope recovery and localized display '+language,flush=True)

                    # A caller may explicitly correct task-versus-question.
                    # Never adopt the discarded readback or invoke the planner/provider.
                    page=legacy_companion_page(browser,viewport={'width':390,'height':844});uploads=[];speech=[];actions=[];errors=[];tokens={}
                    page.add_init_script(hf_vad);page.on('pageerror',lambda e:errors.append(str(e)))
                    final_task='శుక్రవారం నాలుగు విద్యార్థులకు presentation checklist తయారు చేయండి'
                    seq=['తెలుగు','నా కాలేజ్ ప్రాజెక్ట్ కోసం ప్లాన్ తయారు చేయండి','ఈ ప్రశ్న అడగండి','అసలు నీ పని ఏంది?',final_task,'ఇదే నా పని']
                    def correction_stt(r):
                        body=r.request.post_data_json;uploads.append(body)
                        assert len(uploads)<=len(seq),'Unexpected extra capture'
                        value=seq[len(uploads)-1];d={'transcript':value,'language':'te-IN','reply_language':'te-IN','words':[]}
                        if body.get('guide_readback'):
                            token='correction-token-'+str(len(uploads));tokens[token]=work_task_readback(value,'te-IN')
                            d.update(guide_readback_token=token,guide_readback_message=tokens[token],guide_readback_language='te-IN')
                        r.fulfill(json=d)
                    page.route(hf_base+'/api/voice/transcribe',correction_stt)
                    page.route(hf_base+'/api/voice/guide',lambda r:(speech.append(r.request.post_data_json),r.fulfill(json={'audio':hf_audio,'mime':'audio/mpeg'})))
                    page.route(hf_base+'/api/guide/speak',lambda r:r.fulfill(json={'audio':hf_audio,'mime':'audio/mpeg','text':tokens[r.request.post_data_json['token']]}))
                    for path in ('guide/ask','plan','execute'):
                        page.route(hf_base+'/api/'+path,lambda r:(actions.append(r.request.url),r.abort()))
                    with patch.dict(os.environ,{'SARVAM_API_KEY':'fake-correction'}):
                        page.goto(hf_base);page.locator('#aiVoiceToggle').click()
                        expect(page.locator('#voiceCompactAnswer')).to_have_text(guide_text('work_scope_retry','te-IN'),timeout=30000)
                        expect(page.locator('#goal')).to_have_value('')
                        expect(page.locator('#voiceCompactAnswer')).to_have_text(guide_text('welcome','te-IN'),timeout=25000)
                        expect(page.locator('#goal')).to_have_value('')
                        expect(page.locator('#goal')).to_have_value(final_task.replace('presentation','ప్రెజెంటేషన్').replace('checklist','చెక్‌లిస్ట్'),timeout=30000)
                        page.evaluate('window.hfVadSilent=true')
                        assert len(uploads)==6 and not actions and not errors,errors
                        page.locator('#aiVoiceToggle').click()
                        assert page.evaluate('hfTracks.every(t=>t.readyState==="ended")')
                    page.close();print('PASS legacy fixture: opposite spoken confirmation clears proposed task; natural FAQ returns to actual reviewed task',flush=True)

                    # Recovery is strictly one locally rejected question; a model refusal
                    # or a Stop during its fixed recovery reply cannot re-arm the microphone.
                    for recovery_case in ['second_refusal','stop_recovery','model_refusal']:
                        page=legacy_companion_page(browser,viewport={'width':390,'height':844});uploads=[];asks=[];speech=[];errors=[];tokens={}
                        page.add_init_script(hf_vad);page.on('pageerror',lambda e:errors.append(str(e)))
                        turns=['English','Ask KARYA what is the weather in London?','ask this question','Ask KARYA what is the weather in London?','ask this question']
                        def bounded_stt(r):
                            payload=r.request.post_data_json;uploads.append(payload)
                            assert len(uploads)<=len(turns),'Unexpected recovery capture'
                            value=turns[len(uploads)-1]
                            data={'transcript':value,'language':'en-IN','reply_language':'en-IN','words':[]}
                            if payload.get('guide_readback'):
                                token='bounded-readback-'+str(len(uploads));tokens[token]=work_task_readback(value,'en-IN')
                                data.update(guide_readback_token=token,guide_readback_message=tokens[token],guide_readback_language='en-IN')
                            r.fulfill(json=data)
                        def bounded_ask(r):
                            asks.append(r.request.post_data_json)
                            if recovery_case=='model_refusal':
                                r.fulfill(json={'kind':'unsupported','message':'I can help with KARYA only.','field':'none','token':None,'model_used':True})
                            else:r.continue_()
                        page.route(hf_base+'/api/voice/transcribe',bounded_stt)
                        page.route(hf_base+'/api/voice/guide',lambda r:(speech.append(r.request.post_data_json),r.fulfill(json={'audio':hf_audio,'mime':'audio/mpeg'})))
                        page.route(hf_base+'/api/guide/speak',lambda r:r.fulfill(json={'audio':hf_audio,'mime':'audio/mpeg','text':tokens[r.request.post_data_json['token']]}))
                        page.route(hf_base+'/api/guide/ask',bounded_ask)
                        with patch.dict(os.environ,{'SARVAM_API_KEY':'fake-scoped-recovery','KARYA_MAX_CALLS_PER_DAY':'50','KARYA_MAX_VOICE_CALLS_PER_DAY':'20'}),patch('guide_ai.ask',side_effect=AssertionError('No real model call')) as provider_ask:
                            page.goto(hf_base);page.locator('#aiVoiceToggle').click()
                            if recovery_case=='stop_recovery':
                                expect(page.locator('#voiceCompactAnswer')).to_have_text(guide_text('work_scope_retry','en-IN'),timeout=30000)
                                page.locator('#aiVoiceToggle').click()
                            else:
                                expect(page.locator('#aiVoiceToggle')).to_have_attribute('aria-pressed','false',timeout=45000)
                            expect(page.locator('#goal')).to_have_value('')
                            expect(page.locator('#aiVoiceToggle')).to_have_attribute('aria-pressed','false')
                            hf_wait(page,'hfTracks.every(t=>t.readyState==="ended")',20000)
                            assert len(asks)==(2 if recovery_case=='second_refusal' else 1),asks
                            assert len(uploads)==(5 if recovery_case=='second_refusal' else 3),uploads
                            assert not errors,errors
                            provider_ask.assert_not_called()
                        page.close();print('PASS legacy fixture: normal floating scope recovery boundary '+recovery_case,flush=True)

                    # Normal floating high-risk recovery may repeat the prompt,
                    # but never accepts a negated or vague second confirmation.
                    page=legacy_companion_page(browser,viewport={'width':390,'height':844});errors=[];uploads=[];execs=[];reads=[];speech=[]
                    page.add_init_script(hf_vad);page.on('pageerror',lambda e:errors.append(str(e)))
                    approve_words=['English','approve and save option one','do not save option one']
                    def normal_approve_stt(r):
                        uploads.append(r.request.post_data_json)
                        assert len(uploads)<=len(approve_words)
                        r.fulfill(json={'transcript':approve_words[len(uploads)-1],'language':'en-IN','reply_language':'en-IN','words':[]})
                    page.route(hf_base+'/api/voice/transcribe',normal_approve_stt)
                    page.route(hf_base+'/api/voice/guide',lambda r:(speech.append(r.request.post_data_json),r.fulfill(json={'audio':hf_audio,'mime':'audio/mpeg'})))
                    page.route(hf_base+'/api/voice/speak',work_read)
                    page.route(hf_base+'/api/execute',lambda r:(execs.append(r.request.post_data_json),r.abort()))
                    with patch.dict(os.environ,{'SARVAM_API_KEY':'fake-recovery'}),patch('server.sarvam.plan',side_effect=AssertionError('No live model request')):
                        page.goto(hf_base);page.locator('.hero-cta').click();page.locator('#goal').fill(task)
                        page.evaluate("document.querySelector('#mode').value='demo';document.querySelector('#mode').dispatchEvent(new Event('change'))")
                        page.locator('#typedConfirmed').check();page.locator('#plan').click();page.locator('#cards .option').first.click()
                        expect(page.locator('#preview')).to_be_visible();page.locator('#aiVoiceToggle').click()
                        expect(page.locator('#aiVoiceToggle')).to_have_attribute('aria-pressed','false',timeout=25000)
                        assert len(uploads)==3 and [x['answer'] for x in speech]==['work_language_offer'] and not execs and not errors
                        assert page.evaluate('hfTracks.every(t=>t.readyState==="ended")')
                        expect(page.locator('#outcome')).to_be_hidden()
                        expect(page.locator('#goal')).to_have_value(task)
                        approve_words[:]=['English','approve and save option one','Prepare a new trip checklist','yes'];uploads.clear();speech.clear()
                        page.locator('#aiVoiceToggle').click()
                        expect(page.locator('#aiVoiceToggle')).to_have_attribute('aria-pressed','false',timeout=25000)
                        assert len(uploads)==4 and [x['answer'] for x in speech]==['work_recover_confirm'] and not execs and not errors
                        expect(page.locator('#goal')).to_have_value(task)
                        approve_words[:]=['తెలుగు','సరే, అది కాసేపు ఆపు. Friday interview కోసం ఇంకో checklist కావాలి.'];uploads.clear();speech.clear()
                        page.locator('#aiVoiceToggle').click()
                        expect(page.locator('#aiVoiceToggle')).to_have_attribute('aria-pressed','false',timeout=18000)
                        assert len(uploads)==2 and not execs and not errors
                        expect(page.locator('#goal')).to_have_value(task);expect(page.locator('#preview')).to_be_visible()
                    page.close();print('PASS legacy fixture 390: negated approval and unrelated new task never save or replace prior task; explicit restart pauses safely',flush=True)

                    # Accelerate only the existing 180-second session wall
                    # timer, not speech timing. Late welcome cannot re-arm.
                    page=legacy_companion_page(browser,viewport={'width':320,'height':500});held=[];uploads=[];errors=[]
                    page.add_init_script(hf_vad+";const origTimeout=window.setTimeout;window.setTimeout=(f,ms,...args)=>origTimeout(f,ms===180000?1500:ms,...args);")
                    page.on('pageerror',lambda e:errors.append(str(e)))
                    page.route(hf_base+'/api/voice/guide',lambda r:held.append(r))
                    page.route(hf_base+'/api/voice/transcribe',lambda r:(uploads.append(r.request),r.abort()))
                    with patch.dict(os.environ,{'SARVAM_API_KEY':'fake-recovery'}):
                        page.goto(hf_base);page.locator('#aiVoiceToggle').click()
                        expect(page.locator('#aiVoiceToggle')).to_have_attribute('aria-pressed','false',timeout=5000)
                        assert len(held)==1 and not uploads
                        held.pop().fulfill(json={'audio':hf_audio,'mime':'audio/mpeg'})
                        page.wait_for_timeout(1500)
                        assert page.evaluate('hfTracks.length===1&&hfTracks.every(t=>t.readyState==="ended")') and not uploads and not errors
                    page.close();print('PASS legacy fixture 320: existing hard wall timer cancels pending welcome; late result never reopens mic',flush=True)

                    # Localized exact formulas and stale route lock: no save
                    # when a vague second phrase or changed selection follows approval.
                    for w,h,lang,spoken in [(320,500,'te',['రెండో ఎంపిక ఆమోదించి సేవ్ చేయండి','yes']),(1366,900,'hi',['दूसरा विकल्प मंज़ूर करके सहेजें','दूसरा विकल्प सहेजने की पुष्टि करें'])]:
                        page=browser.new_page(viewport={'width':w,'height':h});errors=[];uploads=[];execs=[];reads=[]
                        page.add_init_script(hf_vad);page.on('pageerror',lambda e:errors.append(str(e)))
                        def localized_stt(r):
                            uploads.append(r.request.post_data_json)
                            r.fulfill(json={'transcript':spoken[min(len(uploads)-1,len(spoken)-1)],'language':{'te':'te-IN','hi':'hi-IN'}[lang],'reply_language':{'te':'te-IN','hi':'hi-IN'}[lang],'words':[]})
                        page.route(hf_base+'/api/voice/transcribe',localized_stt)
                        page.route(hf_base+'/api/voice/guide',lambda r:r.fulfill(json={'audio':hf_audio,'mime':'audio/mpeg'}))
                        page.route(hf_base+'/api/voice/speak',work_read)
                        page.route(hf_base+'/api/execute',lambda r:(execs.append(r.request.post_data_json),r.abort()))
                        with patch.dict(os.environ,{'SARVAM_API_KEY':'fake-voice-work'}),patch('server.sarvam.plan',side_effect=AssertionError('No live model request')),patch('server.sarvam.critique',side_effect=AssertionError('No Prism request')):
                            page.goto(hf_base);reveal_legacy_guide_for_regression(page);page.locator('#introLang').select_option(lang);page.locator('#guideToggle').click()
                            expect(page.locator('#guideWork')).to_be_enabled()
                            page.locator('#guideTypeTask').click();page.locator('#goal').fill(task)
                            page.evaluate("document.querySelector('#mode').value='demo';document.querySelector('#mode').dispatchEvent(new Event('change'))")
                            page.locator('#typedConfirmed').check();page.locator('#plan').click()
                            page.locator('#cards .option').nth(1).click();expect(page.locator('#preview')).to_be_visible()
                            page.locator('#guideWork').click();hf_wait(page,"hfTracks.length>=2",20000)
                            assert not execs
                            if lang=='hi':
                                # Change the actual selected route after first exact
                                # command, before its second transcript is accepted.
                                page.locator('#cards .option').first.click()
                            expect(page.locator('#guideWork')).to_have_attribute('aria-pressed','false',timeout=10000)
                            assert len(uploads)==2 and not execs
                            assert page.evaluate('hfTracks.every(t=>t.readyState==="ended")')
                            assert not errors,errors
                            # Now restart deliberately on the same route and use
                            # the exact distinct native commands, actual save.
                            page.locator('#cards .option').nth(1).click()
                            spoken[1]='రెండో ఎంపిక సేవ్ చేయడం నిర్ధారించండి' if lang=='te' else 'दूसरा विकल्प सहेजने की पुष्टि करें'
                            uploads.clear();execs.clear()
                            page.unroute(hf_base+'/api/execute')
                            page.route(hf_base+'/api/execute',lambda r:(execs.append(r.request.post_data_json),r.continue_()))
                            page.locator('#guideWork').click()
                            expect(page.locator('#outcome')).to_be_visible(timeout=20000)
                            page.evaluate('window.hfVadSilent=true');page.locator('#guideWork').click()
                            expect(page.locator('#guideWork')).to_have_attribute('aria-pressed','false')
                            page.wait_for_timeout(1200)
                            assert len(uploads)==2 and len(execs)==1
                            saved=hf_server.store.get_run(execs[0]['run'])
                            assert saved['valid_chain'] and saved['receipt'] and execs[0]['action']==saved['options'][1]['id']
                            assert page.evaluate('hfTracks.every(t=>t.readyState==="ended")') and not errors,errors
                        page.close();print(f'PASS {w}: native exact approval saves selected route once; vague/stale second confirmation never saves',flush=True)
                    # Missing-context approval must be explicit in both distinct
                    # spoken commands and must pass the existing actual checkbox
                    # and server audit gate. Ordinary approval is not enough.
                    from engine import demo_candidates
                    page=browser.new_page(viewport={'width':390,'height':844});errors=[];uploads=[];execs=[];reads=[];utterances=[]
                    page.add_init_script(hf_vad);page.on('pageerror',lambda e:errors.append(str(e)))
                    page.route(hf_base+'/api/voice/guide',lambda r:r.fulfill(json={'audio':hf_audio,'mime':'audio/mpeg'}))
                    page.route(hf_base+'/api/voice/speak',work_read)
                    def uncertain_stt(r):
                        uploads.append(r.request.post_data_json)
                        if len(uploads)>len(utterances):raise AssertionError('Unexpected uncertain voice capture')
                        r.fulfill(json={'transcript':utterances[len(uploads)-1],'language':'en-IN','reply_language':'en-IN','words':[]})
                    page.route(hf_base+'/api/voice/transcribe',uncertain_stt)
                    page.route(hf_base+'/api/execute',lambda r:(execs.append(r.request.post_data_json),r.continue_()))
                    def uncertain_critique(goal,actions,key):
                        return {o.id:{'goal_fit':.8,'needs_context':.8 if o.id=='0' else .2} for o in actions}
                    with patch.dict(os.environ,{'SARVAM_API_KEY':'fake-voice-work','KARYA_MAX_CALLS_PER_DAY':'50'}),patch('server.sarvam.plan',side_effect=lambda goal,key:demo_candidates(goal)),patch('server.sarvam.critique',side_effect=uncertain_critique):
                        page.goto(hf_base);reveal_legacy_guide_for_regression(page);page.locator('#guideToggle').click();expect(page.locator('#guideWork')).to_be_enabled()
                        page.locator('#guideTypeTask').click();page.locator('#goal').fill('Prepare a realistic fictional study agenda for an exam whose date is unknown.')
                        page.evaluate("document.querySelector('#mode').value='prism';document.querySelector('#mode').dispatchEvent(new Event('change'))")
                        page.locator('#typedConfirmed').check()
                        with page.expect_response(lambda r:r.url.endswith('/api/plan')) as planned:page.locator('#plan').click()
                        run=planned.value.json();index=next(i for i,o in enumerate(run['options']) if o['id']=='0')
                        option_word='one' if index==0 else 'two'
                        page.locator('#cards .option').nth(index).click();expect(page.locator('#contextAcknowledgement')).to_be_visible()
                        expect(page.locator('#contextAcknowledged')).not_to_be_checked();expect(page.locator('#execute')).to_be_disabled()
                        utterances.extend(['approve and save option '+option_word,'acknowledge missing context and approve and save option '+option_word,'confirm incomplete draft save option '+option_word])
                        page.locator('#guideWork').click()
                        expect(page.locator('#guideWork')).to_have_attribute('aria-pressed','false',timeout=20000)
                        assert len(uploads)==1 and not execs
                        expect(page.locator('#contextAcknowledged')).not_to_be_checked()
                        page.locator('#guideWork').click()
                        expect(page.locator('#outcome')).to_be_visible(timeout=20000)
                        # A verified result now offers another explicit spoken
                        # export turn; stop this uncertainty-only scenario here.
                        page.evaluate('window.hfVadSilent=true')
                        page.locator('#guideWork').click()
                        expect(page.locator('#guideWork')).to_have_attribute('aria-pressed','false')
                        assert len(uploads)==3 and len(execs)==1 and execs[0]['context_acknowledged'] is True
                        saved=hf_server.store.get_run(execs[0]['run'])
                        assert saved['valid_chain'] and saved['events'][1]['meta']['context_acknowledged'] is True
                        expect(page.locator('#receipt .warning')).to_be_visible()
                        page.wait_for_timeout(1800)
                        assert len(uploads)==3 and len(execs)==1 and page.evaluate('hfTracks.every(t=>t.readyState==="ended")')
                        assert not errors,errors
                    page.close();print('PASS 390: exact spoken missing-context acknowledgment, real server receipt warning, ordinary approval rejected',flush=True)

                finally:
                    hf_server.shutdown();hf_server.server_close();hf_thread.join()
            browser.close()
    finally:server.shutdown();server.server_close();t.join()
