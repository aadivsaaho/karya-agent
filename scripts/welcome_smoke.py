import tempfile,threading,os,re,json,base64
from engine import validate_candidates
from pathlib import Path
from unittest.mock import patch
from playwright.sync_api import sync_playwright,expect
from server import make_server
with tempfile.TemporaryDirectory() as r, patch.dict(os.environ,{'SARVAM_API_KEY':''}):
 srv=make_server(0,r);threading.Thread(target=srv.serve_forever,daemon=True).start();base='http://127.0.0.1:'+str(srv.server_address[1])
 try:
  with sync_playwright() as p:
   b=p.chromium.launch(headless=True,executable_path=os.getenv('KARYA_BROWSER_EXECUTABLE'))
   for w,h in ((320,500),(390,844),(1366,900)):
    page=b.new_page(viewport={'width':w,'height':h},has_touch=True,accept_downloads=True)
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    def html(route):
     response=route.fetch();route.fulfill(response=response,body=response.text().replace('<option value="prism">','<option value="prism" selected>'))
    page.route(base+'/',html)
    page.route(base+'/api/status',lambda r:r.fulfill(json={'live_available':True,'voice_available':False,'transliteration_available':True,'limited_live':False,'max_options':4}))
    requests=[]
    page.route(base+'/api/plan',lambda r:(requests.append(r.request.post_data_json),r.fulfill(status=502,json={'error':'Controlled UI test; no provider request'})))
    page.goto(base);expect(page.locator('#exampleCard')).to_be_visible();expect(page.locator('#exampleCounter')).to_have_text('Example 1 / 5')
    native=page.locator('[data-intro-script=native]');roman=page.locator('[data-intro-script=roman]')
    expected_script=page.locator('#introScript')
    # Fresh English uses English letters; other languages start in their own writing.
    expect(native).to_be_disabled();expect(roman).to_be_disabled();expect(roman).to_have_attribute('aria-pressed','true')
    for lang,pattern in [('te',re.compile('[\\u0c00-\\u0c7f]')),('hi',re.compile('[\\u0900-\\u097f]'))]:
     page.locator('#introLang').select_option(lang);expect(expected_script).to_have_value('native')
     expect(native).to_be_enabled();expect(native).to_have_attribute('aria-pressed','true');expect(page.locator('#introCopy')).to_have_text(pattern);expect(page.locator('#exampleCard span')).to_have_text(pattern)
     lang_box=page.locator('#introLang').bounding_box();script_box=page.locator('.intro-script-choices').bounding_box();head_box=page.locator('header').bounding_box();brand_box=page.locator('.brand').bounding_box()
     assert lang_box['y']+lang_box['height']<=script_box['y'] and abs(lang_box['x']-script_box['x'])<=1
     assert script_box['y']+script_box['height']<=head_box['y']+head_box['height'] and lang_box['x']>=brand_box['x']+brand_box['width']
     assert script_box['x']+script_box['width']<=w and page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
     roman.click();expect(expected_script).to_have_value('roman');expect(page.locator('#introLang')).to_have_value(lang);expect(roman).to_have_attribute('aria-pressed','true')
     expect(page.locator('#introCopy')).not_to_have_text(pattern);expect(page.locator('#exampleCard span')).not_to_have_text(pattern)
    page.locator('#introLang').select_option('en');expect(roman).to_be_disabled()
    page.locator('#introLang').select_option('te');expect(expected_script).to_have_value('roman');native.click()
    page.locator('#introLang').select_option('hi');expect(expected_script).to_have_value('roman')
    page.reload();expect(page.locator('#introLang')).to_have_value('hi');expect(expected_script).to_have_value('roman')
    page.locator('#introLang').select_option('te');expect(expected_script).to_have_value('native')
    page.locator('#introLang').select_option('en');expect(expected_script).to_have_value('roman')
    assert not requests,requests
    assert page.locator('#aboutKaryaTitle').bounding_box()['y']<page.locator('#exampleCard').bounding_box()['y']
    page.locator('#aboutKaryaTitle').click();expect(page.locator('#aboutKaryaIntro')).to_be_visible();page.locator('#aboutKaryaTitle').click()
    seen=[]
    for i in range(5):
     seen.append(page.locator('#exampleCard strong').inner_text());expect(page.locator('#exampleCounter')).to_contain_text(f'{i+1} / 5');page.locator('#exampleMore').click()
    assert len(set(seen))==5,seen
    page.locator('#exampleNext').click();expect(page.locator('#exampleCounter')).to_contain_text('2 / 5')
    page.locator('#examplePrev').click();expect(page.locator('#exampleCounter')).to_contain_text('1 / 5')
    page.locator('#exampleCard').evaluate("""el=>{el.dispatchEvent(new TouchEvent('touchstart',{changedTouches:[new Touch({identifier:1,target:el,clientX:220,clientY:100})]}));el.dispatchEvent(new TouchEvent('touchend',{changedTouches:[new Touch({identifier:1,target:el,clientX:110,clientY:100})]}))}""")
    expect(page.locator('#exampleCounter')).to_contain_text('2 / 5')
    page.wait_for_timeout(450)
    page.locator('#examplePrev').click();page.locator('#introLang').select_option('te');page.locator('[data-intro-script="'+'native'+'"]').click()
    sample=page.locator('#exampleCard span').inner_text();assert re.search('[\u0c00-\u0c7f]',sample)
    page.locator('#exampleCard').click();expect(page.locator('#goal')).to_have_value(sample)
    expect(page.locator('#intent .kicker').filter(has_text='01 / INTENT')).to_have_count(0)
    expect(page.locator('#goalEditor label[for=goal] .visually-hidden')).to_have_css('width','1px')
    page.locator('#taskHelp summary').click();expect(page.locator('#scopeNote')).to_be_visible();assert len(page.locator('#scopeNote').inner_text())>140
    page.locator('#taskHelp summary').click();page.locator('#introLang').select_option('en')
    expect(page.locator('#intent .output-language')).to_be_hidden();expect(page.locator('#typedReview')).to_be_visible();expect(page.locator('#plan')).to_be_disabled();expect(page.locator('#outputLang')).to_have_value('auto')
    page.locator('#goal').focus();page.locator('#goal').fill('Prepare an outline of six slides about Ramanujan for four BSc students, by Friday at 10 AM.')
    page.locator('#typedConfirmed').check()
    unchanged=page.locator('#goal').input_value()
    page.locator('#introLang').select_option('hi');expect(expected_script).to_have_value('roman');native.click();expect(page.locator('#goal')).to_have_value(unchanged)
    page.locator('#introLang').select_option('te');expect(expected_script).to_have_value('native');roman.click();expect(page.locator('#goal')).to_have_value(unchanged)
    page.locator('#introLang').select_option('en');expect(page.locator('#typedConfirmed')).to_be_checked();expect(page.locator('#outputLang')).to_have_value('auto');assert not requests,requests
    page.locator('#plan').scroll_into_view_if_needed()
    # The fixed return control must not block the primary button after scrolling.
    assert page.locator('#plan').evaluate('(el)=>{const r=el.getBoundingClientRect();return document.elementFromPoint(r.left+r.width/2,r.top+r.height/2)===el||el.contains(document.elementFromPoint(r.left+r.width/2,r.top+r.height/2))}')
    page.locator('#plan').click();expect(page.locator('#error')).to_be_visible();assert requests[-1]['output_language']=='auto'
    assert not errors,errors
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
    page.locator('#backToWelcome').click();expect(page.locator('.hero')).to_be_visible()
    # Budget snapshot prevents microphone permission prompt while typing stays possible.
    page.unroute(base+'/api/status')
    page.route(base+'/api/status',lambda r:r.fulfill(json={'live_available':True,'voice_available':True,'transliteration_available':True,'limited_live':True,'max_options':4,'remaining':{'saaras':0,'105b':2,'prism':2,'bulbul':2,'translit':2,'research':2}}))
    page.reload();page.locator('.hero-cta').click()
    expect(page.locator('#voiceQuotaNotice')).to_be_visible();expect(page.locator('#budgetEmptyNotice')).to_be_hidden()
    page.locator('#voiceTask').click();expect(page.locator('#voiceQuotaNotice')).to_be_visible()
    expect(page.locator('#recordIndicator')).to_be_hidden();page.locator('#goal').fill('A test task with a known empty voice budget');expect(page.locator('#typedReview')).to_be_visible()
    page.unroute(base+'/api/status')
    page.route(base+'/api/status',lambda r:r.fulfill(json={'live_available':True,'voice_available':True,'transliteration_available':True,'limited_live':True,'max_options':4,'remaining':{'saaras':0,'105b':0,'prism':0,'bulbul':0,'translit':0,'research':2}}))
    page.reload();page.locator('.hero-cta').click();expect(page.locator('#budgetEmptyNotice')).to_be_visible()
    page.locator('#goal').fill('Keep my original request unless I choose to replace it')
    page.once('dialog',lambda d:d.dismiss());page.locator('#freeWorkshop').click();expect(page.locator('#goal')).to_have_value('Keep my original request unless I choose to replace it')
    page.once('dialog',lambda d:d.accept());page.locator('#freeWorkshop').click();expect(page.locator('#mode')).to_have_value('demo')
    expect(page.locator('#goal')).to_have_value(re.compile('45-minute free workshop'))
    expect(page.locator('#typedConfirmed')).not_to_be_checked()
    if w==390:page.screenshot(path='/tmp/karya-welcome-carousel.png',full_page=True,animations='disabled')
    print('PASS',w,h,'five cards, swipe, same-language prefill, typed confirmation, default output payload, fixed Back',flush=True);page.close()
   # Replay actual captured specializations from a no-credit fixture, including
   # identical context lines and distinct approaches. Also check exact duplicates.
   fixture=json.loads((Path(__file__).parent.parent/'tests/fixtures/welcome_targeted_live_dec28.json').read_text())['outputs']['2']
   travel_goal='Plan a one-day temple trip from Hyderabad to Yadadri for four people next Sunday at 7 AM with a budget of Rs 2,000 each. Give itinerary, estimated budget and packing checklist; live fares and timings are unverified.'
   def assert_nav_space(page):
    main=page.locator('main');nav=page.locator('#flowNav')
    expect(nav).to_be_visible();expect(page.locator('#backToWelcome')).to_be_visible();expect(page.locator('#editTask')).to_be_visible()
    box=nav.bounding_box();viewport=page.viewport_size
    assert box['y']+box['height']<=viewport['height']+1 and box['x']+box['width']<=viewport['width']+1
    assert main.bounding_box()['y']+main.bounding_box()['height']<=box['y']+1,(main.bounding_box(),box)
    extent=main.evaluate('(el)=>el.scrollHeight-el.clientHeight')
    for pos in [0,extent//2,extent]:
     main.evaluate('(el,p)=>el.scrollTop=p',pos);page.wait_for_timeout(30)
     assert nav.bounding_box()==box
     assert abs(main.evaluate('(el)=>el.scrollTop')-pos)<=2
    return extent
   def click_uncovered(page,target):
    target.scroll_into_view_if_needed()
    assert target.evaluate("""el=>{const r=el.getBoundingClientRect(),n=document.querySelector('#flowNav').getBoundingClientRect();const t=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);return r.bottom<=n.top+1&&(t===el||el.contains(t))}"""),target.bounding_box()
    target.click()
   for w,h in [(320,500),(390,844)]:
    for identical in (False,True):
     rows=[{**row,'tool':'markdown','p':.9-i*.2,'benefit':.8,'minutes':3,'risk':.1} for i,row in enumerate(fixture)]
     if identical:rows[1]['content']=rows[0]['content']
     with patch('server.demo_candidates',return_value=validate_candidates({'candidates':rows})):
      page=b.new_page(viewport={'width':w,'height':h},accept_downloads=True)
      errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
      page.goto(base);page.locator('.hero-cta').click()
      page.locator('#goal').fill(travel_goal);page.locator('#typedConfirmed').check()
      assert_nav_space(page);click_uncovered(page,page.locator('#plan'))
      expect(page.locator('#cards .option')).to_have_count(2)
      teasers=page.locator('#cards .option-intro')
      if identical:
       assert teasers.all_text_contents()==['Same draft text; compare route titles and review the full draft.']*2
       page.locator('#introLang').select_option('te');expect(teasers.first).to_have_text(re.compile('[\\u0c00-\\u0c7f]'))
       page.locator('#introLang').select_option('en');expect(teasers.first).to_have_text('Same draft text; compare route titles and review the full draft.')
      else:
       assert set(teasers.all_text_contents())=={'Approach: Public transit','Approach: Hired/shared vehicle'},teasers.all_text_contents()
      assert_nav_space(page)
      click_uncovered(page,page.locator('#cards .is-recommended'))
      assert_nav_space(page);click_uncovered(page,page.locator('#execute'))
      expect(page.locator('#receipt .final-document')).to_be_visible()
      original=page.locator('#receipt .final-document').inner_text()
      assert 'packing checklist' in original.lower()
      assert assert_nav_space(page)>0
      # Resize as with a mobile keyboard; reserved viewport strip remains accessible.
      page.set_viewport_size({'width':w,'height':max(300,h-200)});page.wait_for_timeout(120)
      assert_nav_space(page)
      page.set_viewport_size({'width':w,'height':h});page.wait_for_timeout(120)
      assert_nav_space(page)
      # Real export button remains reachable above the dedicated nav row.
      pdf=page.get_by_role('button',name='Save as PDF',exact=True)
      with page.expect_download() as dl:click_uncovered(page,pdf)
      assert dl.value.path().read_bytes().startswith(b'%PDF')
      page.locator('#backToWelcome').click();expect(page.locator('#approval')).to_be_visible()
      click_uncovered(page,page.locator('#execute'));assert page.locator('#receipt .final-document').inner_text()==original
      assert not errors,errors
      page.close()
      print('PASS route preview and reserved nav strip',w,h,'identical' if identical else 'distinct captured approaches',flush=True)
   # Founder screenshot 2: presentation plan versus draft, not a personal transcript.
   presentation_goal='Prepare a six-slide college presentation for four students on Dec 29 at 10:00 AM. Create the presentation plan and draft; no budget.'
   presentation_rows=[
    {'title':'College Presentation Plan - Dec 29','content':'# Presentation Plan\n\n## Timing\n10:00 AM: 4 students start presentation\n\n- Assign roles for all four students.\n- Prepare six slides.\n- Rehearse the transitions.','caveat':'Synthetic presentation planning fixture','tool':'markdown','p':.95,'benefit':.8,'minutes':3,'risk':.1},
    {'title':'Dec 29 Presentation Draft','content':'# Presentation Draft\n\n## Timing\n10:00 AM: Start\n\n- Opening remarks for a six-slide presentation.\n- Introduce the topic.\n- Close with a summary.','caveat':'Synthetic presentation draft fixture','tool':'markdown','p':.7,'benefit':.8,'minutes':3,'risk':.1},
   ]
   for w,h in [(320,500),(390,844),(1366,900)]:
    with patch('server.demo_candidates',return_value=validate_candidates({'candidates':presentation_rows})):
     page=b.new_page(viewport={'width':w,'height':h},accept_downloads=True);errors=[];plans=[]
     page.on('pageerror',lambda e:errors.append(str(e)))
     page.route(base+'/api/plan',lambda r:(plans.append(r.request.post_data_json),r.continue_()))
     page.goto(base);page.locator('.hero-cta').click();page.locator('#goal').fill(presentation_goal);page.locator('#typedConfirmed').check();page.locator('#plan').click()
     expect(page.locator('#strategy')).to_be_visible();expect(page.locator('.hero-grid [data-step="2"]')).to_have_attribute('aria-current','step')
     expect(page.locator('#strategy .section-head .kicker')).to_have_count(0);expect(page.locator('#strategy .section-head .pill')).to_be_hidden()
     expect(page.locator('#strategy h2')).to_have_text('Choose what you want to create')
     help_summary=page.locator('#chooseHelp > summary');expect(help_summary).to_have_text('Help');expect(page.locator('#chooseHelp p')).to_be_hidden()
     help_summary.click();expect(page.locator('#chooseHelp p')).to_be_visible();help_summary.click();expect(page.locator('#chooseHelp p')).to_be_hidden()
     cards=page.locator('#cards .option');expect(cards).to_have_count(2)
     first=page.locator('#cards [data-route-id="0"]');second=page.locator('#cards [data-route-id="1"]')
     expect(first.locator('.option-top > span').first).to_have_text('Presentation Plan – Dec 29')
     expect(second.locator('.option-top > span').first).to_have_text('Presentation Draft – Dec 29')
     expect(first).to_have_attribute('data-original-title',presentation_rows[0]['title']);expect(second).to_have_attribute('data-original-title',presentation_rows[1]['title'])
     expect(first).to_have_class(re.compile('is-recommended'));expect(second).not_to_have_class(re.compile('is-recommended'))
     expect(first.locator('.route-label')).to_contain_text('RECOMMENDED DRAFT')
     expect(second.locator('.route-label')).to_contain_text('ANOTHER VERSION')
     assert page.locator('#cards .route-label').evaluate_all("(els)=>els.every(el=>getComputedStyle(el).position==='absolute'&&el.getBoundingClientRect().width<=1&&el.getBoundingClientRect().height<=1&&el.getAttribute('aria-hidden')!=='true')")
     expect(page.locator('#cards .option-intro')).to_have_count(0)
     assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
     page.locator('#cards').scroll_into_view_if_needed()
     print('KARYA_CHOOSE_COMPACT_'+str(w)+'_JPEG='+base64.b64encode(page.screenshot(type='jpeg',quality=65,animations='disabled')).decode(),flush=True)
     # Selecting either visual title opens the exact original route, not a renamed plan.
     click_uncovered(page,first);expect(page.locator('#approval')).to_be_visible();expect(page.locator('#actionTitle')).to_have_text(presentation_rows[0]['title'])
     assert page.evaluate("selected")== '0' and page.evaluate("run.options.find(o=>o.id===selected).content")==presentation_rows[0]['content']
     expect(page.locator('#preview')).to_contain_text('10:00 AM: 4 students start presentation');expect(page.locator('#preview')).to_contain_text('Assign roles for all four students.')
     expect(page.locator('#strategy')).to_be_visible();expect(first).to_have_attribute('aria-pressed','true')
     expect(page.locator('.hero-grid [data-step="2"]')).to_have_attribute('aria-current','step');expect(page.locator('.hero-grid [data-step]')).to_have_count(3)
     expect(page.locator('#reviewHelp > summary')).to_have_text('Help');page.locator('#reviewHelp > summary').click();expect(page.locator('#reviewHelp p')).to_be_visible();page.locator('#reviewHelp > summary').click();expect(page.locator('#reviewHelp p')).to_be_hidden()
     original_preview=page.locator('#preview').inner_text()
     for lang in ('te','hi','en'):
      page.locator('#introLang').select_option(lang)
      if lang!='en':page.locator('[data-intro-script=native]').click()
      expect(page.locator('#reviewHeading')).to_have_text(page.evaluate("KaryaLocale.translated('Review selected draft')"))
      expect(page.locator('#preview')).to_have_text(original_preview)
      expect(first).to_have_attribute('aria-pressed','true')
      if lang=='te':
       page.locator('#reviewHeading').scroll_into_view_if_needed();print('KARYA_COMBINED_TE_'+str(w)+'_JPEG='+base64.b64encode(page.screenshot(type='jpeg',quality=65,animations='disabled')).decode(),flush=True)
     page.locator('#backToOptions').click();expect(page.locator('#approval')).to_be_visible();expect(first).to_have_attribute('aria-pressed','true')
     # The existing technical advanced view keeps full titles, labels and the real teaser, then returns to the clean guided view.
     page.locator('#expertView').evaluate("(el)=>{el.checked=true;el.dispatchEvent(new Event('change'))}")
     expect(first.locator('.option-top > span').first).to_have_text(presentation_rows[0]['title'])
     expect(first.locator('.route-label')).to_be_visible();expect(first.locator('.route-label')).to_contain_text('RECOMMENDED ROUTE')
     expect(first.locator('.option-intro')).to_contain_text('10:00 AM: 4 students start presentation')
     page.locator('#expertView').evaluate("(el)=>{el.checked=false;el.dispatchEvent(new Event('change'))}")
     expect(first.locator('.option-top > span').first).to_have_text('Presentation Plan – Dec 29');expect(page.locator('#cards .option-intro')).to_have_count(0)
     click_uncovered(page,second);expect(page.locator('#approval')).to_be_visible();expect(page.locator('#actionTitle')).to_have_text(presentation_rows[1]['title'])
     assert page.evaluate("selected")== '1' and page.evaluate("run.options.find(o=>o.id===selected).content")==presentation_rows[1]['content']
     expect(page.locator('#preview')).to_contain_text('10:00 AM: Start');expect(page.locator('#preview')).to_contain_text('Opening remarks for a six-slide presentation.')
     assert len(plans)==1
     assert page.evaluate('run.receipt') is None
     expect(first).to_have_attribute('aria-pressed','false');expect(second).to_have_attribute('aria-pressed','true')
     page.locator('#reviewHeading').scroll_into_view_if_needed();print('KARYA_COMBINED_EN_'+str(w)+'_JPEG='+base64.b64encode(page.screenshot(type='jpeg',quality=65,animations='disabled')).decode(),flush=True)
     click_uncovered(page,page.locator('#execute'));expect(page.locator('#receipt .final-document')).to_be_visible()
     src=page.evaluate("run.receipt.download");assert page.request.get(base+src).body()==presentation_rows[1]['content'].encode()
     # Truly indistinguishable titles remain honestly labeled; no generic clock line invented as a differentiator.
     assert page.evaluate("""()=>distinguishingPreview([{title:'Same outline',content:'# Outline\\n10:00 AM: Start'},{title:'Same outline',content:'# Outline\\n11:00 AM: Start'}],0).text""")=='Draft details overlap; compare route titles and full previews.'
     assert page.evaluate("guidedRouteTitle('Budget Plan - Dec 29')")=='Budget Plan - Dec 29'
     assert not errors,errors;page.close()
     print('PASS compact Choose',w,h,'exact titles/IDs, no generic time teasers, both review choices, advanced evidence, exact saved bytes',flush=True)
   b.close()
 finally:srv.shutdown();srv.server_close()
