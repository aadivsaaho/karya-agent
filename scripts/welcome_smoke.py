import tempfile,threading,os,re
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
   b.close()
 finally:srv.shutdown();srv.server_close()
