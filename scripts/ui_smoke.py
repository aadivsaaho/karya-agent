"""Browser regression test of KARYA's local UI; no Sarvam requests or real user data."""
import tempfile, threading, base64, os, re
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from server import make_server
from engine import demo_candidates, ENGLISH_WORKSHOP_GOAL
from sarvam import SarvamError
from unittest.mock import patch

def check_mobile(page):
    page.goto(base+"/?advanced=1")
    expect(page.locator("h1")).to_contain_text("Act with proof")
    expect(page.locator('.native-phrase')).to_be_visible()
    expect(page.locator('[data-step="1"]')).to_have_attribute('aria-current','step')
    assert page.locator(".mark").evaluate("(img) => img.complete && img.naturalWidth > 0"), "Brand mark did not load"
    page.locator(".hero-cta").click()
    expect(page.locator("#goal")).to_be_visible()
    page.locator("#sampleTe").click()
    page.locator("#typedConfirmed").check();page.locator("#plan").click()
    expect(page.locator("#cards .option")).to_have_count(3)
    expect(page.locator('[data-step="2"]')).to_have_attribute("aria-current","step")
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"), page.evaluate("({width:innerWidth,scroll:document.documentElement.scrollWidth,offenders:[...document.querySelectorAll('body *')].filter(e=>e.getBoundingClientRect().right>innerWidth+1).slice(0,8).map(e=>({tag:e.tagName,class:e.className,right:e.getBoundingClientRect().right}))})")
    expect(page.locator("#cards .is-recommended")).to_have_count(1)
    expect(page.locator("#cards .is-recommended")).to_contain_text("45-minute workshop agenda")
    page.locator("#cards .is-recommended").click()
    expect(page.locator("#preview")).to_be_visible()
    expect(page.locator('[data-step="2"]')).to_have_attribute("aria-current","step")
    page.locator("#fail").check()
    page.locator("#execute").click()
    expect(page.locator("#receipt")).to_contain_text("Recommended recovery")
    expect(page.locator("#actionCoach")).to_be_hidden()
    expect(page.locator("#cards .option:disabled")).to_have_count(1)
    expect(page.locator("#cards .option:disabled")).to_contain_text("ATTEMPTED ROUTE")
    expect(page.locator("#cards .is-recommended")).to_have_count(1)
    expect(page.locator("#cards .is-recommended")).to_contain_text("RECOMMENDED RECOVERY")
    expect(page.locator("#cards .is-recommended")).to_contain_text("Workshop readiness checklist")
    assert "Fallback: 45-minute workshop agenda" not in page.locator("#cards").inner_text()
    expect(page.locator("#receipt a")).to_have_count(0)
    page.reload()
    expect(page.locator("#cards .is-recommended")).to_contain_text("Workshop readiness checklist")
    page.locator("#cards .is-recommended").click()
    expect(page.locator("#preview")).to_contain_text("Workshop readiness checklist")
    expect(page.locator("#receipt a")).to_have_count(0)
    page.locator("#execute").click()
    expect(page.locator("#receipt")).to_contain_text("Verified local artifact")
    expect(page.locator("#actionCoach")).to_be_visible()
    expect(page.locator("#coachRoute")).to_contain_text("Workshop readiness checklist")
    expect(page.locator("#coachStep")).to_contain_text("one action from your approved file")
    expect(page.locator("#coachExcerpt")).to_contain_text("Confirm a Saturday venue")
    expect(page.locator("#integrity")).to_have_text("CHAIN VERIFIED")
    expect(page.locator('[data-step="4"]')).to_have_attribute("aria-current","step")
    page.reload()
    expect(page.locator("#receipt")).to_contain_text("Verified local artifact")
    expect(page.locator('[data-step="4"]')).to_have_attribute("aria-current","step")
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"), page.evaluate("({width:innerWidth,scroll:document.documentElement.scrollWidth,offenders:[...document.querySelectorAll('body *')].filter(e=>e.getBoundingClientRect().right>innerWidth+1).slice(0,8).map(e=>({tag:e.tagName,class:e.className,right:e.getBoundingClientRect().right}))})")
    with page.expect_download() as dl:
        page.get_by_text("Download artifact").click()
    assert dl.value.suggested_filename=="karya-artifact.md"
    assert "# Workshop readiness checklist" in Path(dl.value.path()).read_text(encoding="utf-8")
    expect(page.locator("#cards .is-recommended")).to_have_count(0)
    expect(page.locator("#cards .option:not(:disabled)")).to_have_count(0)
    expect(page.locator("#cards .option:has-text('VERIFIED ROUTE')")).to_have_count(1)

def check_mode_labels(page):
    # All model operations are patched in-process, including failure/Prism fallback.
    actions=demo_candidates("synthetic browser fixture")
    judgments={a.id:{"goal_fit":.7,"needs_context":.1} for a in actions}
    with patch.dict("os.environ",{"SARVAM_API_KEY":"fake-browser-fixture"}), patch("server.sarvam.plan",side_effect=SarvamError("Synthetic insufficient credits")) as plan, patch("server.sarvam.critique",side_effect=SarvamError("Synthetic Prism unavailable")) as critique:
        page.goto(base+"/?advanced=1")
        expect(page.locator("#modeBadge")).to_have_text("NO RESULT")
        expect(page.locator("#mode option[value=live]")).to_be_enabled()
        page.locator("#sampleTe").click()
        expect(page.locator("#goal")).to_have_value(ENGLISH_WORKSHOP_GOAL)
        page.locator("#typedConfirmed").check();page.locator("#plan").click()
        expect(page.locator("#modeBadge")).to_have_text("LOCAL DEMO")
        shot=page.locator("#strategy").screenshot(type="jpeg",quality=65,animations="disabled")
        if len(shot)<180000:
            print("KARYA_DAY2_STRATEGY_JPEG="+base64.b64encode(shot).decode())
        page.locator("#cards .option-top > span:first-child").get_by_text("45-minute workshop agenda",exact=True).click()
        expect(page.locator("#preview")).to_contain_text("Total: 45 minutes")
        preview=page.locator("#approval").screenshot(type="jpeg",quality=75,animations="disabled")
        if len(preview)<180000:
            print("KARYA_ENGLISH_AGENDA_JPEG="+base64.b64encode(preview).decode())
        page.locator("#execute").click()
        expect(page.locator("#receipt")).to_contain_text("Verified local artifact")
        with page.expect_download() as dl:
            page.get_by_text("Download artifact").click()
        agenda=Path(dl.value.path()).read_text(encoding="utf-8")
        assert "Saturday | 15 beginners | Free" in agenda
        assert "Venue: not confirmed." in agenda
        lengths=[int(n) for n in re.findall(r"^- (\d+) minutes:",agenda,re.M)]
        assert lengths==[5,10,20,10] and sum(lengths)==45
        assert "Total: 45 minutes." in agenda
        print("KARYA_DAY2_VERIFIED_AGENDA="+base64.b64encode(agenda.encode()).decode())
        shot=page.locator("#outcome").screenshot(type="jpeg",quality=70,animations="disabled")
        if len(shot)<180000:
            print("KARYA_DAY2_RECEIPT_JPEG="+base64.b64encode(shot).decode())
        page.locator("#mode").select_option("live")
        expect(page.locator("#modeBadge")).to_have_text("LOCAL DEMO")
        page.locator("#typedConfirmed").check();page.locator("#plan").click()
        expect(page.locator("#error")).to_contain_text("Previous result")
        expect(page.locator("#modeBadge")).to_have_text("LOCAL DEMO")
        page.reload()
        expect(page.locator("#modeBadge")).to_have_text("LOCAL DEMO")
        plan.side_effect=None
        plan.return_value=actions
        page.locator("#mode").select_option("live")
        page.locator("#typedConfirmed").check();page.locator("#plan").click()
        expect(page.locator("#modeBadge")).to_have_text("SARVAM 105B")
        page.locator("#mode").select_option("prism")
        expect(page.locator("#modeBadge")).to_have_text("SARVAM 105B")
        page.locator("#typedConfirmed").check();page.locator("#plan").click()
        expect(page.locator("#modeBadge")).to_have_text("105B · NO PRISM")
        expect(page.locator("#reviewWarning")).to_contain_text("without independent Prism review")
        page.reload()
        expect(page.locator("#modeBadge")).to_have_text("105B · NO PRISM")
        critique.side_effect=None
        critique.return_value=judgments
        page.locator("#typedConfirmed").check();page.locator("#plan").click()
        expect(page.locator("#modeBadge")).to_have_text("105B + PRISM")
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1")
        assert plan.call_count==4 and critique.call_count==2
    print("PASS: fixed English workshop agenda, displayed result truthfulness, mocked live failure/success, Prism fallback/review and reload (zero credits)")

def check_voice_controls(page):
    # Fake browser microphone + patched provider operations; no speech quality claim.
    from unittest.mock import patch
    fake_audio=base64.b64encode(b"ID3"+b"\x00"*32).decode()
    with patch.dict("os.environ",{"SARVAM_API_KEY":"fake","KARYA_MAX_CALLS_PER_DAY":"20","KARYA_MAX_VOICE_CALLS_PER_DAY":"6"}), patch("server.voice.transcribe",return_value={"transcript":"Plan 8 workshop sessions tomorrow","language":"en-IN","reply_language":"en-IN","language_probability":.81,"words":[{"text":"Plan","start":0.1,"end":0.5}]}) as stt, patch("server.voice.speak",return_value={"audio":fake_audio,"mime":"audio/mpeg","text":"Mock reply"}) as tts:
        page.goto(base+"/?advanced=1")
        expect(page.locator("#recordVoice")).to_be_enabled()
        expect(page.locator("#transcribeVoice")).to_be_disabled()
        page.locator("#recordVoice").click()
        expect(page.locator("#recordVoice")).to_have_text("Stop recording")
        page.wait_for_timeout(800)
        page.locator("#recordVoice").click()
        expect(page.locator("#transcribeVoice")).to_be_enabled()
        assert stt.call_count==0
        page.locator("#voiceHints summary").click()
        page.locator("#voiceTerms").fill("AI, agenda")
        page.locator("#transcribeVoice").click()
        expect(page.locator("#goal")).to_have_value("Plan 8 workshop sessions tomorrow")
        assert stt.call_count==1 and tts.call_count==0
        assert stt.call_args.args[0]["keyterms"]==["AI","agenda"]
        expect(page.locator("#voiceReview")).to_be_visible()
        expect(page.locator("#voiceNumbers")).to_contain_text("8")
        expect(page.locator("#voiceDetectionScore")).to_contain_text("not transcription accuracy")
        page.locator("#plan").click()
        expect(page.locator("#error")).to_contain_text("Confirm")
        expect(page.locator("#cards .option")).to_have_count(0)
        expect(page.locator("#voiceConfirmed")).to_be_disabled()
        assert page.locator("[data-review]").count()==5
        page.locator("#detailQuantity").select_option("needs_edit")
        page.locator("#plan").click()
        expect(page.locator("#error")).to_contain_text("Confirm")
        page.locator("#goal").fill("Plan 9 workshop sessions tomorrow")
        expect(page.locator("#voiceConfirmed")).not_to_be_checked()
        expect(page.locator("#voiceNumbers")).to_contain_text("9")
        page.locator("#plan").click()
        expect(page.locator("#error")).to_contain_text("Confirm")
        assert all(el.input_value()=="" for el in page.locator("[data-review]").all())
        for el in page.locator("[data-review]").all():el.select_option("verified")
        expect(page.locator("#criticalProgress")).to_contain_text("5 of 5")
        page.locator("#voiceConfirmed").check()
        page.locator("#plan").click()
        expect(page.locator("#cards .option")).to_have_count(3)
        expect(page.locator("#speakReply")).to_be_enabled()
        page.locator("#cards .option").first.click()
        page.locator("#goal").fill("Plan 10 workshop sessions tomorrow")
        page.locator("#execute").click()
        expect(page.locator("#error")).to_contain_text("current goal changed")
        expect(page.locator("#outcome")).not_to_be_visible()
        page.locator("#goal").fill("Plan 9 workshop sessions tomorrow")
        for el in page.locator("[data-review]").all():el.select_option("verified")
        page.locator("#voiceConfirmed").check()
        page.locator("#detailBudget").select_option("not_applicable")
        expect(page.locator("#voiceConfirmed")).not_to_be_checked()
        page.locator("#voiceConfirmed").check()
        page.locator("#execute").click()
        expect(page.locator("#error")).to_contain_text("current goal changed")
        page.locator("#detailBudget").select_option("verified")
        page.locator("#voiceConfirmed").check()
        page.locator("#speakReply").click()
        expect(page.locator("#voiceAudio")).to_be_visible()
        assert tts.call_count==1
        page.locator("#speakReply").click()
        assert tts.call_count==1, "Replay consumed another API attempt"
        expect(page.locator("#outcome")).not_to_be_visible()
        page.reload()
        expect(page.locator("#voiceReview")).to_be_visible()
        expect(page.locator("#voiceConfirmed")).to_be_checked()
        expect(page.locator("#criticalProgress")).to_contain_text("5 of 5")
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1")
    print("PASS: voice controls, optional keyterms, explicit review gate, edit reset, mock result speech, cached replay; no credits")

def check_reviewed_workshop(page):
    from scripts.structured_workshop import demo_workshop
    # Local demo test uses dynamic reviewed facts, not the old fixed 15/45 fixture.
    page.goto(base+"/?advanced=1")
    page.locator("#goal").fill("Tuesday free workshop agenda for 24 people, 60 minutes. Venue not confirmed.")
    page.locator("#workshopUse").check()
    page.locator("#workshopDay").select_option("Tuesday")
    page.locator("#workshopCount").fill("24")
    page.locator("#workshopMinutes").fill("60")
    page.locator("#workshopLang").select_option("en-IN")
    page.locator("#workshopFree").check();page.locator("#workshopUnknown").check()
    page.locator("#typedConfirmed").check();page.locator("#plan").click()
    expect(page.locator("#error")).to_contain_text("confirm")
    page.locator("#workshopConfirmed").check()
    page.locator("#typedConfirmed").check();page.locator("#plan").click()
    expect(page.locator("#cards .option")).to_have_count(2)
    page.locator("#cards .option").filter(has_text="Workshop agenda").first.click()
    expect(page.locator("#preview")).to_contain_text("24 people")
    expect(page.locator("#preview")).to_contain_text("60 minutes")
    page.locator("#workshopCount").fill("25")
    expect(page.locator("#workshopConfirmed")).not_to_be_checked()
    page.locator("#execute").click()
    expect(page.locator("#error")).to_contain_text("current goal changed")
    expect(page.locator("#outcome")).not_to_be_visible()
    page.reload()
    expect(page.locator("#workshopCount")).to_have_value("24")
    expect(page.locator("#workshopConfirmed")).to_be_checked()
    page.locator("#cards .option").filter(has_text="Workshop agenda").first.click()
    page.locator("#execute").click()
    expect(page.locator("#receipt")).to_contain_text("Verified local artifact")
    with page.expect_download() as dl:page.get_by_text("Download artifact").click()
    content=Path(dl.value.path()).read_text()
    assert all(x in content for x in ("Tuesday","24 people","60 minutes","User-reviewed facts"))
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1")
    # Mock actual provider boundary for the selected structured route.
    with patch.dict("os.environ",{"SARVAM_API_KEY":"fake"}),patch("scripts.structured_workshop.request_workshop",side_effect=lambda record,key,goal:demo_workshop(record)) as planner,patch("server.sarvam.plan") as general:
        page.reload()
        expect(page.locator("#mode option[value=live]")).to_be_enabled()
        page.locator("#mode").select_option("live")
        page.locator("#typedConfirmed").check();page.locator("#plan").click()
        expect(page.locator("#modeBadge")).to_have_text("SARVAM 105B")
        expect(page.locator("#cards .option")).to_have_count(2)
        planner.assert_called_once();general.assert_not_called()
    print("PASS: actual browser structured workshop fields, stale review gate, local verified download and mocked structured live routing; zero credits")

with tempfile.TemporaryDirectory() as data:
    server=make_server(0,data)
    t=threading.Thread(target=server.serve_forever,daemon=True);t.start()
    base=f"http://127.0.0.1:{server.server_address[1]}"
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(headless=True,executable_path=os.getenv("KARYA_BROWSER_EXECUTABLE") or None,args=["--use-fake-device-for-media-stream","--use-fake-ui-for-media-stream"])
            for name,w,h in (("mobile",390,844),("desktop",1366,900)):
                page=browser.new_page(viewport={"width":w,"height":h})
                errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
                check_mobile(page)
                assert not errors, errors
                print(f"PASS: {name} ({w}x{h}) plan, approval, recovery, verification, persistence and download")
                if name == "mobile":
                    page.evaluate("window.scrollTo(0,0)")
                    screenshot=page.screenshot(type="jpeg",quality=65,full_page=True,animations="disabled")
                    if len(screenshot)<180000:
                        # Synthetic fixture only. Log-based evidence avoids artifact storage fees.
                        print("KARYA_SYNTHETIC_MOBILE_JPEG="+base64.b64encode(screenshot).decode())
                page.close()
                page=browser.new_page(viewport={"width":w,"height":h})
                check_reviewed_workshop(page)
                page.close()
            page=browser.new_page(viewport={"width":390,"height":844})
            check_mode_labels(page)
            page.close()
            page=browser.new_page(viewport={"width":390,"height":844})
            check_voice_controls(page)
            page.close()
            browser.close()
    finally:
        server.shutdown();server.server_close()
