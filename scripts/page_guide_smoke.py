"""Real DOM and exports, simulated speech and API responses. No network passthrough."""
import hashlib
import os
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

ORIGIN = 'https://karya.test'
TASK = 'Private fixture 827. Prepare a meeting agenda for Friday at ten for four people.'
CONTENT = '# Agenda\n- Private fixture 827\n- Confirm the time.'
SHA = hashlib.sha256(CONTENT.encode()).hexdigest()
TRANSLATED = 'बैठक की रूपरेखा\n- समय की पुष्टि करें।'

AUDIO = """(() => {
  const voices=['en-US','en-IN','te-IN','hi-IN'].map(lang=>({lang,localService:true}));
  const mock=window.mock=new EventTarget();
  Object.assign(mock,{voices,all:voices,log:[],mic:0,cancels:0,overlap:0,current:null,
    getVoices(){return this.voices},
    speak(u){
      if(this.current)this.overlap++;
      if(this.raise)throw Error('fixture');
      this.log.push(u);this.current=u;
      if(!this.hold)u.onstart();
    },
    cancel(){const u=this.current;this.cancels++;this.current=null;u?.onerror?.()},
    end(){const u=this.current;this.current=null;u.onend()},
    drain(){let n=0;while(this.current&&n++<90)this.end();if(this.current)throw Error('loop')},
    ready(v){this.voices=v;this.dispatchEvent(new Event('voiceschanged'))}
  });
  Object.defineProperty(window,'speechSynthesis',{value:mock,configurable:true});
  Object.defineProperty(window,'SpeechSynthesisUtterance',{value:class {
    constructor(text){this.text=text}
  },configurable:true});
  Object.defineProperty(navigator.mediaDevices,'getUserMedia',{value:()=>{
    mock.mic++;
    if(mock.waitMic)return new Promise((_,reject)=>{mock.deny=()=>reject(new DOMException('fixture','NotAllowedError'))});
    return Promise.reject(new DOMException('fixture','NotAllowedError'));
  }});
  Object.defineProperty(navigator,'clipboard',{value:{writeText:async s=>mock.clip=s}});
  window.print=()=>mock.printed=true;
})()"""


def check(browser, assets):
    page = browser.new_page(viewport={'width': 320, 'height': 568}, is_mobile=True,
                            has_touch=True, reduced_motion='reduce', service_workers='block')
    page.set_default_timeout(6000)
    calls, errors, unexpected = [], [], []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.add_init_script(AUDIO)

    def serve(route):
        req = route.request
        url = urlsplit(req.url)
        p = url.path
        if url.netloc != 'karya.test':
            unexpected.append(req.url)
            return route.abort()
        if p.startswith('/api/'):
            calls.append((p, req.post_data_json if req.post_data else None))
        if p == '/api/status':
            return route.fulfill(json=dict(live_available=True, voice_available=True,
                                           translation_available=True))
        if p in ('/api/plan', '/api/execute'):
            options = [dict(id=k, title=title, caveat='Check times.', content=content,
                            lookahead_utility=.8, immediate_utility=.6, risk=.1, probability=.8,
                            minutes=5, prism=dict(goal_fit=.9, needs_context=missing))
                       for k, title, content, missing in [('a', 'Agenda', CONTENT, .8),
                                                        ('b', 'Checklist', '- Check room', .1)]]
            events = [dict(seq=1, kind='planned', meta=dict(candidates=2, output_language='auto'))]
            run = dict(id='r1', mode='prism', goal=TASK, options=options, events=events,
                       critique=True, attempted=[], valid_chain=True, source_language='en-IN')
            if p == '/api/execute':
                events.extend([dict(seq=2, kind='approved', meta=dict(action='a', context_acknowledged=True)),
                               dict(seq=3, kind='verified', meta=dict(action='a', size=len(CONTENT)))])
                run.update(head='a' * 64, attempted=['a'],
                           receipt=dict(sha256=SHA, download='/api/file/r1', bytes=len(CONTENT),
                                        verification='fixture'))
            return route.fulfill(json=run)
        if p == '/api/result/translate':
            return route.fulfill(json=dict(kind='translation_preview', language='hi-IN',
                                            source_sha256=SHA, content=TRANSLATED,
                                            sha256=hashlib.sha256(TRANSLATED.encode()).hexdigest()))
        name = p.lstrip('/') or 'index.html'
        if name in assets:
            mime = {'html': 'text/html', 'js': 'text/javascript', 'css': 'text/css'}[name.split('.')[-1]]
            return route.fulfill(body=assets[name], content_type=mime+'; charset=utf-8')
        if p.endswith(('.svg', '.ttf')):
            return route.fulfill(status=204)
        unexpected.append(req.url)
        return route.abort()

    page.context.route('**/*', serve)
    page.goto(ORIGIN+'/')
    button = page.locator('#pageGuide')
    lang = page.locator('#introLang')
    rail = page.locator('#flowNav')
    panel = page.locator('#voiceCompact')
    ev = page.evaluate

    def layout():
        expect(button).to_have_count(1)
        expect(button).to_be_visible()
        expect(page.locator('#aiVoiceToggle')).to_have_count(0)
        box, bar, main = button.bounding_box(), rail.bounding_box(), page.locator('main').bounding_box()
        assert min(box['width'], box['height']) >= 44
        assert 0 <= box['x'] and box['x']+box['width'] <= page.viewport_size['width']+.5
        assert main['y']+main['height'] <= bar['y']+.5
        assert box['y'] >= bar['y'] and bar['y']+bar['height'] <= page.viewport_size['height']+.5
        assert button.evaluate("""b=>{
          const r=b.getBoundingClientRect();
          return [...b.parentNode.querySelectorAll('button')].every(x=>{
            const t=x.getBoundingClientRect();
            return x===b||!t.width||t.left>=r.right||t.top>=r.bottom||t.bottom<=r.top
          }) && b.contains(document.elementFromPoint(r.x+20,r.y+20))
        }""")

    def state(value):
        expect(button).to_have_attribute('data-state', value)
        expect(button).to_have_attribute('aria-pressed', str(value in ('loading', 'playing')).lower())

    def read(needle, language='en'):
        prior = len(calls)
        lang.select_option(language)
        state('idle')
        layout()
        ev('mock.log=[]')
        button.tap()
        state('playing')
        ev('mock.drain()')
        state('idle')
        chunks = ev('mock.log.map(u=>[u.text,u.lang,u.voice.localService])')
        assert chunks and all(l == language+'-IN' and local and len(t) < 180 for t,l,local in chunks)
        spoken = ' '.join(x[0] for x in chunks)
        assert needle in spoken and '827' not in spoken, spoken
        assert len(calls) == prior and ev('mock.overlap===0 && mock.mic===0')
        return spoken

    expect(page.locator('#voiceTask')).to_be_enabled()
    assert calls == [('/api/status', None)] and ev('!mock.log.length && !mock.mic')
    assert button.get_attribute('aria-label') == 'Page audio guide'
    welcome = read('Welcome to Karya')
    read('స్వాగతం', 'te')
    page.locator('[data-intro-script="roman"]').click()
    read('స్వాగతం', 'te')
    read('स्वागत', 'hi')
    button.focus()
    page.keyboard.press('Space')
    state('playing')
    ev('window.late=mock.current')
    lang.select_option('en')
    state('idle')
    ev('late.onend(); late.onerror(); late.onstart()')
    assert ev('!mock.current')
    button.click()
    ev("""()=>{Object.defineProperty(document,'hidden',{value:true,configurable:true});
       document.dispatchEvent(new Event('visibilitychange'));delete document.hidden}""")
    state('idle')
    ev("""()=>{const b=document.querySelector('#pageGuide');
      for(let i=0;i<9;i++)b.click();late.onend()}""")
    state('playing')
    button.click()
    state('idle')
    ev('mock.voices=[]')
    button.click()
    state('loading')
    button.click()
    ev('mock.ready(mock.all)')
    state('idle')
    ev('mock.voices=[]')
    button.click()
    ev('mock.ready(mock.all)')
    state('playing')
    ev("window.dispatchEvent(new Event('blur'))")
    state('idle')
    ev("mock.voices=[{lang:'te-IN',localService:false},mock.all[0]]")
    lang.select_option('te')
    button.click()
    state('error')
    expect(panel).to_contain_text('స్వాగతం')
    expect(panel).to_have_attribute('lang', 'te')
    layout()
    lang.select_option('en')
    expect(panel).to_be_hidden()
    ev('mock.voices=mock.all;mock.raise=true')
    button.click()
    state('error')
    expect(page.locator('#pageGuideText')).to_have_text(welcome)
    ev('mock.raise=false;mock.hold=true')
    button.click()
    state('loading')
    expect(button).to_have_attribute('data-state','error',timeout=7500)
    button.click()
    ev('mock.end()')
    state('error')
    ev('mock.hold=false')
    button.click()
    ev('mock.current.onpause()')
    state('error')
    button.click()
    ev('mock.current.onerror()')
    state('error')
    button.click()
    ev("window.dispatchEvent(new Event('pagehide'))")
    state('idle')
    button.click()
    ev('window.late=mock.current')
    page.locator('.hero-cta').click()
    state('idle')
    ev('late.onend()')
    assert ev('mock.current===null')
    read('నలుగురికీ', 'te')
    read('छात्रों', 'hi')
    read('Type your task')
    page.locator('#typeTask').click()
    page.locator('#goal').fill(TASK)
    expect(page.locator('#plan')).to_be_disabled()
    read('Review your task')
    expect(page.locator('#typedConfirmed')).not_to_be_checked()
    page.locator('#typedConfirmed').check()
    assert len(calls)==1
    page.locator('#plan').click()
    expect(page.locator('#cards .option')).to_have_count(2)
    assert calls[-1][0]=='/api/plan' and calls[-1][1]['goal']==TASK
    read('ప్రిజమ్','te')
    read('प्रिज़्म','hi')
    read('Prism')
    page.locator('#cards .option').last.click()
    expect(page.locator('#preview')).to_contain_text('Check room')
    page.locator('#backToOptions').click()
    page.locator('#cards .option').first.click()
    expect(page.locator('#execute')).to_be_disabled()
    read('ఆమోదించి','te')
    read('मंज़ूरी','hi')
    read('incomplete draft')
    assert len(calls)==2
    expect(page.locator('#contextAcknowledged')).not_to_be_checked()
    page.locator('#contextAcknowledged').check()
    button.click()
    page.locator('#execute').click()
    expect(page.locator('#savePdf')).to_be_visible()
    state('idle')
    assert len(calls)==3 and calls[-1][0]=='/api/execute'
    data=calls[-1][1]
    assert data['action']=='a' and data['approve'] and data['context_acknowledged']
    read('రసీదు','te')
    read('रसीद','hi')
    read('Save as Print PDF')
    expect(page.locator('#head')).to_have_text('a'*64)
    expect(page.locator('#auditDownload')).to_have_attribute('href','/api/audit/r1')
    expect(page.locator('#receipt')).to_contain_text(SHA)
    for selector, suffix in [('#saveFormatted','.html'),('#savePdf','.pdf')]:
        with page.expect_download(timeout=15000) as saved:
            page.locator(selector).click()
        assert saved.value.suggested_filename.endswith(suffix)
        data=Path(saved.value.path()).read_bytes()
        assert data.startswith(b'%PDF-') if suffix=='.pdf' else b'Private fixture 827' in data
    page.locator('#copyResult').click()
    assert ev('mock.clip') == CONTENT
    page.locator('#printResult').click()
    assert ev('mock.printed')
    page.locator('[data-result-language="hi-IN"]').click()
    expect(page.locator('.result-language-review')).to_be_visible()
    expect(page.locator('[data-result-language="hi-IN"]')).to_be_checked()
    expect(page.locator('#savePdf')).to_be_disabled()
    read('Compare with original saved draft')
    expect(page.locator('.result-language-review input')).not_to_be_checked()
    page.locator('.result-language-review input').check()
    expect(page.locator('#savePdf')).to_be_enabled()
    expect(page.locator('#receipt')).to_contain_text(SHA)
    page.locator('#backToWelcome').click()
    read('saved choice')
    page.locator('#execute').click()
    expect(page.locator('#savePdf')).to_be_visible()
    assert [x[0] for x in calls]==['/api/status','/api/plan','/api/execute','/api/result/translate']
    page.locator('#newTask').click()
    expect(page.locator('#goal')).to_have_value('')
    button.click()
    ev('mock.waitMic=true')
    page.locator('#voiceTask').click()
    state('idle')
    assert ev('mock.mic===1 && mock.current===null && mock.overlap===0')
    button.click()
    state('error')
    expect(panel).to_contain_text('task microphone')
    assert ev('mock.mic===1 && !mock.current')
    page.locator('#backToWelcome').click()
    ev('mock.deny()')
    state('idle')
    expect(panel).to_be_hidden()
    expect(page.locator('.hero-cta')).to_be_visible()
    assert len(calls)==4
    page.set_viewport_size({'width':390,'height':844})
    ev('localStorage.clear()')
    page.goto(ORIGIN+'/?advanced=1')
    expect(page.locator('#voiceTask')).to_be_enabled()
    page.locator('#intent').evaluate("el=>el.scrollIntoView({block:'start'})")
    read('Local demo')
    button.click()
    page.locator('.hero').evaluate("el=>el.scrollIntoView({block:'start'})")
    state('idle')
    read('Welcome to Karya')
    ev("Object.defineProperty(window,'speechSynthesis',{value:undefined})")
    button.click()
    state('error')
    expect(panel).to_contain_text('Welcome to Karya')
    assert len(calls)==5 and not unexpected and not errors,(calls,unexpected,errors)
    page.close()
    print('PASS page guide, mocked voices and endpoints, real DOM and exports')


if __name__=='__main__':
    root=Path(__file__).resolve().parents[1]/'static'
    assets={f.name:f.read_bytes() for f in root.iterdir() if f.suffix in ('.html','.js','.css')}
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.getenv('KARYA_BROWSER_EXECUTABLE') or None)
        try:
            check(browser,assets)
        finally:
            browser.close()
