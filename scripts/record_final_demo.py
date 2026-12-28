"""Exact deployed UI, recorded against the no-credit public demo server.
This script is evidence tooling, not runtime code. No Sarvam key or live calls.
"""
import os,time,json,tempfile,threading,hashlib,shutil,subprocess,re
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from public_demo import make_public_server
os.environ.pop('SARVAM_API_KEY',None)
OUT=Path('final-demo-artifacts'); OUT.mkdir(exist_ok=True)
GOAL='Create a 45-minute free workshop agenda for my college coding club on Saturday for 15 beginners. The venue is not confirmed.'
SOURCE_SHA='066e2c7db4e783a6414fa4fb4cae50181e6c7386d25eb06bf9b578ed0765b0b1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
with tempfile.TemporaryDirectory() as root:
    server=make_public_server(0,'http://127.0.0.1:0',root)
    t=threading.Thread(target=server.serve_forever,daemon=True);t.start()
    base=server.origin
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(headless=True)
            ctx=browser.new_context(viewport={'width':1366,'height':900},record_video_dir=str(OUT),record_video_size={'width':1366,'height':900},accept_downloads=True)
            started=time.monotonic();page=ctx.new_page()
            timeline=[];requests=[];errors=[]
            page.on('request',lambda r:requests.append(r.url))
            page.on('pageerror',lambda e:errors.append(str(e)))
            def hold(label,seconds):
                timeline.append({'at':round(time.monotonic()-started,3),'caption':label})
                page.wait_for_timeout(int(seconds*1000))
            def freeze(name):
                page.screenshot(path=str(OUT/(name+'.jpg')),type='jpeg',quality=90)
            page.goto(base);expect(page.locator('.hero-cta')).to_be_visible()
            hold('A clear starting point: explain the task or choose an example.',4);freeze('01-welcome')
            page.locator('#exampleMore').click();expect(page.locator('#exampleCounter')).to_contain_text('2 / 5')
            hold('Five practical examples, each with specific details and deliverables.',3)
            page.locator('#examplePrev').click()
            page.locator('#introLang').select_option('te');expect(page.locator('#introScript')).to_have_value('native')
            hold('Telugu starts in its native script. The task itself is not translated.',3);freeze('02-native')
            page.locator('[data-intro-script=roman]').click();expect(page.locator('#introScript')).to_have_value('roman')
            hold('One tap switches to Roman letters, without changing the language.',3)
            page.locator('#introLang').select_option('hi');expect(page.locator('#introScript')).to_have_value('native')
            hold('Hindi starts in Devanagari, with a separate script preference.',2.5)
            page.locator('#introLang').select_option('en')
            page.locator('#exampleCard').click();expect(page.locator('#goal')).to_have_value(re.compile('Ramanujan'))
            expect(page.locator('#plan')).to_be_disabled();hold('The selected example prefills a real, editable task. Review is required.',4);freeze('03-typed-review')
            page.locator('#goal').fill(GOAL);expect(page.locator('#typedConfirmed')).not_to_be_checked()
            page.locator('#typedConfirmed').check();expect(page.locator('#plan')).to_be_enabled()
            hold('Fixed fictional workshop sample: 15 beginners, 45 minutes, free; venue unknown.',4)
            page.locator('#plan').click();expect(page.locator('#cards .option')).to_have_count(3)
            titles=page.locator('#cards .option-top').all_text_contents();teasers=page.locator('#cards .option-intro').all_text_contents()
            assert len(set(teasers))==3
            hold('Choose one of three distinct local-demo drafts; no AI request is made.',5);freeze('04-choose')
            page.locator('#cards .is-recommended').click();expect(page.locator('#preview')).to_be_visible();expect(page.locator('#actionTitle')).to_contain_text('45-minute workshop agenda')
            hold('Review the complete timed agenda and its unknown venue before saving.',4);freeze('05-review')
            page.locator('#execute').scroll_into_view_if_needed();hold('Approval is explicit. This saves a local file; it does not send or submit anything.',3)
            page.locator('#execute').click();expect(page.locator('#receipt .final-document')).to_be_visible()
            assert '45 minutes' in page.locator('#receipt .final-document').inner_text()
            hold('Four exports: formatted document, direct PDF, print PDF, and copy text.',4);freeze('06-result')
            with page.expect_download() as dl:page.get_by_role('button',name='Save as PDF',exact=True).click()
            dl.value.save_as(OUT/'workshop-original.pdf');assert (OUT/'workshop-original.pdf').read_bytes().startswith(b'%PDF')
            hold('The direct PDF is a file download, not a print-dialog shortcut.',3)
            page.locator('#actionCoach').scroll_into_view_if_needed();hold('One grounded next action: confirm the venue and available equipment.',3)
            page.goto(base+'/?advanced=1')
            expect(page.locator('#receipt .technical-receipt')).to_have_text('Byte-for-byte readback matched approved content · 331 bytes')
            expect(page.locator('#receipt')).to_contain_text(SOURCE_SHA)
            page.locator('#receipt .technical-receipt').scroll_into_view_if_needed()
            hold('Advanced proof: the saved original matches a SHA-256 receipt (331 bytes).',5);freeze('07-receipt')
            with page.expect_download() as raw:page.locator('#receipt a.download-text-secondary').click()
            raw.value.save_as(OUT/'workshop-original.md');assert sha(OUT/'workshop-original.md')==SOURCE_SHA
            assert all(url.startswith(base) or url.startswith('data:') or url.startswith('blob:') for url in requests),requests
            assert not errors,errors
            video=page.video;ctx.close();original=Path(video.path());browser.close()
            output=OUT/'browser-recording.mp4'
            subprocess.run(['ffmpeg','-y','-i',str(original),'-an','-c:v','libx264','-pix_fmt','yuv420p','-crf','26','-preset','medium','-movflags','+faststart',str(output)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            original.unlink()
            metadata={'source_commit':'27a7eba879ce71c03b6ad236bb536bfa912a96eb','mode':'fixed fictional local public demo; no provider calls','timeline':timeline,'titles':titles,'previews':teasers,'source_sha256':SOURCE_SHA,'pdf_sha256':sha(OUT/'workshop-original.pdf'),'video_sha256':sha(output)}
            (OUT/'manifest.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2))
            subprocess.run(['ffmpeg','-v','error','-i',str(output),'-f','null','-'],check=True)
            print(json.dumps(metadata,ensure_ascii=False))
    finally:server.shutdown();server.server_close();t.join()
