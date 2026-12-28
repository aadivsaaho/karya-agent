"""Browser proof of uncertainty-aware local approval; no provider calls."""
import os, tempfile, threading, json
from playwright.sync_api import sync_playwright, expect
from server import make_server
from engine import demo_candidates
from unittest.mock import patch

GOAL='Prepare a realistic study agenda for an exam whose date is unknown.'
EDITED='Prepare a realistic study agenda for an exam whose date and venue are unknown.'
LABEL='I understand this draft may need more information.'
WARNING='Saved as a draft with possible missing information. Verify the remaining details before relying on it.'

def mock_critique(goal,actions,key):
    return {a.id:{'goal_fit':0.8,'needs_context':0.6 if a.id=='0' else 0.59} for a in actions}

with tempfile.TemporaryDirectory() as root, patch.dict(os.environ,{'SARVAM_API_KEY':'dummy','KARYA_MAX_CALLS_PER_DAY':'50'}), patch('sarvam.plan',side_effect=lambda goal,key:demo_candidates(goal)) as planner, patch('sarvam.critique',side_effect=mock_critique) as prism:
    server=make_server(0,root);threading.Thread(target=server.serve_forever,daemon=True).start()
    base=f'http://127.0.0.1:{server.server_address[1]}'
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(headless=True,executable_path=os.getenv('KARYA_BROWSER_EXECUTABLE') or None)
            for size,lang,script in [((390,844),'en','roman'),((390,844),'te','native'),((1366,900),'hi','native')]:
                page=browser.new_page(viewport={'width':size[0],'height':size[1]});errors=[];executions=[]
                page.on('pageerror',lambda e:errors.append(str(e)))
                page.on('request',lambda r:executions.append(r.post_data_json) if r.method=='POST' and r.url.endswith('/api/execute') else None)
                page.goto(base);expect(page.locator('#mode option[value=prism]')).to_be_enabled()
                page.locator('#introLang').select_option(lang)
                if lang!='en':page.locator('[data-intro-script="'+script+'"]').click()
                page.locator('.hero-cta').click()
                page.locator('#mode').evaluate("el=>{el.value='prism';el.dispatchEvent(new Event('change'))}")
                page.locator('#goal').fill(GOAL);page.locator('#typedConfirmed').check()
                with page.expect_response(lambda r:r.url.endswith('/api/plan')) as planned:page.locator('#plan').click()
                run=planned.value.json()
                # IDs in the JSON are matched to actual rendered option order, independent of ranking.
                def route(run,aid):
                    index=next(i for i,o in enumerate(run['options']) if o['id']==aid)
                    page.locator('#cards .option').nth(index).click()
                route(run,'0')
                panel=page.locator('#contextAcknowledgement');check=page.locator('#contextAcknowledged');button=page.locator('#execute')
                expect(panel).to_be_visible();expect(check).not_to_be_checked();expect(button).to_be_disabled()
                translated=page.evaluate("KaryaLocale.translated("+json.dumps(LABEL)+")")
                expect(panel.locator('strong')).to_have_text(translated)
                if lang!='en':assert translated!=LABEL
                check.check();expect(button).to_be_enabled()
                page.locator('#backToWelcome').click();route(run,'1')
                expect(panel).to_be_hidden();expect(button).to_be_enabled()
                page.locator('#backToWelcome').click();route(run,'0')
                expect(panel).to_be_visible();expect(check).not_to_be_checked();expect(button).to_be_disabled()
                check.check();page.locator('#editTask').click()
                page.locator('#goal').fill(EDITED);expect(page.locator('#typedConfirmed')).not_to_be_checked()
                page.locator('#typedConfirmed').check()
                with page.expect_response(lambda r:r.url.endswith('/api/plan')) as replanned:page.locator('#plan').click()
                fresh=replanned.value.json();assert fresh['id']!=run['id']
                route(fresh,'0');expect(check).not_to_be_checked();expect(button).to_be_disabled()
                check.check();expect(button).to_be_enabled()
                with page.expect_response(lambda r:r.url.endswith('/api/execute')) as executed:button.click()
                saved=executed.value.json();expect(page.locator('#outcome')).to_be_visible()
                assert saved['events'][1]['meta']['context_acknowledged'] is True and saved['valid_chain']
                assert len(executions)==1 and executions[0]['context_acknowledged'] is True
                translated_warning=page.evaluate("KaryaLocale.translated("+json.dumps(WARNING)+")")
                expect(page.locator('#receipt .warning')).to_have_text(translated_warning)
                expect(page.locator('#receipt .success button')).to_have_count(4)
                page.locator('#backToWelcome').click();expect(panel).to_be_hidden();expect(button).to_be_enabled()
                button.click();expect(page.locator('#outcome')).to_be_visible();assert len(executions)==1
                assert not errors,errors;page.close()
            assert planner.call_count==prism.call_count==6,(planner.call_count,prism.call_count)
            browser.close()
            print('Context acknowledgment browser paths pass: English mobile, Telugu mobile, Hindi desktop; no extra execute or model calls.')
    finally:
        server.shutdown();server.server_close()
