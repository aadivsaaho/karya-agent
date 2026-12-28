"""Record exact one-button candidate actual browser UI; all speech responses synthetic fixtures.
No provider calls, no user media. Local deterministic workshop output only.
"""
import os,base64,hashlib,io,json,shutil,tempfile,threading,time,wave
from pathlib import Path
from unittest.mock import patch
from urllib.request import urlopen
from playwright.sync_api import sync_playwright,expect
from server import make_server
from engine import ENGLISH_WORKSHOP_GOAL
from voice import work_task_readback,selected_review_summary,work_run_summary
OUT=Path("capture-single");OUT.mkdir(exist_ok=True)
SHA="40f75941f5971fb23b6ede1832b0824b739b0d95"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def wait(page,expr,timeout=30000):
    deadline=time.monotonic()+timeout/1000
    while time.monotonic()<deadline:
        if page.evaluate(expr):return
        page.wait_for_timeout(100)
    raise AssertionError("Browser condition failed: "+expr)
def mark(page,timeline,start,label,caption,hold=0):
    timeline.append({"at":round(time.monotonic()-start,3),"caption":caption})
    page.screenshot(path=str(OUT/(label+".jpg")),type="jpeg",quality=92,animations="disabled")
    if hold:page.wait_for_timeout(hold)
def read_receipt(server,run,filename,base):
    assert run["valid_chain"] and run["receipt"]
    with urlopen(base+run["receipt"]["download"]) as res:raw=res.read()
    assert sha_bytes(raw)==run["receipt"]["sha256"]
    p=OUT/filename;p.write_bytes(raw)
    return {"bytes":len(raw),"sha256":sha(p)}
def sha_bytes(data):return hashlib.sha256(data).hexdigest()
def take_video(page,context,name):
    v=page.video
    page.close();context.close()
    path=Path(v.path())
    dest=OUT/(name+".webm");shutil.move(path,dest)
    return {"name":dest.name,"sha256":sha(dest),"bytes":dest.stat().st_size}
def forbid(*args,**kwargs):raise AssertionError("Unexpected provider call")
def run_desktop(browser,server,base):
    context=browser.new_context(viewport={"width":1366,"height":900},record_video_dir=str(OUT/"raw-desktop"),record_video_size={"width":1366,"height":900},accept_downloads=True)
    page=context.new_page();start=time.monotonic();timeline=[];errors=[];plans=[];executions=[]
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.on("request",lambda r:plans.append(r.post_data_json) if r.method=="POST" and r.url.endswith("/api/plan") else executions.append(r.post_data_json) if r.method=="POST" and r.url.endswith("/api/execute") else None)
    page.goto(base);expect(page.locator(".hero-cta")).to_be_visible()
    mark(page,timeline,start,"desktop-01-welcome","The original homepage remains simple. One optional AI voice control.",3000)
    page.locator("#introLang").select_option("te")
    mark(page,timeline,start,"desktop-02-native","Telugu defaults to native script; Roman is a separate writing preference.",2500)
    page.locator("[data-intro-script=roman]").click()
    mark(page,timeline,start,"desktop-03-roman","Switch writing style without changing the selected language.",2000)
    page.locator("#introLang").select_option("en")
    page.goto(base);page.locator(".hero-cta").click()
    page.locator("#goal").fill(ENGLISH_WORKSHOP_GOAL)
    page.locator("#goal").scroll_into_view_if_needed();expect(page.locator("#goal")).to_have_value(ENGLISH_WORKSHOP_GOAL)
    expect(page.locator("#plan")).to_be_disabled()
    mark(page,timeline,start,"desktop-04-task","Fixed workshop: 15 beginners, Saturday, 45 minutes, free, venue unknown.",3500)
    page.locator("#typedConfirmed").check()
    with page.expect_response(lambda r:r.url.endswith("/api/plan")) as planned:page.locator("#plan").click()
    run=planned.value.json();assert run["mode"]=="demo" and len(plans)==1
    page.locator("#cards").scroll_into_view_if_needed()
    mark(page,timeline,start,"desktop-05-choices","Compare distinct local drafts. This is a deterministic sample, not AI output.",3500)
    index=next(i for i,o in enumerate(run["options"]) if o["title"]=="45-minute workshop agenda")
    page.locator("#cards .option").nth(index).click()
    page.locator("#preview").scroll_into_view_if_needed()
    mark(page,timeline,start,"desktop-06-review","Review the complete agenda and explicit unknown venue before approval.",4500)
    with page.expect_response(lambda r:r.url.endswith("/api/execute")) as saved:page.locator("#execute").click()
    run=saved.value.json();assert len(executions)==1
    page.locator("#receipt").scroll_into_view_if_needed()
    mark(page,timeline,start,"desktop-07-receipt","Explicit approval creates one verified local file. Four export actions.",3000)
    with page.expect_download() as down:page.locator("#savePdf").click()
    pdf=Path(down.value.path()).read_bytes();assert pdf.startswith(b"%PDF-")
    (OUT/"desktop-workshop.pdf").write_bytes(pdf)
    original=read_receipt(server,run,"desktop-workshop.md",base)
    page.locator("#actionCoach").scroll_into_view_if_needed()
    mark(page,timeline,start,"desktop-08-next","One grounded next step: confirm the venue and equipment. Progress is self-reported.",4000)
    assert not errors,errors
    footage=take_video(page,context,"desktop")
    return {"timeline":timeline,"footage":footage,"original":original,"pdf_sha256":sha(OUT/"desktop-workshop.pdf"),"pdf_bytes":len(pdf)}
VAD="""(() => {
window.demoTracks=[];
const original=MediaDevices.prototype.getUserMedia;
MediaDevices.prototype.getUserMedia=async function(...args){const stream=await original.apply(this,args);window.demoTracks.push(...stream.getAudioTracks());return stream};
const native=AudioContext.prototype.createAnalyser;
AudioContext.prototype.createAnalyser=function(){let node=native.call(this),count=0;node.getFloatTimeDomainData=values=>values.fill(++count<=6?.1:0);return node};
})()"""
def run_mobile(browser,server,base):
    # The same browser speech fixtures as exact CI; actual fake mic tracks
    # and actual HTML audio playback; absolutely no live provider audio.
    sample=io.BytesIO()
    with wave.open(sample,"wb") as wav:
        wav.setnchannels(1);wav.setsampwidth(2);wav.setframerate(16000);wav.writeframes(b"\x00\x00"*6400)
    audio=base64.b64encode(sample.getvalue()).decode()
    context=browser.new_context(viewport={"width":390,"height":844},record_video_dir=str(OUT/"raw-mobile"),record_video_size={"width":390,"height":844},accept_downloads=True)
    page=context.new_page();page.add_init_script(VAD)
    timeline=[];uploads=[];plans=[];executions=[];errors=[];reads=[]
    page.on("pageerror",lambda e:errors.append(str(e)))
    task=ENGLISH_WORKSHOP_GOAL
    sequence=["Give me some examples","What will I get?",task,"use these words as my task","confirm task and create my result","confirm reviewed details and create results","choose first draft","confirm option one","approve and save option one","confirm save option one","save as pdf","confirm pdf download"]
    def stt(r):
        payload=r.request.post_data_json;uploads.append(payload)
        assert len(uploads)<=len(sequence),"Unexpected microphone turn"
        value=sequence[len(uploads)-1]
        d={"transcript":value,"language":"en-IN","reply_language":"en-IN","language_probability":.9,"words":[]}
        if payload.get("guide_readback"):d.update(guide_readback_token="mock-task",guide_readback_message=work_task_readback(value,"en-IN"))
        r.fulfill(json=d)
    def read(r):
        payload=r.request.post_data_json;reads.append(payload)
        run=server.store.get_run(payload["run"])
        data={"audio":audio,"mime":"audio/mpeg"}
        if payload.get("review_choice"):
            text,complete=selected_review_summary(run,payload["review_choice"],payload["head"],payload["language"])
            data.update(text=text,context_read=complete,review_choice=payload["review_choice"],head=run["head"])
        else:
            text,complete=work_run_summary(run,payload["head"],payload["work_stage"],payload["language"])
            data.update(text=text,context_read=complete,work_stage=payload["work_stage"],head=run["head"])
            if payload["work_stage"]=="choices":
                i=next(i for i,o in enumerate(run["options"]) if o["title"]=="45-minute workshop agenda")
                assert i in (0,1)
                word="one" if i==0 else "two"
                sequence[6]="choose first draft" if i==0 else "choose second draft"
                sequence[7]="confirm option "+word
                sequence[8]="approve and save option "+word
                sequence[9]="confirm save option "+word
        r.fulfill(json=data)
    page.route(base+"/api/voice/transcribe",stt)
    page.route(base+"/api/voice/guide",lambda r:r.fulfill(json={"audio":audio,"mime":"audio/mpeg"}))
    page.route(base+"/api/guide/speak",lambda r:r.fulfill(json={"audio":audio,"mime":"audio/mpeg","text":work_task_readback(task,"en-IN")}))
    page.route(base+"/api/voice/speak",read)
    page.route(base+"/api/plan",lambda r:(plans.append(r.request.post_data_json),r.continue_()))
    page.route(base+"/api/execute",lambda r:(executions.append(r.request.post_data_json),r.continue_()))
    start=time.monotonic();page.goto(base);expect(page.locator("#aiVoiceToggle")).to_be_visible();expect(page.locator("#guideShell")).to_be_hidden()
    mark(page,timeline,start,"mobile-01-welcome","One optional AI voice button. Controlled speech replay, not natural microphone or live model calls.",2500)
    page.evaluate("document.querySelector('#mode').value='demo';document.querySelector('#mode').dispatchEvent(new Event('change'))")
    with page.expect_download(timeout=90000) as down:
        page.locator("#aiVoiceToggle").click()
        expect(page.locator("#aiVoiceToggle")).to_have_attribute("aria-pressed","true")
        wait(page,"demoTracks.length>=2")
        mark(page,timeline,start,"mobile-02-auto-listen","Tap once; permission check, simulated welcome playback, then microphone automatically opens.")
        wait(page,"demoTracks.length>=3")
        expect(page.locator("#voiceCompactAnswer")).to_be_visible()
        mark(page,timeline,start,"mobile-03-examples","Ask for examples naturally. The guide answers and resumes listening.")
        wait(page,"demoTracks.length>=4")
        expect(page.locator("#voiceCompactAnswer")).to_be_visible()
        mark(page,timeline,start,"mobile-04-output","Ask what results you get. No task is created until you actually dictate one.")
        wait(page,"demoTracks.length>=5")
        expect(page.locator("#voiceCompactWords")).to_have_text(task)
        mark(page,timeline,start,"mobile-05-readback","Synthetic speech transcript is shown before the exact task confirmation.")
        wait(page,"demoTracks.length>=7")
        expect(page.locator("#goal")).to_have_value(task)
        page.locator("#voiceReview").scroll_into_view_if_needed()
        mark(page,timeline,start,"mobile-06-review","Two exact phrases confirm the reviewed task details before planning.")
        wait(page,"demoTracks.length>=9")
        page.locator("#cards").scroll_into_view_if_needed()
        mark(page,timeline,start,"mobile-07-options","Fixed local sample: compare distinct drafts, then explicitly choose one by voice.")
        wait(page,"demoTracks.length>=11")
        page.locator("#preview").scroll_into_view_if_needed()
        mark(page,timeline,start,"mobile-08-approval","Review the selected draft and context. Exact second approval phrase required.")
        expect(page.locator("#outcome")).to_be_visible(timeout=15000)
        page.locator("#receipt").scroll_into_view_if_needed()
        mark(page,timeline,start,"mobile-09-result","Only the explicitly approved route creates a verified local receipt.")
        wait(page,"demoTracks.length>=13")
        mark(page,timeline,start,"mobile-10-pdf","Exact PDF request plus confirmation starts the browser export.")
        expect(page.locator("#aiVoiceToggle")).to_have_attribute("aria-pressed","false",timeout=20000)
    pdf=Path(down.value.path()).read_bytes();assert pdf.startswith(b"%PDF-")
    (OUT/"mobile-workshop.pdf").write_bytes(pdf)
    assert len(uploads)==12 and len(plans)==1 and len(executions)==1
    assert plans[0]["goal"]==task and plans[0]["intent_source"]=="voice" and plans[0]["transcript_reviewed"] is True
    assert page.evaluate('demoTracks.every(t=>t.readyState==="ended")')
    run=server.store.get_run(executions[0]["run"])
    assert next(o for o in run["options"] if o["id"]==executions[0]["action"])["title"]=="45-minute workshop agenda"
    original=read_receipt(server,run,"mobile-workshop.md",base)
    page.locator("#receipt").scroll_into_view_if_needed()
    mark(page,timeline,start,"mobile-11-saved","Actual PDF download from controlled voice replay; original verified file remains available.",2700)
    page.locator("#actionCoach").scroll_into_view_if_needed()
    mark(page,timeline,start,"mobile-12-next","Start with the grounded first action. No external submission, scheduling or booking.",3300)
    assert not errors,errors
    footage=take_video(page,context,"mobile")
    return {"timeline":timeline,"footage":footage,"original":original,"pdf_sha256":sha(OUT/"mobile-workshop.pdf"),"pdf_bytes":len(pdf),"voice_turns":len(uploads),"local_plans":len(plans),"local_approvals":len(executions)}
def main():
    for k in ["SARVAM_API_KEY"]:os.environ.pop(k,None)
    with tempfile.TemporaryDirectory() as root,patch("sarvam.plan",side_effect=forbid),patch("sarvam.critique",side_effect=forbid),patch("voice.transcribe",side_effect=forbid),patch("voice.synthesize",side_effect=forbid),patch("guide_ai.ask",side_effect=forbid):
        server=make_server(0,root);t=threading.Thread(target=server.serve_forever,daemon=True);t.start()
        base=f"http://127.0.0.1:{server.server_address[1]}/"
        # Normalize base for API route globs and local receipt download.
        base=base.rstrip("/")
        try:
            with sync_playwright() as pw:
                browser=pw.chromium.launch(headless=True,args=["--use-fake-device-for-media-stream","--use-fake-ui-for-media-stream"])
                desktop=run_desktop(browser,server,base)
                with patch.dict(os.environ,{"SARVAM_API_KEY":"fake-no-provider-demo"}):
                    mobile=run_mobile(browser,server,base)
                browser.close()
            manifest={"source_commit":SHA,"desktop_mode":"keyless fixed fictional workshop, actual browser","mobile_mode":"controlled synthetic microphone/voice provider replay + fixed local workshop, actual browser; no live model or person","desktop":desktop,"mobile":mobile}
            (OUT/"manifest.json").write_text(json.dumps(manifest,indent=2))
            print(json.dumps(manifest,indent=2))
        finally:server.shutdown();server.server_close();t.join()
if __name__=="__main__":main()
