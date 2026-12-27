"""No-credit, labelled replay of previously observed synthetic KARYA model outputs."""
import hashlib,json,os,subprocess,tempfile,threading
from pathlib import Path
from unittest.mock import patch
from playwright.sync_api import sync_playwright,expect
from PIL import Image,ImageDraw,ImageFont
from engine import validate_candidates
from server import make_server

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'proof-output';OUT.mkdir(exist_ok=True)
F=json.loads((ROOT/'scripts/proof_replay_fixture.json').read_text())
release=os.environ['KARYA_PROOF_RELEASE']
actions=validate_candidates({'candidates':[{**r,'p':.8-i*.1,'benefit':.8-i*.1,'minutes':5,'risk':.15} for i,r in enumerate(F['outputs'])]})
with tempfile.TemporaryDirectory() as folder,patch.dict(os.environ,{'SARVAM_API_KEY':''}),patch('server.demo_candidates',return_value=actions):
 server=make_server(0,folder);threading.Thread(target=server.serve_forever,daemon=True).start()
 base=f'http://127.0.0.1:{server.server_address[1]}'
 try:
  with sync_playwright() as pw:
   browser=pw.chromium.launch(headless=True)
   page=browser.new_page(viewport={'width':1160,'height':850},accept_downloads=True)
   errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
   def grab(name,selector=None):
    if selector:page.locator(selector).scroll_into_view_if_needed()
    page.screenshot(path=str(OUT/(name+'.png')),animations='disabled')
   page.goto(base);page.wait_for_load_state('networkidle');expect(page.locator('#exampleCounter')).to_contain_text('1 / 5');grab('intro')
   page.locator('#introLang').select_option('te');page.locator('#introScript').select_option('native')
   page.locator('.hero-cta').click();expect(page.locator('#intent')).to_be_visible()
   page.locator('#goal').fill('రేపు కాలేజీ ప్రాజెక్ట్ చేయాలి');expect(page.locator('#smartContext')).to_be_visible();grab('context','#intent')
   page.locator('#goal').fill(F['goal']);expect(page.locator('#plan')).to_be_enabled();grab('goal','#intent')
   page.locator('#plan').click();expect(page.locator('#strategy')).to_be_visible();grab('choose','#strategy')
   page.locator('#cards .is-recommended').click();expect(page.locator('#approval')).to_be_visible();grab('review','#approval')
   page.locator('#execute').scroll_into_view_if_needed();grab('checklist')
   page.locator('#execute').click();expect(page.locator('#outcome')).to_be_visible();grab('saved','#outcome')
   expect(page.locator('#receipt .success button')).to_have_count(4)
   with page.expect_download() as downloaded:page.locator('#receipt .success button').nth(1).click()
   pdf=Path(downloaded.value.path()).read_bytes();assert pdf.startswith(b'%PDF-1.4')
   (OUT/'KARYA_replay.pdf').write_bytes(pdf)
   with page.expect_download() as downloaded:page.locator('#receipt .formatted-primary').click()
   html=Path(downloaded.value.path()).read_bytes();assert b'KARYA' in html
   (OUT/'KARYA_replay.html').write_bytes(html)
   b=page.request.get(base+page.evaluate('run.receipt.download')).body();assert b==actions[0].content.encode()
   (OUT/'replay_source.md').write_bytes(b)
   page.locator('#actionCoach').scroll_into_view_if_needed();grab('start')
   page.locator('#coachBlocker').select_option('information');expect(page.locator('#coachRecovery')).to_be_visible();grab('recovery','#actionCoach')
   page.locator('#introScript').select_option('roman');grab('roman','#actionCoach')
   page.locator('#introLang').select_option('en');grab('english','#actionCoach');assert not errors,errors
   browser.close()
 finally:server.shutdown();server.server_close()

subprocess.run(['pdftoppm','-f','1','-l','1','-r','140','-png',str(OUT/'KARYA_replay.pdf'),str(OUT/'pdf')],check=True)
actual=(ROOT/'evidence/KARYA_Live_Telugu_Student_Draft.md').read_bytes()
h=lambda v:hashlib.sha256(v).hexdigest()
assert len(actual)==2990 and h(actual)=='c307a02b72cf14b232bd3e98923c523ba28b7ed96bdbb041737efbc775341a1e'
manifest={'release':release,'previous_provider_run':'52129204701','local_replay_source_bytes':len(b),'local_replay_source_sha256':h(b),'direct_visual_pdf_bytes':len(pdf),'direct_visual_pdf_sha256':h(pdf),'actual_public_source_bytes':len(actual),'actual_public_source_sha256':h(actual),'new_provider_calls':0,'limitations':'Local browser replay with previously observed synthetic model outputs and illustrative local ranking, not fresh Sarvam generation or independent human voice.'}

W,H=1920,1080;bg='#11100e';gold='#dbbd72';ivory='#f2eee3';muted='#bcb4a5';border='#3d3528'
def font(n,b=False):return ImageFont.truetype(str(ROOT/'static/fonts'/('Manrope-Bold.ttf' if b else 'Manrope-Regular.ttf')),n)
def txt(d,xy,t,n,color=ivory,b=False):d.text(xy,t,font=font(n,b),fill=color)
def wrap(d,xy,t,n,width,color=ivory,b=False,space=8):
 x,y=xy;f=font(n,b);line=''
 for word in t.split():
  v=(line+' '+word).strip()
  if line and d.textbbox((0,0),v,font=f)[2]>width:
   txt(d,(x,y),line,n,color,b);y+=n+space;line=word
  else:line=v
 if line:txt(d,(x,y),line,n,color,b);y+=n+space
 return y
def baseframe():
 im=Image.new('RGB',(W,H),bg);d=ImageDraw.Draw(im);d.rectangle((0,0,W,9),fill=gold);d.line((62,91,W-62,91),fill=border,width=2)
 txt(d,(64,34),'K A R Y A',32,gold,True);txt(d,(W-580,42),'STOP PROCRASTINATING / SARVAM AI',21,muted,True);return im,d
def shot(label,name,title,body,foot):
 im,d=baseframe();txt(d,(70,165),label,25,gold,True);y=wrap(d,(70,220),title,49,510,ivory,True,5)
 wrap(d,(70,y+30),body,28,500,muted,False,10);d.line((70,790,560,790),fill=border,width=2);wrap(d,(70,815),foot,21,490,gold)
 pic=Image.open(OUT/(name+'.png')).convert('RGB');pic.thumbnail((1220,890),Image.Resampling.LANCZOS)
 x=650+(1220-pic.width)//2;y=126+(890-pic.height)//2;d.rounded_rectangle((635,112,1890,1034),radius=16,fill='#080807',outline=border,width=2);im.paste(pic,(x,y))
 txt(d,(650,1040),'LOCAL BROWSER CAPTURES & PDF · PRIOR MODEL OUTPUTS REPLAY · NO NEW API CALL',18,muted,True)
 return im
shots=[
(5,'intro','01 / PROBLEM','Turn delay into a next action.','A first-use tester found the old interface confusing. The clearer welcome and five examples show what to tell KARYA.','Public product: aadivsaaho.pythonanywhere.com'),
(6,'context','02 / UNDERSTAND','Clarify only what matters.','A vague Telugu task reveals up to two optional context questions below the same box.','No extra questionnaire and no external actions.'),
(6,'goal','03 / INTENT','Work from real constraints.','BSc AI project. Four members. Six slides. 29 Dec at 10 AM. ₹0 budget. Topic undecided.','Explicitly unknown details stay unknown.'),
(5,'choose','04 / CHOOSE','Two complete approaches.','Both displayed documents are actual earlier Sarvam 105B outputs replayed locally.','Historical run 52129204701; ranking illustrative.'),
(7,'review','05 / REVIEW','Make the draft usable.','The selected draft contains an outline, responsibilities and checklist. Review before saving.','No invented topic or budget.'),
(6,'checklist','06 / APPROVE','The user decides.','Check the remaining checklist and deadline. Save only after explicit approval.','Saved file is not a submitted college project.'),
(5,'saved','07 / RESULT','Save work you can use.','Choose formatted HTML, direct visual PDF, Print PDF or Copy text.','Source bytes verified; PDF and HTML are derivatives.'),
(4,'pdf-1','08 / DIRECT PDF','A real A4 document.','Actual downloaded PDF from this local replay, with native Telugu and the KARYA heading.','Visual PDF. Edit with HTML or Copy text.'),
(6,'start','09 / START','Begin one small step.','The next action comes from the approved document. Work for two minutes, not the entire task.','Optional self-report is not independent proof.'),
(6,'recovery','10 / RECOVER','If blocked, shrink the task.','Missing information triggers localized advice: note the unknown and do not guess.','Quoted approved action is unchanged.'),
(4,'roman','11 / SCRIPT','Roman where useful.','Switch UI to Telugu in English letters, retaining approved native-language content.','No conversion of the saved document.'),
(4,'english','12 / LANGUAGE','Switch back without losing work.','English controls return; the approved Telugu document remains intact.','UI and artifact language are independent.')]
frames=[]
def save(im,dur):
 p=OUT/f'frame_{len(frames):02}.png';im.save(p);frames.append((p,dur))
for dur,name,label,title,body,foot in shots:save(shot(label,name,title,body,foot),dur)
im,d=baseframe();txt(d,(70,150),'13 / EVIDENCE',26,gold,True);txt(d,(70,210),'Two distinct, verified events.',58,ivory,True)
for x,header,src,body in [(70,'ACTUAL PUBLIC LIVE TEST',actual,'Sarvam 105B + Prism. Telugu BSc task. Actual reviewed file saved and downloaded. Six slides, four roles, deadline and ₹0 budget.'),(955,'LOCAL BROWSER REPLAY',b,'Fresh local save using previous 105B results. Source bytes matched; real PDF and HTML derivatives downloaded separately.')]:
 d.rounded_rectangle((x,330,x+895,850),radius=18,fill='#201d17',outline=border,width=2)
 txt(d,(x+35,364),header,27,gold,True);txt(d,(x+35,430),f'{len(src):,} bytes',54,ivory,True)
 wrap(d,(x+35,515),body,27,790,muted);txt(d,(x+35,737),'SHA-256 (first / last characters)',19,gold,True);txt(d,(x+35,778),h(src)[:22]+'…'+h(src)[-16:],21,ivory)
wrap(d,(70,915),'Controlled synthetic tasks, not independent human productivity evidence. Full verification in docs/QUALITY_LEARNING_LOG.md.',23,1750,muted);save(im,8)
im,d=baseframe();txt(d,(70,145),'14 / SARVAM AI',26,gold,True);txt(d,(70,206),'Four products. One workflow.',56,ivory,True)
cards=[('SAARAS v4','Speech to editable text','Separate controlled speech tests in English, Hindi and Telugu.'),('SARVAM 105B','Goal to complete drafts','Plan variants aim to preserve facts and requested deliverables.'),('PRISM','Advisory goal fit','Independent model opinion; a person reviews and approves.'),('BULBUL','Optional spoken summary','Speech output is opt-in; not streaming or voice cloning.')]
for i,(label,headline,body) in enumerate(cards):
 x=70+(i%2)*900;y=330+(i//2)*270;d.rounded_rectangle((x,y,x+870,y+245),radius=16,fill='#201d17',outline=border,width=2)
 txt(d,(x+30,y+25),label,25,gold,True);txt(d,(x+30,y+72),headline,36,ivory,True);wrap(d,(x+30,y+130),body,23,790,muted)
wrap(d,(70,930),'Separate controlled API evidence is linked in the README. This replay is not a natural-human voice test.',23,1750,muted);save(im,5)
im,d=baseframe();txt(d,(102,200),'Think ahead.',100,ivory,True);txt(d,(102,330),'Act with proof.',100,gold,True)
wrap(d,(110,506),'Turn postponed work into an approved, useful draft and one immediate next action.',37,1400,muted)
txt(d,(110,742),'aadivsaaho.pythonanywhere.com',38,ivory,True);txt(d,(110,804),'github.com/aadivsaaho/karya-agent',27,muted)
txt(d,(110,946),f'Verified release {release[:7]} · Sarvam AI Year-End Hackathon · Stop Procrastinating',23,gold,True);save(im,5)
with (OUT/'concat.txt').open('w') as f:
 for p,dur in frames:f.write(f"file '{p}'\nduration {dur}\n")
 f.write(f"file '{frames[-1][0]}'\n")
video=OUT/'KARYA_Current_Proof_Replay.mp4'
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(OUT/'concat.txt'),'-vf','fps=24,format=yuv420p','-an','-c:v','libx264','-preset','fast','-crf','20','-movflags','+faststart',str(video)],check=True)
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-i',str(video),'-f','null','-'],check=True)
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration,size:stream=width,height,codec_name','-of','json',str(video)]))
manifest.update({'video_sha256':h(video.read_bytes()),'ffprobe':probe})
(OUT/'manifest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False))
print('PROOF_MANIFEST '+json.dumps(manifest,ensure_ascii=False),flush=True)

# Compact contact sheet for visual QA and chunked transfer of the synthetic
# proof file if the artifact download reference cannot materialize locally.
import base64,io
contact=Image.new('RGB',(1280,720))
for j,i in enumerate((0,6,7,len(frames)-1)):
 frame=Image.open(frames[i][0]).convert('RGB');frame.thumbnail((640,360))
 contact.paste(frame,((j%2)*640,(j//2)*360))
contact.save(OUT/'contact.jpg',quality=85)
print('PROOF_CONTACT '+base64.b64encode((OUT/'contact.jpg').read_bytes()).decode(),flush=True)
encoded=base64.b64encode(video.read_bytes()).decode()
parts=[encoded[i:i+36000] for i in range(0,len(encoded),36000)]
for i,part in enumerate(parts):print('VIDEO_TRANSFER '+str(i+1)+'/'+str(len(parts))+' '+part,flush=True)
