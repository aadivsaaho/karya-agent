"""No-credit UI-language continuity through the user's complete guided workflow."""
import os, tempfile, threading, re, json
from pathlib import Path
from engine import validate_candidates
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
                    page.locator('#introLang').select_option(lang);page.locator('[data-intro-script="'+script+'"]').click()
                    if page.locator('#intent').is_visible():page.locator('#backToWelcome').click()
                    expect(page.locator('#exampleHeading')).to_be_visible()
                    page.locator('#exampleNext').click();expect(page.locator('#exampleCounter')).to_contain_text('2 / 5');page.locator('#examplePrev').click();expect(page.locator('#exampleCounter')).to_contain_text('1 / 5')
                    sample=page.locator('#exampleCard span').inner_text()
                    page.locator('#exampleCard').click()
                    expect(page.locator('#goal')).to_have_value(sample)
                    expect(page.locator('#intent .output-language')).to_be_hidden()
                    expect(page.locator('[data-output-lang=auto]')).to_have_attribute('aria-pressed','true')
                    assert len(sample)>70
                    expect(page.locator('#typeTask')).to_have_text(needle)
                    expect(page.locator('#typeTask')).not_to_have_text('Type your task')
                    expect(page.locator('#backToWelcome')).to_be_visible()
                    box=page.locator('#flowNav').bounding_box()
                    assert box['x']+box['width']>width-32 and box['y']+box['height']>height-32
                    page.evaluate("document.querySelector('main').scrollTo(0,document.querySelector('main').scrollHeight)")
                    page.wait_for_timeout(100)
                    assert page.locator('#flowNav').bounding_box()==box
                    page.evaluate("document.querySelector('main').scrollTo(0,0)")
                    expect(page.locator('#backToWelcome')).to_have_text(needle)
                    page.locator('#goal').fill('Preserve this task on return')
                    original_url=page.url
                    page.locator('#backToWelcome').click()
                    expect(page.locator('.hero')).to_be_visible()
                    expect(page.locator('#intent')).to_be_hidden()
                    assert page.url==original_url
                    expect(page.locator('#introLang')).to_have_value(lang)
                    expect(page.locator('#introScript')).to_have_value(script)
                    if lang=='te' and script=='roman':
                        expect(page.locator('#introCopy')).to_contain_text('vaida')
                        expect(page.locator('#introCopy')).not_to_contain_text('vadida')
                    page.locator('.hero-cta').click()
                    expect(page.locator('#goal')).to_have_value('Preserve this task on return')
                    expect(page.locator('#backToWelcome')).to_have_text(needle)
                    # A UI attribute added asynchronously after language selection
                    # must localize just like visible application-owned text.
                    page.locator('#goal').evaluate("(el)=>el.setAttribute('placeholder','I keep putting off… I need…')")
                    expect(page.locator('#goal')).not_to_have_attribute('placeholder','I keep putting off… I need…')
                    for switch_lang,switch_script in [('en','roman'),('te','native'),('hi','native'),('te','roman'),('en','roman')]:
                        page.locator('#introLang').select_option(switch_lang)
                        if switch_lang!='en':page.locator('[data-intro-script="'+switch_script+'"]').click()
                        expect(page.locator('html')).to_have_attribute('lang',switch_lang)
                        expected=page.evaluate("KaryaLocale.translated('Type your task')")
                        expect(page.locator('#typeTask')).to_have_text(expected)
                        expect(page.locator('#goal')).to_have_value('Preserve this task on return')
                    page.locator('#introLang').select_option('en')
                    expect(page.locator('#backToWelcome')).to_have_text('← Back')
                    page.locator('#introLang').select_option(lang)
                    page.locator('[data-intro-script="'+script+'"]').click()
                    page.locator('#goal').fill('I need a college project tomorrow')
                    expect(page.locator('#smartContext')).to_be_visible();expect(page.locator('#smartContextQuestions li')).to_have_count(2)
                    expect(page.locator('#smartContextQuestions li').first).to_have_text(needle)
                    expect(page.locator('#smartContextQuestions li').first).not_to_have_text('Which subject or project topic?')
                    expect(page.locator('#strategy')).to_be_hidden()
                    explicit_unknown='నేను BSc కంప్యూటర్ సైన్స్ మొదటి సంవత్సరం విద్యార్థిని. డిసెంబర్ 29 ఉదయం 10 గంటలకు 4 మంది గ్రూపుతో కాలేజీలో AI ప్రాజెక్ట్ సమర్పించాలి. 6 స్లైడ్ల ప్రెజెంటేషన్ రూపురేఖలు, ప్రతి సభ్యుని బాధ్యతలు, చెక్‌లిస్ట్ కావాలి. అంశం ఇంకా నిర్ణయించలేదు.'
                    page.locator('#goal').fill(explicit_unknown);expect(page.locator('#smartContext')).to_be_hidden();expect(page.locator('#goal')).to_have_value(explicit_unknown)
                    goal='Create a polite email to my teacher asking for an extension. No reason confirmed.'
                    page.locator('#goal').fill(goal)
                    expect(page.locator('#smartContext')).to_be_hidden()
                    page.locator('#typedConfirmed').check();page.locator('#plan').click()
                    expect(page.locator('#strategy')).to_be_visible();expect(page.locator('#strategy h2')).to_have_text(needle)
                    expect(page.locator('.route-label').first).not_to_contain_text('RECOMMENDED DRAFT')
                    page.locator('#cards .is-recommended').click()
                    expect(page.locator('#approval')).to_be_visible();expect(page.locator('#execute')).to_have_text(needle)
                    expect(page.locator('#caveat')).not_to_contain_text('This creates a local file only.')
                    expect(page.locator('.guided-nav')).not_to_have_attribute('aria-label','Your progress')
                    expect(page.locator('#goal')).not_to_have_attribute('placeholder','I keep putting off… I need…')
                    before=page.locator('#preview').inner_text()
                    page.locator('#introLang').select_option('en');expect(page.locator('#execute')).to_contain_text('Approve & save result')
                    expect(page.locator('#caveat')).to_contain_text('This creates a local file only.')
                    expect(page.locator('.guided-nav')).to_have_attribute('aria-label','Your progress')
                    expect(page.locator('#goal')).to_have_value(goal);assert page.locator('#preview').inner_text()==before
                    page.locator('#introLang').select_option(lang);page.locator('[data-intro-script="'+script+'"]').click()
                    expect(page.locator('#execute')).to_have_text(needle);page.locator('#execute').click()
                    expect(page.locator('#outcome')).to_be_visible();expect(page.locator('#outcome h2')).to_have_text(needle)
                    expect(page.locator('#newTask')).not_to_have_text('Start another task')
                    saved_document=page.locator('#receipt .final-document').inner_text()
                    chosen_output=page.locator('#outputLang').input_value()
                    page.locator('#introLang').select_option('en')
                    page.locator('#introLang').select_option(lang)
                    expect(page.locator('#introScript')).to_have_value(script)
                    assert page.locator('#receipt .final-document').inner_text()==saved_document
                    assert page.locator('#outputLang').input_value()==chosen_output
                    page.locator('#coachBlocker').select_option('information')
                    expect(page.locator('#coachRecovery')).to_be_visible();expect(page.locator('#coachRecovery')).to_have_text(needle)
                    expect(page.locator('#coachRecovery')).not_to_contain_text('Identify one missing fact')
                    page.locator('#newTask').click()
                    expect(page.locator('#typeTask')).to_have_text(needle)
                    page.locator('#introLang').select_option('en');expect(page.locator('#typeTask')).to_have_text('Type your task')
                    assert not errors,errors
                    print(f'PASS {width} {lang}/{script}: intro, task, choose, review, result and English restore; content preserved',flush=True)
                page.locator('#introLang').select_option('te');page.locator('[data-intro-script="'+'native'+'"]').click();page.reload();expect(page.locator('#introLang')).to_have_value('te');expect(page.locator('#introScript')).to_have_value('native')
                page.close()
                # Replay genuine synthetic English specialist output through
                # the actual review/save/download UI with no provider requests.
                fixture=json.loads((Path(__file__).parent.parent/'tests/fixtures/specialist_en_dec27.json').read_text())
                base_row=fixture['outputs'][0]
                danger="\n\n**Safe markup**: <img src=x onerror=alert(1)> https://evil.example/unsafe"
                row1={**base_row,'content':base_row['content']+danger,'p':.9,'benefit':.9,'minutes':2,'risk':.1}
                row2={**fixture['outputs'][1],'p':.5,'benefit':.5,'minutes':5,'risk':.2}
                with patch('server.demo_candidates',return_value=validate_candidates({'candidates':[row1,row2]})):
                    page=browser.new_page(viewport={'width':width,'height':height},accept_downloads=True)
                    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
                    page.goto(base);page.locator('.hero-cta').click();page.locator('#goal').fill(fixture['goal']);page.locator('#typedConfirmed').check();page.locator('#plan').click()
                    page.locator('#cards .is-recommended').click()
                    expect(page.locator('#preview table')).to_be_visible()
                    expect(page.locator('#preview table thead th')).to_have_count(3)
                    # Standard Markdown without outer pipes must render as the actual table.
                    parsed=page.evaluate("""()=>{const root=document.createElement('article');renderDocument(root,'Item | Quote\\n--- | ---\\nChair | Unknown');const t=root.querySelector('table');return [t?.rows.length,t?.rows[1].cells.length,t?.rows[1].cells[1].textContent]}""")
                    assert parsed==[2,2,'Unknown'], parsed
                    expect(page.locator('#preview table tbody tr')).to_have_count(8)
                    expect(page.locator('#preview strong').first).to_have_text('Context:')
                    expect(page.locator('#preview')).to_contain_text('<img src=x onerror=alert(1)>')
                    expect(page.locator('#preview img')).to_have_count(0)
                    expect(page.locator('#preview a[href*="evil.example"]')).to_have_count(0)
                    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), 'table created page overflow'
                    page.locator('#execute').click();expect(page.locator('#outcome')).to_be_visible()
                    expect(page.locator('.final-document table')).to_be_visible()
                    pdf=page.get_by_role('button',name='Save as PDF',exact=True)
                    formatted=page.get_by_role('button',name='Download formatted document',exact=True)
                    printer=page.get_by_role('button',name='Save as Print PDF',exact=True)
                    expect(pdf).to_be_visible();expect(formatted).to_be_visible();expect(printer).to_be_visible()
                    expect(page.get_by_role('link',name='Download text ↓')).to_have_count(0)
                    expect(page.locator('#receipt .success button')).to_have_count(4)
                    assert formatted.bounding_box()['y'] < pdf.bounding_box()['y']
                    page.evaluate("window.print=()=>window.__karyaPrintCalled=true")
                    printer.click()
                    assert page.evaluate("window.__karyaPrintCalled===true")
                    page.emulate_media(media='print')
                    assert page.locator('#receipt .final-document').evaluate("(el)=>getComputedStyle(el,'::before').content")=='"KARYA"'
                    page.emulate_media(media='screen')
                    with page.expect_download() as pdf_download:pdf.click()
                    pdf_bytes=Path(pdf_download.value.path()).read_bytes()
                    assert pdf_download.value.suggested_filename=='karya-draft.pdf'
                    assert pdf_bytes.startswith(b'%PDF-1.4') and pdf_bytes.endswith(b'%%EOF\n')
                    actual_action=base_row['content'].rsplit('First action: ',1)[1]
                    for blocker in ('time','information','overwhelm','resources','other'):
                        page.locator('#coachBlocker').select_option(blocker)
                        original=page.locator('#coachRecovery').inner_text()
                        assert actual_action in original
                        for lang,script,needle in [('te','native',re.compile('[\u0c00-\u0c7f]')),('hi','native',re.compile('[\u0900-\u097f]')),('te','roman',re.compile('^[^\u0c00-\u0c7f\u0900-\u097f]+$')),('hi','roman',re.compile('^[^\u0c00-\u0c7f\u0900-\u097f]+$'))]:
                            page.locator('#introLang').select_option(lang);page.locator('[data-intro-script="'+script+'"]').click()
                            expect(page.locator('#coachRecovery')).to_have_text(needle)
                            expect(page.locator('#coachRecovery')).not_to_have_text(original)
                            expect(page.locator('#coachRecovery')).to_contain_text(actual_action)
                        page.locator('#introLang').select_option('en');expect(page.locator('#coachRecovery')).to_have_text(original)
                    print(f'PASS {width} five blocker templates in all four locale/script choices; quoted action remains unchanged',flush=True)
                    # The immutable source remains verified (UI exposes Copy/HTML/PDF, not raw download).
                    source=page.evaluate("run.receipt.download")
                    assert page.request.get(base+source).body()==row1['content'].encode()
                    with page.expect_download() as styled:page.get_by_role('button',name='Download formatted document').click()
                    html=Path(styled.value.path()).read_text()
                    assert '<table class="document-table">' in html and '<strong>Context:</strong>' in html
                    assert '&lt;img src=x onerror=alert(1)&gt;' in html and '<img src=x' not in html
                    assert not errors,errors
                    page.close()
                    print(f'PASS {width} formatted comparison preview, saved bytes, styled export and hostile markup escaping',flush=True)
            # Accurate wording depends on deployment status, not a fixed local cap.
            states=[
                (None,'Live voice is unavailable here. You can still type your task.',False),
                ('private','Voice transcription and replies count toward both local daily API and speech limits. Script conversion uses the daily API limit.',True),
                ('public','Public voice calls and paid script conversion use the shared credit budget, not individual allowances.',True),
            ]
            for state,wording,available in states:
                page=browser.new_page(viewport={'width':390,'height':844})
                provider_requests=[]
                page.on('request',lambda r:provider_requests.append(r.url) if r.method=='POST' else None)
                if state=='public':
                    # Controlled limited-host status; no provider credentials or requests.
                    page.route(base+'/api/status',lambda r:r.fulfill(json={'public_demo':True,'limited_live':True,'live_available':True,'voice_available':True,'transliteration_available':True,'remaining':{'saaras':300,'105b':300,'prism':300,'bulbul':200,'translit':100,'research':2},'max_options':4}))
                with patch.dict(os.environ,{'SARVAM_API_KEY':'synthetic-test-key' if state=='private' else ''}):
                    page.goto(base+'/?advanced=1')
                    expect(page.locator('#voiceQuotaPolicy')).to_have_text(wording)
                    if available:expect(page.locator('#autoSpeak')).to_be_enabled()
                    else:expect(page.locator('#autoSpeak')).to_be_disabled()
                page.locator('.hero-cta').click()
                expect(page.locator('#voiceQuotaPolicy')).to_be_visible()
                for lang,script,needle in [('te','native',re.compile('[\\u0c00-\\u0c7f]')),('hi','native',re.compile('[\\u0900-\\u097f]')),('te','roman',re.compile('^[^\\u0c00-\\u0c7f\\u0900-\\u097f]+$')),('hi','roman',re.compile('^[^\\u0c00-\\u0c7f\\u0900-\\u097f]+$'))]:
                    page.locator('#introLang').select_option(lang);page.locator('[data-intro-script="'+script+'"]').click()
                    expected=page.evaluate('(s)=>KaryaLocale.translated(s)',wording)
                    expect(page.locator('#voiceQuotaPolicy')).to_have_text(expected);expect(page.locator('#voiceQuotaPolicy')).to_have_text(needle)
                    assert expected!=wording
                    expect(page.locator('#speakReply')).to_have_text(needle)
                    expect(page.locator('#speakReply')).not_to_have_text('Speak current result (1 call)')
                page.locator('#introLang').select_option('en')
                expect(page.locator('#voiceQuotaPolicy')).to_have_text(wording)
                assert not provider_requests,provider_requests
                page.close()
                print('PASS voice quota wording',state,'English, native/Roman Telugu and Hindi; zero API requests',flush=True)
            browser.close()
    finally:server.shutdown(); server.server_close()
