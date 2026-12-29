import json, tempfile, threading, unittest, base64
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from pathlib import Path
from unittest.mock import patch
from engine import ENGLISH_WORKSHOP_GOAL, TELUGU_WORKSHOP_GOAL, Action, rank, validate_candidates, demo_candidates, append_event, verify_chain, probability, apply_critique
from server import Store, make_server
from sarvam import plan,critique,SarvamError,parse_plan_response,PLAN_FORMAT

class EngineTests(unittest.TestCase):
    def test_demo_valid(self):
        self.assertEqual(len(demo_candidates("Prepare my presentation")),3)
    def test_telugu_fixed_sample(self):
        options=demo_candidates(TELUGU_WORKSHOP_GOAL)
        agenda=next(x for x in options if x.tool=="markdown")
        import re
        self.assertEqual(sum(map(int,re.findall(r"^- (\d+) నిమిషాలు:",agenda.content,re.M))),45)
        self.assertIn("15 మంది",agenda.content)
        self.assertIn("ఉచితం",agenda.content)
        self.assertIn("వేదిక: ఇంకా ఖరారు కాలేదు",agenda.content)
        self.assertIn("AI కాదు",agenda.caveat)
        self.assertIn("Template only",demo_candidates(TELUGU_WORKSHOP_GOAL+" changed")[0].caveat)
    def test_english_workshop_sample(self):
        options=demo_candidates(ENGLISH_WORKSHOP_GOAL)
        agenda=next(x for x in options if x.tool=="markdown")
        import re
        self.assertEqual(sum(map(int,re.findall(r"^- (\d+) minutes:",agenda.content,re.M))),45)
        self.assertIn("15 beginners",agenda.content)
        self.assertIn("Venue: not confirmed.",agenda.content)
        self.assertIn("not AI",agenda.caveat)
        self.assertFalse(any("\u0c00"<=c<="\u0c7f" for c in agenda.content))
    def test_review_effort_is_not_event_duration(self):
        from dataclasses import replace
        from sarvam import SCHEMA
        opts=demo_candidates(ENGLISH_WORKSHOP_GOAL)
        agenda=opts[0]
        self.assertEqual(agenda.minutes,3)
        self.assertIn("Total: 45 minutes.",agenda.content)
        self.assertEqual(rank(opts)[0]["id"],agenda.id)
        changed=[replace(agenda,minutes=45),*opts[1:]]
        self.assertNotEqual(rank(changed)[0]["id"],agenda.id)
        self.assertEqual(changed[0].content,agenda.content)
        self.assertIn("NOT the duration of the activity",SCHEMA)
        fields=PLAN_FORMAT["json_schema"]["schema"]["properties"]["candidates"]["items"]["properties"]
        self.assertIn("NOT the duration",fields["minutes"]["description"])
    def test_single_call_quality_oracle(self):
        from scripts.plan_live_validation import check_agenda
        from dataclasses import replace
        actions=demo_candidates(ENGLISH_WORKSHOP_GOAL)[:2]
        self.assertEqual(check_agenda(actions).tool,"markdown")
        for bad in ("...","Saturday | 15 beginners | Free. Venue: not confirmed. Total: 45 minutes.",
                    actions[0].content.replace("20 minutes","21 minutes"),
                    actions[0].content.replace("Venue: not confirmed.","Venue: confirmed.")):
            with self.assertRaises(ValueError): check_agenda([replace(actions[0],content=bad),actions[1]])
    def test_single_call_oracle_accepts_equivalent_headcount_but_not_wrong_count(self):
        from scripts.plan_live_validation import check_agenda
        from dataclasses import replace
        a,b=demo_candidates(ENGLISH_WORKSHOP_GOAL)[:2]
        for phrase in ("15 beginner college students","fifteen beginners","15 attendees","15 college students"):
            self.assertEqual(check_agenda([replace(a,content=a.content.replace("15 beginners",phrase)),b]).tool,"markdown")
        for phrase in ("14 beginners","150 students","15 minutes","15-20 students"):
            with self.assertRaisesRegex(ValueError,"headcount not verified"):
                check_agenda([replace(a,content=a.content.replace("15 beginners",phrase)),b])
        with self.assertRaisesRegex(ValueError,"day not verified"):
            check_agenda([replace(a,content=a.content.replace("Saturday","Sunday")),b])
    def test_telugu_voice_validation_facts_and_stage_gating(self):
        from scripts.telugu_voice_validation import SCRIPT,LANG,fact_issues,agenda_issues,run
        from unittest.mock import Mock
        from dataclasses import replace
        a,b=demo_candidates(TELUGU_WORKSHOP_GOAL)[:2]
        self.assertEqual(fact_issues(SCRIPT),[])
        self.assertEqual(fact_issues(SCRIPT.replace("పదిహేను","౧౫").replace("నలభై ఐదు","౪౫")),[])
        self.assertEqual(agenda_issues(a.content),[])
        self.assertIn("headcount",fact_issues(SCRIPT.replace("పదిహేను","పద్నాలుగు")))
        self.assertIn("day",fact_issues(SCRIPT.replace("శనివారం","ఆదివారం")))
        self.assertIn("unknown_venue",fact_issues(SCRIPT.replace("ఇంకా ఖరారు కాలేదు","ఖరారైంది")))
        self.assertIn("free_budget",fact_issues(SCRIPT.replace("ఉచిత","ఉచితం కాదు")))
        self.assertIn("agenda_time_blocks",agenda_issues(a.content.replace("20 నిమిషాలు","21 నిమిషాలు")))
        tts=Mock(return_value="fake-audio"); duration=Mock(return_value=9.5)
        stt=Mock(return_value={"transcript":SCRIPT.replace("పదిహేను","పద్నాలుగు"),"language":LANG,"reply_language":LANG})
        planner=Mock(return_value=[a,b])
        with self.assertRaisesRegex(ValueError,"Saaras critical facts"):run("fake",tts,stt,planner,duration)
        tts.assert_called_once();stt.assert_called_once();planner.assert_not_called()
        for m in (tts,stt,planner):m.reset_mock()
        stt.return_value={"transcript":SCRIPT,"language":LANG,"reply_language":LANG}
        run("fake",tts,stt,planner,duration)
        tts.assert_called_once();stt.assert_called_once();planner.assert_called_once()
        self.assertTrue(planner.call_args.args[0].startswith(SCRIPT))
        for m in (tts,stt,planner):m.reset_mock()
        duration.return_value=21
        with self.assertRaisesRegex(ValueError,"duration"):run("fake",tts,stt,planner,duration)
        tts.assert_called_once();stt.assert_not_called();planner.assert_not_called()
    def test_agenda_blocks_conventional_formats_across_languages(self):
        from scripts.agenda_blocks import verify_agenda_minutes
        values=[
          "- 5 minutes: Intro\n- 10 minutes: Demo\n- 20 minutes: Practice\n- 10 minutes: Q&A\n- Total: 45 minutes",
          "1. **5 minutes:** Intro\n2. Demo (10 minutes)\n3. Practice (20 minutes)\n4. Q&A (10 minutes)",
          "| పరిచయం | ౫ నిమిషాలు |\n| డెమో | పది నిమిషాలు |\n| అభ్యాసం | ఇరవై నిమిషాలు |\n| ప్రశ్నలు | 10 నిమిషాలు |\n| మొత్తం | 45 నిమిషాలు |",
          "- परिचय (पाँच मिनट)\n- 10 मिनट: डेमो\n- 20 मिनट: अभ्यास\n- दस मिनट: सवाल\n- कुल 45 मिनट"
        ]
        for text in values:
            with self.subTest(text=text):self.assertEqual(verify_agenda_minutes(text),(True,{"blocks":4,"minutes_sum":45}))
        for bad in ("- Total: 45 minutes", "- 0-5 minutes: intro\n- 5-15 minutes: demo\n- 15-45 minutes: practice",
                    "- 5 minutes: Intro\n- 10 minutes: Demo\n- 21 minutes: Practice\n- 10 minutes: Q&A",
                    "- 5 minutes\n- 10 minutes\n- 30 minutes", "- 5 minutes: Intro (10 minutes)\n- 20 minutes: Practice\n- 10 minutes: Questions"):
            with self.subTest(bad=bad):self.assertFalse(verify_agenda_minutes(bad)[0])
    def test_telugu_plan_retry_only_one_call_and_would_not_accept_wrong_sum(self):
        from scripts.telugu_plan_retry import run
        from unittest.mock import Mock
        from dataclasses import replace
        a,b=demo_candidates(TELUGU_WORKSHOP_GOAL)[:2]
        m=Mock(return_value=[a,b]);run("fake",m);m.assert_called_once()
        m=Mock(return_value=[replace(a,content=a.content.replace("20 నిమిషాలు","22 నిమిషాలు")),b])
        with self.assertRaisesRegex(ValueError,"minutes_sum=47"):run("fake",m)
        m.assert_called_once()
    def test_hindi_english_preflight_and_three_stage_gate(self):
        from scripts.voice_goal_validation import PROFILES,fact_issues,run,synthesize
        from unittest.mock import Mock
        from io import BytesIO
        from dataclasses import replace
        import base64
        hindi=PROFILES["hi-IN"]["script"]
        english=PROFILES["en-IN"]["script"]
        hi_content="शनिवार | 15 प्रतिभागी | मुफ्त | 45 मिनट | स्थान अभी तय नहीं है\n# वर्कशॉप एजेंडा\n1. **5 मिनट:** परिचय\n2. डेमो (10 मिनट)\n3. अभ्यास (20 मिनट)\n4. सवाल (10 मिनट)"
        a,b=demo_candidates(ENGLISH_WORKSHOP_GOAL)[:2]
        hi=[replace(a,title="वर्कशॉप एजेंडा",content=hi_content),replace(b,title="तैयारी सूची",content="स्थान और उपकरण तय करें।")]
        en=[a,b]
        for lang,goal,actions in (("hi-IN",hindi,hi),("en-IN",english,en)):
            with self.subTest(lang=lang):
                self.assertEqual(fact_issues(goal,lang),[])
                self.assertEqual(fact_issues(actions[0].content,lang),[])
                requests=[]
                def opener(req,timeout):
                    payload=json.loads(req.data);requests.append(payload)
                    self.assertEqual(payload["language_code"],lang);self.assertEqual(payload["model"],"bulbul:v3")
                    self.assertEqual(payload["speech_sample_rate"],16000)
                    self.assertEqual(payload["text"],goal)
                    return BytesIO(json.dumps({"audios":[base64.b64encode(b"ID3"+b"x"*30).decode()]}).encode())
                synthesize(lang,"fake",opener);self.assertEqual(len(requests),1)
                tts=Mock(return_value="synthetic");stt=Mock(return_value={"transcript":goal,"language":lang,"reply_language":lang})
                planner=Mock(return_value=actions);duration=Mock(return_value=8.0)
                run(lang,"fake",tts,stt,planner,duration)
                tts.assert_called_once();stt.assert_called_once();planner.assert_called_once()
                self.assertTrue(planner.call_args.args[0].startswith(goal))
                # A missing/incorrect fact blocks model calls, even if TTS succeeded.
                for m in (tts,stt,planner):m.reset_mock()
                stt.return_value={"transcript":goal.replace("पंद्रह","चौदह").replace("fifteen","fourteen"),"language":lang,"reply_language":lang}
                with self.assertRaisesRegex(ValueError,"headcount"):run(lang,"fake",tts,stt,planner,duration)
                planner.assert_not_called()
                for m in (tts,stt,planner):m.reset_mock()
                duration.return_value=21
                with self.assertRaisesRegex(ValueError,"duration|20-second"):run(lang,"fake",tts,stt,planner,duration)
                stt.assert_not_called();planner.assert_not_called()
        self.assertEqual(fact_issues(hindi.replace("पंद्रह","१५").replace("पैंतालीस","४५"),"hi-IN"),[])
        self.assertEqual(fact_issues(hindi.replace("पंद्रह लोगों","15 शुरुआती विद्यार्थी"),"hi-IN"),[])
        self.assertEqual(fact_issues(hindi.replace("मुफ्त","0 रुपये").replace("जगह अभी तय नहीं है","वेन्यू अभी मालूम नहीं"),"hi-IN"),[])
        from scripts.agenda_blocks import verify_agenda_minutes
        self.assertEqual(verify_agenda_minutes("• ५ मिनिट: परिचय\n• 10 मिनट: डेमो\n• 20 मिनट: अभ्यास\n• 10 मिनट: सवाल"),(True,{"blocks":4,"minutes_sum":45}))
        self.assertIn("free_budget",fact_issues(hindi.replace("मुफ्त","मुफ्त नहीं"),"hi-IN"))
        self.assertIn("unknown_venue",fact_issues(hindi.replace("जगह अभी तय नहीं है","जगह तय है"),"hi-IN"))
        self.assertEqual(fact_issues(english.replace("fifteen people","15 beginner college students"),"en-IN"),[])
        self.assertIn("headcount",fact_issues(english.replace("fifteen people","15 minutes"),"en-IN"))
    def test_reviewed_day_header_never_overwrites_contradictory_weekday(self):
        from scripts.voice_goal_validation import reviewed_day_artifact,fact_issues,PROFILES
        from scripts.hindi_plan_retry import run
        from dataclasses import replace
        from unittest.mock import Mock
        a,b=demo_candidates(ENGLISH_WORKSHOP_GOAL)[:2]
        record={"day":"Saturday","confirmed":True}
        for body in ("शनि वार | 15 लोग","सैटरडे | 15 लोग","Saturday | 15 people"):
            self.assertNotIn("day",fact_issues(body,"hi-IN"))
        with self.assertRaisesRegex(ValueError,"not confirmed"):
            reviewed_day_artifact(a,"en-IN",{"day":"Saturday","confirmed":False})
        for lang,wrong in (("hi-IN","रविवार"),("hi-IN","शनिवार नहीं"),("en-IN","Friday"),("en-IN","not on Saturday")):
            wrong_action=replace(a,title="Agenda",content=wrong)
            with self.assertRaisesRegex(ValueError,"Contradictory weekday"):
                reviewed_day_artifact(wrong_action,lang,record)
        hi=replace(a,title="वर्कशॉप एजेंडा",content="# वर्कशॉप एजेंडा\n15 लोग | मुफ्त | 45 मिनट | जगह अभी तय नहीं है\n- 5 मिनट: परिचय\n- 10 मिनट: डेमो\n- 20 मिनट: अभ्यास\n- 10 मिनट: सवाल")
        out,added=reviewed_day_artifact(hi,"hi-IN",record)
        self.assertTrue(added);self.assertIn("दिन शनिवार",out.content);self.assertTrue(out.content.endswith(hi.content))
        # An actual missing day can be rendered from the independently confirmed
        # test record, but a wrong day or other missing fact never gets a pass.
        other=replace(b,title="तैयारी सूची",content="सामग्री और स्थान की तैयारी करें।")
        planner=Mock(return_value=[hi,other]);run("fake",planner);planner.assert_called_once()
        planner=Mock(return_value=[replace(hi,content=hi.content+"\nरविवार को कार्यक्रम होगा।"),other])
        with self.assertRaisesRegex(ValueError,"Contradictory weekday"):run("fake",planner)
        planner.assert_called_once()
        planner=Mock(return_value=[replace(hi,content=hi.content.replace("20 मिनट","21 मिनट")),other])
        with self.assertRaisesRegex(ValueError,"minutes_sum=46"):run("fake",planner)
        planner.assert_called_once()
    def test_reviewed_fixture_fact_provenance_and_conflicts(self):
        from scripts.voice_goal_validation import reviewed_fact_artifact,review_fixture_transcript,PROFILES,FIXTURE_FACTS,fact_issues
        from scripts.hindi_plan_retry import run
        from dataclasses import replace
        from unittest.mock import Mock
        a,b=demo_candidates(ENGLISH_WORKSHOP_GOAL)[:2]
        hi=replace(a,title="वर्कशॉप एजेंडा",content="# वर्कशॉप एजेंडा\nमुफ्त | 45 मिनट | जगह अभी तय नहीं है\n- 5 मिनट: परिचय\n- 10 मिनट: डेमो\n- 20 मिनट: अभ्यास\n- 10 मिनट: सवाल")
        en=replace(a,title="Workshop agenda",content="# Workshop agenda\nFree | 45 minutes | Venue not confirmed\n- 5 minutes: Introductions\n- 10 minutes: Demo\n- 20 minutes: Practice\n- 10 minutes: Questions")
        for lang,base,day,count,bad in (
            ("hi-IN",hi,"शनिवार","15 लोग",("14 लोग","चौदह विद्यार्थी","प्रतिभागी: १६","लगभग 15 लोग","15 लोग नहीं","14-15 लोग","रविवार","मुफ्त नहीं","प्रवेश शुल्क: ₹100","जगह तय है")),
            ("en-IN",en,"Saturday","15 participants",("14 people","fourteen students","headcount: 16","about 15 attendees","not 15 people","14–15 people","Sunday","not free","registration fee: 100","venue confirmed"))):
            record=review_fixture_transcript(PROFILES[lang]["script"],lang)
            self.assertEqual(record,FIXTURE_FACTS)
            for conflict in bad:
                with self.assertRaisesRegex(ValueError,"Saaras critical facts"):
                    review_fixture_transcript(PROFILES[lang]["script"]+"\n"+conflict,lang)
            with self.assertRaisesRegex(ValueError,"not confirmed"):
                reviewed_fact_artifact(base,lang,{**record,"confirmed":False})
            for append,expected in (("",["day","headcount"]),(day,["headcount"]),(count,["day"]),(day+" | "+count,[])):
                draft=replace(base,content=base.content+"\n"+append)
                out,provenance=reviewed_fact_artifact(draft,lang,record)
                self.assertEqual(provenance,expected)
                self.assertEqual(fact_issues(out.content,lang),[])
                self.assertTrue(out.content.endswith(draft.content))
                if not expected:self.assertEqual(out,draft)
            for conflict in bad:
                for field in ("title","content"):
                    with self.subTest(lang=lang,conflict=conflict,field=field):
                        draft=replace(base,**{field:getattr(base,field)+"\n"+day+" | "+count+" | "+conflict})
                        with self.assertRaisesRegex(ValueError,"Contradictory"):
                            reviewed_fact_artifact(draft,lang,record)
        # Success at this layer is not a claim that the model supplied missing
        # facts. The same plan retry entry point still requires useful minutes
        # and all other independent facts, and actually verifies the artifact.
        checklist=replace(b,title="तैयारी सूची",content="स्थान और सामग्री की तैयारी करें।")
        planner=Mock(return_value=[hi,checklist]);run("fake",planner);planner.assert_called_once()
        for faulty in (hi.content.replace("मुफ्त",""),hi.content.replace("20 मिनट","21 मिनट"),"# वर्कशॉप एजेंडा"):
            planner=Mock(return_value=[replace(hi,content=faulty),checklist])
            with self.assertRaisesRegex(ValueError,"Agenda not verified"):
                run("fake",planner)
            planner.assert_called_once()

    def test_structured_reviewed_workshop_one_call_and_approval(self):
        from dataclasses import replace
        from io import BytesIO
        from unittest.mock import Mock
        from scripts.structured_workshop import ReviewedWorkshop,FORMAT,compose,request_workshop
        from scripts.hindi_structured_validation import run
        from scripts.voice_goal_validation import PROFILES,fact_issues,explicit_count_conflicts
        import copy
        score={"p":.8,"benefit":.9,"minutes":3,"risk":.1}
        hi={"agenda":[{"activity":"लक्ष्य और परिचय","minutes":10},{"activity":"उदाहरण और 3 लोगों के समूह में अभ्यास","minutes":25},{"activity":"सवाल और अगले कदम","minutes":10}],"checklist":["उदाहरण तैयार करें","सामग्री की सूची बनाएं","जगह की पुष्टि करें"],"agenda_scores":score,"checklist_scores":score}
        en={**hi,"agenda":[{"activity":"Introductions and goals","minutes":10},{"activity":"Practice in groups of 3 people","minutes":25},{"activity":"Questions and wrap-up","minutes":10}],"checklist":["Prepare examples","List materials","Confirm venue"]}
        for lang,payload in (("hi-IN",hi),("en-IN",en)):
            rec=ReviewedWorkshop.from_synthetic_transcript(PROFILES[lang]["script"],lang)
            actions,timing=compose(payload,rec)
            self.assertEqual(timing,{"blocks":3,"minutes_sum":45})
            self.assertEqual(fact_issues(actions[0].content,lang),[])
            self.assertIn(rec.header(),actions[0].content);self.assertIn(rec.header(),actions[1].content)
            for row in payload["agenda"]:self.assertIn(row["activity"],actions[0].content)
            for item in payload["checklist"]:self.assertIn(item,actions[1].content)
            with self.assertRaises(ValueError):compose(payload,replace(rec,confirmed=False))
            if lang=="hi-IN":
                self.assertFalse(explicit_count_conflicts("प्रतिभागी: 15 लोग। अभ्यास: 3 लोगों के समूह।",lang))
                self.assertTrue(explicit_count_conflicts("प्रतिभागी: 12 लोग। अभ्यास: 3 लोगों के समूह।",lang))
            else:
                self.assertFalse(explicit_count_conflicts("Participants: 15 people; practice in groups of 3 people",lang))
                self.assertTrue(explicit_count_conflicts("Participants: 12 people; practice in groups of 3 people",lang))
            for invalid in (True,0,-1,1.5,"25",26):
                bad=copy.deepcopy(payload);bad["agenda"][1]["minutes"]=invalid
                with self.assertRaises(ValueError):compose(bad,rec)
            for invalid in ("TBD","activity 1","गतिविधि 1","Friday" if lang=="en-IN" else "रविवार","20 people" if lang=="en-IN" else "20 लोग","fee ₹100" if lang=="en-IN" else "प्रवेश शुल्क ₹100","venue confirmed" if lang=="en-IN" else "जगह तय है","15 minutes" if lang=="en-IN" else "15 मिनट"):
                bad=copy.deepcopy(payload);bad["agenda"][0]["activity"]=invalid
                with self.assertRaises(ValueError):compose(bad,rec)
            bad=copy.deepcopy(payload);bad["checklist"][1]=bad["checklist"][0]
            with self.assertRaises(ValueError):compose(bad,rec)
            bad=copy.deepcopy(payload);bad["agenda"][0]["unexpected"]=1
            with self.assertRaises(ValueError):compose(bad,rec)
            def transport(req,timeout):
                body=json.loads(req.data)
                self.assertEqual(body["response_format"],FORMAT)
                self.assertEqual(body["reasoning_effort"],"none")
                self.assertEqual(body["max_tokens"],2200)
                self.assertFalse(body["stream"])
                envelope={"choices":[{"finish_reason":"stop","message":{"content":json.dumps(payload,ensure_ascii=False)}}]}
                return BytesIO(json.dumps(envelope).encode())
            mock=Mock(side_effect=transport)
            fetched,meta=request_workshop(rec,"fake",mock)
            self.assertEqual(fetched,actions);self.assertEqual(meta,timing);mock.assert_called_once()
        rec=ReviewedWorkshop.from_synthetic_transcript(PROFILES["hi-IN"]["script"],"hi-IN")
        planner=Mock(return_value=compose(hi,rec))
        run("fake",planner);planner.assert_called_once()

    def test_hindi_structured_uninterrupted_voice_three_stage_gate(self):
        from unittest.mock import Mock
        from scripts.hindi_structured_voice_validation import run
        from scripts.structured_workshop import compose
        from scripts.voice_goal_validation import PROFILES
        source=PROFILES["hi-IN"]["script"]
        score={"p":.8,"benefit":.9,"minutes":3,"risk":.1}
        model={"agenda":[{"activity":"लक्ष्य और परिचय","minutes":10},{"activity":"उदाहरण और अभ्यास","minutes":25},{"activity":"सवाल और अगले कदम","minutes":10}],"checklist":["उदाहरण तैयार करें","सामग्री की सूची बनाएं","जगह की पुष्टि करें"],"agenda_scores":score,"checklist_scores":score}
        for transcript,seconds,language,error in [(source,7,"hi-IN",None),(source,21,"hi-IN","clip limit"),(source.replace("पंद्रह","चौदह"),7,"hi-IN","headcount"),(source.replace("शनिवार","रविवार"),7,"hi-IN","day"),(source.replace("मुफ्त",""),7,"hi-IN","free_budget"),(source,7,"en-IN","language mismatch")]:
            tts=Mock(return_value="synthetic-audio");stt=Mock(return_value={"transcript":transcript,"language":language,"reply_language":language});planner=Mock(side_effect=lambda reviewed,key:compose(model,reviewed));duration=Mock(return_value=seconds)
            if error:
                with self.assertRaisesRegex(ValueError,error):run("fake",tts,stt,planner,duration)
                planner.assert_not_called()
                if seconds>20:stt.assert_not_called()
                else:stt.assert_called_once()
            else:
                run("fake",tts,stt,planner,duration)
                stt.assert_called_once();planner.assert_called_once()
                self.assertTrue(planner.call_args.args[0].confirmed)
            tts.assert_called_once()
    def test_telugu_and_english_structured_full_voice_preflight(self):
        from unittest.mock import Mock
        from scripts.hindi_structured_voice_validation import run
        from scripts.structured_workshop import compose,ReviewedWorkshop,request_workshop,FORMAT
        from scripts.voice_goal_validation import PROFILES,fact_issues,explicit_count_conflicts,synthesize
        from io import BytesIO
        import base64,copy
        score={"p":.8,"benefit":.9,"minutes":3,"risk":.1}
        samples=[
          ("te-IN",["లక్ష్యం మరియు పరిచయం","చిన్న కోడ్ ఉదాహరణ, 3 మంది చొప్పున బృందాలుగా ప్రాక్టీస్","ప్రశ్నలు మరియు తదుపరి అడుగులు"],["ఉదాహరణ సిద్ధం చేయండి","పరికరాలు సిద్ధం చేయండి","వేదికను నిర్ధారించండి"],["14 మంది","పద్నాలుగు మంది","సుమారు 15 మంది","15 మంది కాదు","ఆదివారం","ఉచితం కాదు","ప్రవేశ రుసుము: ₹100","వేదిక ఖరారు అయింది"],"పదిహేను","పద్నాలుగు","శనివారం","ఆదివారం","ఉచిత"),
          ("en-IN",["Introduce workshop goals","Practice in groups of 3 people","Questions and next steps"],["Prepare examples","Check equipment","Confirm venue"],["14 people","fourteen people","about 15 people","not 15 people","Sunday","not free","entry fee: ₹100","venue confirmed"],"fifteen","fourteen","Saturday","Sunday","free")]
        for lang,activities,items,conflicts,count,wrongcount,day,wrongday,free in samples:
            source=PROFILES[lang]["script"];rec=ReviewedWorkshop.from_synthetic_transcript(source,lang)
            payload={"agenda":[{"activity":activity,"minutes":n} for activity,n in zip(activities,[10,25,10])],"checklist":items,"agenda_scores":score,"checklist_scores":score}
            actions,timing=compose(payload,rec)
            self.assertEqual(timing,{"blocks":3,"minutes_sum":45})
            self.assertEqual(fact_issues(actions[0].content,lang),[])
            self.assertIn(rec.header(),actions[0].content)
            for conflict in conflicts:
                with self.subTest(lang=lang,conflict=conflict):
                    with self.assertRaises(ValueError):ReviewedWorkshop.from_synthetic_transcript(source+"\n"+conflict,lang)
                    bad=copy.deepcopy(payload);bad["agenda"][0]["activity"]=conflict
                    with self.assertRaises(ValueError):compose(bad,rec)
            def tts_transport(req,timeout):
                wire=json.loads(req.data);self.assertEqual(wire["language_code"],lang);self.assertEqual(wire["speech_sample_rate"],16000);self.assertEqual(wire["model"],"bulbul:v3")
                return BytesIO(json.dumps({"audios":[base64.b64encode(b"ID3"+b"x"*30).decode()]}).encode())
            tts_req=Mock(side_effect=tts_transport);synthesize(lang,"fake",tts_req);tts_req.assert_called_once()
            def planner_transport(req,timeout):
                wire=json.loads(req.data);self.assertEqual(wire["response_format"],FORMAT);self.assertEqual(wire["reasoning_effort"],"none")
                return BytesIO(json.dumps({"choices":[{"finish_reason":"stop","message":{"content":json.dumps(payload,ensure_ascii=False)}}]}).encode())
            api=Mock(side_effect=planner_transport)
            for text,seconds,error in [(source,7,None),(source,21,"clip limit"),(source.replace(count,wrongcount),7,"headcount"),(source.replace(day,wrongday),7,"day"),(source.replace(free,""),7,"free_budget")]:
                tts=Mock(return_value="synthetic");stt=Mock(return_value={"transcript":text,"language":lang,"reply_language":lang});planner=Mock(side_effect=lambda review,key:request_workshop(review,key,api));duration=Mock(return_value=seconds)
                if error:
                    with self.assertRaisesRegex(ValueError,error):run("fake",tts,stt,planner,duration,lang)
                    planner.assert_not_called()
                    if seconds>20:stt.assert_not_called()
                else:
                    run("fake",tts,stt,planner,duration,lang);planner.assert_called_once();stt.assert_called_once()
                tts.assert_called_once()
            api.assert_called_once()
    def test_structured_item_diagnostics_and_valid_indic_code_mix(self):
        from scripts.structured_workshop import ReviewedWorkshop,compose,request_workshop
        from scripts.voice_goal_validation import PROFILES
        from sarvam import SarvamError
        from io import BytesIO
        from unittest.mock import Mock
        import copy
        score={"p":.8,"benefit":.9,"minutes":3,"risk":.1}
        rec=ReviewedWorkshop.from_synthetic_transcript(PROFILES["te-IN"]["script"],"te-IN")
        payload={"agenda":[{"activity":"లక్ష్యాలు మరియు పరిచయం","minutes":10},{"activity":"Hands-on practice","minutes":25},{"activity":"ప్రశ్నలు, సమాధానాలు","minutes":10}],"checklist":["పరికరాలు సిద్ధం చేయండి","Prepare slides","వేదికను నిర్ధారించండి"],"agenda_scores":score,"checklist_scores":score}
        actions,timing=compose(payload,rec)
        self.assertIn("Hands-on practice",actions[0].content);self.assertIn("Prepare slides",actions[1].content)
        self.assertEqual(timing,{"blocks":3,"minutes_sum":45})
        cases=[(None,"expected_string"),("  ","empty_text"),("a"*151,"text_too_long"),("పరిచయం\nప్రాక్టీస్","multiple_lines"),("TBD","placeholder_or_empty"),("Activity 1","placeholder_or_empty"),("1234","no_letters"),("परिचय","unexpected_language_script"),("10 నిమిషాలు చర్చ","extra_duration"),("ఆదివారం","reviewed_fact_conflict")]
        for value,reason in cases:
            bad=copy.deepcopy(payload);bad["agenda"][1]["activity"]=value
            def opener(req,timeout):
                return BytesIO(json.dumps({"choices":[{"finish_reason":"stop","message":{"content":json.dumps(bad,ensure_ascii=False)}}]}).encode())
            mock=Mock(side_effect=opener)
            with self.assertRaises(SarvamError) as err:request_workshop(rec,"fake",mock)
            self.assertEqual(err.exception.diagnostics["item_issue"],{"path":"agenda[1].activity","reason":reason})
            mock.assert_called_once()
        for path in ("agenda","checklist"):
            bad=copy.deepcopy(payload)
            if path=="agenda":
                for i,row in enumerate(bad[path]):row["activity"]=["Introduction","Hands-on practice","Questions"][i]
            else:bad[path]=["Prepare slides","Check room","Confirm materials"]
            def opener(req,timeout):
                return BytesIO(json.dumps({"choices":[{"finish_reason":"stop","message":{"content":json.dumps(bad)}}]}).encode())
            with self.assertRaises(SarvamError) as err:request_workshop(rec,"fake",opener)
            self.assertEqual(err.exception.diagnostics["item_issue"],{"path":path,"reason":"target_language_not_majority"})

    def test_redundant_block_duration_safe_normalization_and_conflicts(self):
        from scripts.structured_workshop import UserReviewedWorkshop,compose,WorkshopItemError,demo_workshop
        from copy import deepcopy
        score={"p":.8,"benefit":.9,"minutes":3,"risk":.1}
        for language,labels,items,annotation in [
            ("te-IN",["పరిచయం","ఉదాహరణతో ప్రాక్టీస్","ప్రశ్నలు మరియు సమాధానాలు"],["పరికరాలు సిద్ధం చేయండి","స్లైడ్లు తయారు చేయండి","వేదికను నిర్ధారించండి"],"20 నిమిషాలు"),
            ("hi-IN",["परिचय","उदाहरण से अभ्यास","सवाल और जवाब"],["सामग्री तैयार करें","स्लाइड बनाएं","स्थान की पुष्टि करें"],"२० मिनट"),
            ("en-IN",["Introduction","Guided practice","Questions and answers"],["Prepare materials","Prepare slides","Confirm venue"],"20 minutes"),
        ]:
            review=UserReviewedWorkshop("Tuesday",24,60,True,True,True,language)
            base={"agenda":[{"activity":x,"minutes":20} for x in labels],"checklist":items,"agenda_scores":score,"checklist_scores":score}
            for label in (f"{labels[0]} ({annotation})",f"{annotation}: {labels[0]}",f"{labels[0]} – {annotation}"):
                with self.subTest(language=language,label=label):
                    payload=deepcopy(base);payload["agenda"][0]["activity"]=label
                    actions,timing=compose(payload,review)
                    self.assertEqual(timing,{"blocks":3,"minutes_sum":60})
                    self.assertEqual(actions[0].content,compose(base,review)[0][0].content)
                    self.assertIn(labels[0],actions[0].content)
            for label in (f"{labels[0]} (10 minutes)",f"{labels[0]} {annotation}",f"10 minutes: {labels[0]} ({annotation})",f"{labels[0]} (10–20 minutes)"):
                with self.subTest(language=language,label=label):
                    payload=deepcopy(base);payload["agenda"][0]["activity"]=label
                    with self.assertRaises(WorkshopItemError) as err:compose(payload,review)
                    self.assertEqual(err.exception.reason,"extra_duration")
            payload=deepcopy(base);payload["checklist"][0]+=f" ({annotation})"
            with self.assertRaises(WorkshopItemError) as err:compose(payload,review)
            self.assertEqual(err.exception.reason,"extra_duration")
            # Validate every duration advertised by the demo form, especially
            # previously impossible 180-minute demo with an oversized block.
            for duration in (15,45,60,120,179,180):
                r=UserReviewedWorkshop("Tuesday",24,duration,True,True,True,language)
                _,timing=demo_workshop(r)
                self.assertEqual(timing,{"blocks":3,"minutes_sum":duration})

    def test_invalid_tools(self):
        with self.assertRaises(ValueError):validate_candidates({"candidates":[{"tool":"shell"},{"tool":"markdown"}]})
    def test_out_of_range(self):
        d={"title":"x","tool":"markdown","content":"x","p":1.2,"benefit":1,"minutes":1,"risk":0,"caveat":"x"}
        with self.assertRaises(ValueError):validate_candidates({"candidates":[d,d]})
    def test_tree(self):
        opts=[Action("0","a","markdown","x",.5,.9,1,.1,"x"),Action("1","b","markdown","x",.9,.7,1,.1,"x")]
        ranked=rank(opts,horizon=2)
        self.assertTrue(all(o["lookahead_utility"]>=o["immediate_utility"] for o in ranked))
        self.assertEqual(len(ranked),2)
        self.assertEqual(rank(opts,horizon=1)[0]["lookahead_utility"],rank(opts,horizon=1)[0]["immediate_utility"])
    def test_stress_scenarios(self):
        r=rank(demo_candidates("goal"))
        self.assertTrue(all(o["stress_wins"]<=o["stress_scenarios"] and o["max_stress_regret"]>=0 for o in r))
    def test_file_history_is_not_semantic_calibration(self):
        a=demo_candidates("goal")[0]
        observed={"markdown":{"success":0,"failure":100}}
        self.assertEqual(probability(a,observed),a.p)
        row=rank([a],observed)[0]
        self.assertEqual(row["local_write_history"]["failed_writes"],100)
        self.assertAlmostEqual(row["local_write_history"]["smoothed_write_rate"],1/102,places=4)
        self.assertEqual(rank([a])[0]["local_write_history"]["smoothed_write_rate"],None)
    def test_exact_expectimax_recurrence_and_cost_monotonicity(self):
        from engine import immediate,DISCOUNT
        from dataclasses import replace
        a=Action("0","a","markdown","x",.50,.90,1,.10,"x")
        b=Action("1","b","checklist","y",.90,.70,1,.10,"y")
        r={x["id"]:x for x in rank([a,b])}
        expected=immediate(a,a.p)+(1-a.p)*DISCOUNT*max(0,immediate(b,b.p))
        self.assertAlmostEqual(r["0"]["lookahead_utility"],expected,places=4)
        self.assertEqual(r["0"]["fallback_id"],"1")
        bad=replace(b,minutes=60,risk=1,benefit=0)
        r={x["id"]:x for x in rank([a,bad])}
        self.assertIsNone(r["0"]["fallback_id"])
        self.assertEqual(r["0"]["lookahead_utility"],round(immediate(a,a.p),4))
        self.assertLess(rank([replace(a,risk=.4)],horizon=1)[0]["lookahead_utility"],rank([a],horizon=1)[0]["lookahead_utility"])
    def test_rank_does_not_round_before_comparison(self):
        a=Action("0","a","markdown","x",.5,.7,1,.1,"x")
        from dataclasses import replace
        b=replace(a,id="1",benefit=.70001)
        self.assertEqual(rank([a,b],horizon=1)[0]["id"],"1")
    def test_critique_blend_not_probability(self):
        actions=demo_candidates("goal"); judgments={a.id:{"goal_fit":.2,"needs_context":.8} for a in actions}
        revised=apply_critique(actions,judgments)
        self.assertEqual([a.p for a in actions],[a.p for a in revised]);self.assertLess(revised[0].benefit,actions[0].benefit)
    def test_integrity(self):
        events=[];append_event(events,{"kind":"plan"});last=append_event(events,{"kind":"done"})
        self.assertTrue(verify_chain(events,last["hash"]))
        events[0]["kind"]="edited";self.assertFalse(verify_chain(events))
    def test_truncation_requires_anchor(self):
        events=[];append_event(events,{"kind":"plan"});head=append_event(events,{"kind":"done"})["hash"]
        self.assertFalse(verify_chain(events[:1],head))
class StoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.store=Store(self.tmp.name)
        self.run=self.store.create("Prepare a brief","demo",demo_candidates("Prepare a brief"))
    def tearDown(self):self.tmp.cleanup()
    def test_approval(self):
        with self.assertRaises(ValueError):self.store.execute(self.run["id"],"0",False)
    def test_verified_export_and_double_execute(self):
        r=self.store.execute(self.run["id"],"0",True)
        self.assertTrue(r["valid_chain"]);self.assertIsNotNone(r["receipt"])
        self.assertIn(b"Prepare a brief",self.store.artifact(r["id"],"0"))
        with self.assertRaises(ValueError):self.store.execute(r["id"],"1",True)
        self.assertEqual(self.store.memory()["markdown"]["success"],1)
    def test_recovery(self):
        r=self.store.execute(self.run["id"],"0",True,True)
        self.assertIsNone(r["receipt"]);self.assertEqual(r["events"][-1]["kind"],"replanned")
        self.assertEqual(self.store.memory(),{})
        with self.assertRaises(ValueError):self.store.execute(r["id"],"0",True)
        r=self.store.execute(r["id"],"1",True)
        self.assertIsNotNone(r["receipt"]);self.assertTrue(r["valid_chain"])
    def test_tampered_artifact(self):
        r=self.store.execute(self.run["id"],"0",True)
        Path(self.tmp.name,f'{r["id"]}-0.md').write_text("altered")
        with self.assertRaises(ValueError):self.store.artifact(r["id"],"0")
    def test_export_audit(self):
        r=self.store.execute(self.run["id"],"0",True); a=self.store.audit(r["id"])
        self.assertTrue(verify_chain(a["events"],a["head"]));self.assertNotIn("goal",a)
        self.assertEqual(a["receipt"]["sha256"],r["receipt"]["sha256"])
    def test_daily_call_cap(self):
        self.store.reserve_call(1)
        with self.assertRaises(ValueError):self.store.reserve_call(1)
    def test_saved_run(self):
        self.assertEqual(self.store.get_run(self.run["id"])["id"],self.run["id"])
    def test_no_path_traversal(self):
        with self.assertRaises(ValueError):self.store.artifact("../secret","0")
class ApiTests(unittest.TestCase):
    def test_missing_key(self):
        with self.assertRaises(SarvamError):plan("test",None)
    def test_http_402_429(self):
        for code in (402,429):
            def fake(req,timeout):raise HTTPError(req.full_url,code,"error",{},None)
            with self.assertRaises(SarvamError):plan("test","fake",fake)
    def test_timeout(self):
        def fake(req,timeout):raise TimeoutError()
        with self.assertRaises(SarvamError):plan("test","fake",fake)
    def test_invalid_json(self):
        class Fake:
            def __enter__(self):return self
            def __exit__(self,*a):pass
            def read(self,n):return b'invalid'
        with self.assertRaises(SarvamError):plan("test","fake",lambda req,timeout:Fake())
    def test_simplified_strict_plan_format_and_example(self):
        from sarvam import SCHEMA, plan_shape_issues
        schema=PLAN_FORMAT["json_schema"]["schema"]
        self.assertEqual(PLAN_FORMAT["type"],"json_schema")
        self.assertTrue(PLAN_FORMAT["json_schema"]["strict"])
        items=schema["properties"]["candidates"]
        self.assertNotIn("minItems",items);self.assertNotIn("maxItems",items)
        self.assertFalse(items["items"]["additionalProperties"])
        self.assertEqual(set(items["items"]["required"]),{"title","tool","content","p","benefit","minutes","risk","caveat"})
        self.assertNotIn("minimum",items["items"]["properties"]["p"])
        example=json.loads(SCHEMA.split("not content to copy:\n",1)[1].split("\nUse the same STRUCTURE",1)[0])
        self.assertEqual(plan_shape_issues(example),[])
        with self.assertRaisesRegex(SarvamError,"copied an example"):
            parse_plan_response({"choices":[{"finish_reason":"stop","message":{"content":json.dumps(example)}}]})
    def test_safe_shape_diagnostics(self):
        from dataclasses import asdict
        good=[{k:v for k,v in asdict(a).items() if k!="id"} for a in demo_candidates(ENGLISH_WORKSHOP_GOAL)[:2]]
        good[0].pop("caveat")
        good[0]["private_unknown_mention"]="USER_PRIVATE_TEXT"
        good[1]["p"]="90%"
        good[1]["tool"]="PRIVATE_PAYLOAD"
        good[1]["minutes"]=0
        with self.assertRaises(SarvamError) as exc:
            parse_plan_response({"choices":[{"finish_reason":"stop","message":{"content":json.dumps({"candidates":good})}}]})
        issues=exc.exception.diagnostics["shape_issues"]
        self.assertEqual(issues,[{"path":"candidates[0]","code":"unexpected_keys"},{"path":"candidates[0].caveat","code":"missing"},{"path":"candidates[1].tool","code":"unsupported_tool"},{"path":"candidates[1].p","code":"expected_number"},{"path":"candidates[1].minutes","code":"number_out_of_bounds"}])
        self.assertNotIn("PRIVATE",json.dumps(exc.exception.diagnostics))
        self.assertNotIn("private_unknown",json.dumps(exc.exception.diagnostics))
        for malformed,path,code in (({}, "candidates","missing"),({"candidates":{}}, "candidates","expected_array"),({"candidates":[]}, "candidates","expected_two"),({"candidates":[None,None]}, "candidates[0]","expected_object")):
            with self.assertRaises(SarvamError) as e:
                parse_plan_response({"choices":[{"finish_reason":"stop","message":{"content":json.dumps(malformed)}}]})
            self.assertIn({"path":path,"code":code},e.exception.diagnostics["shape_issues"])
    def test_safe_response_diagnostics_and_no_raw_leak(self):
        fixture={"id":"20250101_0a1b2c3d-1234-5678-9abc-def012345678","model":"sarvam-105b",
                 "choices":[{"finish_reason":"length","message":{"content":"SECRET user content","reasoning_content":"PRIVATE"}}],
                 "usage":{"prompt_tokens":20,"completion_tokens":2200,"total_tokens":2220,
                          "completion_tokens_details":{"reasoning_tokens":2100}}}
        with self.assertRaises(SarvamError) as err: parse_plan_response(fixture)
        self.assertEqual(err.exception.diagnostics,{"category":"token_cap","completion_id":fixture["id"],"model":"sarvam-105b","finish_reason":"length","prompt_tokens":20,"completion_tokens":2200,"total_tokens":2220,"reasoning_tokens":2100})
        self.assertNotIn("SECRET",str(err.exception));self.assertNotIn("PRIVATE",str(err.exception.diagnostics))
        for message,finish,category in (({"content":"{}","refusal":"secret"}, "stop","refusal_or_tool_call"),({}, "content_filter","filtered"),({}, "tool_calls","unexpected_finish")):
            with self.assertRaises(SarvamError) as err: parse_plan_response({"choices":[{"finish_reason":finish,"message":message}]})
            self.assertEqual(err.exception.diagnostics["category"],category)
    def test_http_error_diagnostics_and_single_attempt(self):
        import io
        calls=[]
        def fake(req,timeout):
            calls.append(req)
            raise HTTPError(req.full_url,400,"bad",{},io.BytesIO(json.dumps({"error":{"code":"invalid_request_error","message":"PRIVATE","request_id":"20250101_0a1b2c3d-1234-5678-9abc-def012345678"}}).encode()))
        with self.assertRaises(SarvamError) as err: plan("test","SENSITIVE",fake)
        self.assertEqual(len(calls),1)
        self.assertEqual(err.exception.diagnostics,{"category":"http_error","http_status":400,"provider_code":"invalid_request_error","request_id":"20250101_0a1b2c3d-1234-5678-9abc-def012345678"})
        self.assertNotIn("PRIVATE",str(err.exception));self.assertNotIn("SENSITIVE",str(err.exception))
    def test_json_duplicate_keys_are_rejected(self):
        with self.assertRaisesRegex(SarvamError,"not valid JSON"):
            parse_plan_response({"choices":[{"finish_reason":"stop","message":{"content":'{"candidates":[],"candidates":[]}'}}]})
    def test_plan_failure_diagnostics(self):
        cases=[
            ({}, "envelope"),
            ({"choices":[{"finish_reason":"length"}]}, "token cap"),
            ({"choices":[{"finish_reason":"stop","message":{"content":"not JSON"}}]}, "not valid JSON"),
            ({"choices":[{"finish_reason":"stop","message":{"content":"{}"}}]}, "schema validation"),
        ]
        for data,category in cases:
            with self.subTest(category=category), self.assertRaisesRegex(SarvamError,category):
                parse_plan_response(data)
    def test_reject_placeholder_and_duplicate_live_drafts(self):
        from dataclasses import asdict
        valid=[{k:v for k,v in asdict(x).items() if k!="id"} for x in demo_candidates(ENGLISH_WORKSHOP_GOAL)[:2]]
        def envelope(rows):
            return {"choices":[{"finish_reason":"stop","message":{"content":json.dumps({"candidates":rows},ensure_ascii=False)}}]}
        observed=[{"title":"...","tool":"markdown","content":"...","p":.01,"benefit":0,"minutes":1,"risk":0,"caveat":"..."}]*2
        for rows in (observed,[dict(valid[0],caveat="..."),valid[1]],[dict(valid[0],content="…"),valid[1]],[dict(valid[0],title="TBD"),valid[1]],[dict(valid[0],content=valid[1]["content"]),valid[1]],[dict(valid[0],title=valid[1]["title"]),valid[1]]):
            with self.subTest(rows=rows), self.assertRaisesRegex(SarvamError,"placeholder or duplicate"):
                parse_plan_response(envelope(rows))
        self.assertEqual(len(parse_plan_response(envelope(valid))),2)
        te=[{k:v for k,v in asdict(a).items() if k!="id"} for a in demo_candidates(TELUGU_WORKSHOP_GOAL)[:2]]
        self.assertEqual(len(parse_plan_response(envelope(te))),2)
    def test_live_duplicate_check_preserves_indic_vowel_signs(self):
        from dataclasses import asdict
        rows=[{k:v for k,v in asdict(a).items() if k!="id"} for a in demo_candidates(ENGLISH_WORKSHOP_GOAL)[:2]]
        def envelope(values):
            return {"choices":[{"finish_reason":"stop","message":{"content":json.dumps({"candidates":values},ensure_ascii=False)}}]}
        hindi=[dict(rows[0],title="दिन",content="दिन"),dict(rows[1],title="दीन",content="दीन")]
        self.assertEqual(len(parse_plan_response(envelope(hindi))),2)
        telugu=[dict(rows[0],title="కల",content="కల"),dict(rows[1],title="కాల",content="కాల")]
        self.assertEqual(len(parse_plan_response(envelope(telugu))),2)
        equiv=[dict(rows[0],title="Café"),dict(rows[1],title="Cafe\u0301")]
        with self.assertRaisesRegex(SarvamError,"duplicate"):
            parse_plan_response(envelope(equiv))
        for placeholder in ("...", "…", "T.B.D.", " N/A "):
            with self.subTest(placeholder=placeholder), self.assertRaisesRegex(SarvamError,"placeholder"):
                parse_plan_response(envelope([dict(rows[0],content=placeholder),rows[1]]))
    def test_prism_mock_valid(self):
        actions=demo_candidates("test"); answers={k+a.id:{"type":"noul","noul":.72} for k in ("fit_","review_") for a in actions}
        class Fake:
            def __enter__(self):return self
            def __exit__(self,*a):pass
            def read(self,n):return json.dumps({"model":"sarvam-prism","answers":answers}).encode()
        def opener(req,timeout):
            self.assertEqual(req.full_url,"https://api.sarvam.ai/v2/systemone"); body=json.loads(req.data);self.assertEqual(len(body["questions"]),6);self.assertNotIn("max_tokens",body)
            return Fake()
        self.assertEqual(critique("test",actions,"fake",opener)["0"]["goal_fit"],.72)
    def test_prism_no_retry_and_safe_http_details(self):
        import io
        calls=[]
        def fake(req,timeout):
            calls.append(req)
            raise HTTPError(req.full_url,429,"limit",{},io.BytesIO(b'{"error":{"code":"rate_limit_exceeded_error","message":"SECRET"}}'))
        with self.assertRaises(SarvamError) as err:critique("test",demo_candidates("test"),"fake",fake)
        self.assertEqual(len(calls),1)
        self.assertEqual(err.exception.diagnostics,{"category":"http_error","http_status":429,"provider_code":"rate_limit_exceeded_error","service":"Prism"})
        self.assertNotIn("SECRET",str(err.exception))
    def test_speech_no_retry_and_safe_http_details(self):
        from voice import _request
        import io
        calls=[]
        def fake(req,timeout):
            calls.append(req)
            raise HTTPError(req.full_url,503,"overload",{},io.BytesIO(b'{"error":{"code":"model_overloaded","message":"PRIVATE"}}'))
        for service in ("Saaras","Bulbul"):
            with self.assertRaises(SarvamError) as err:_request(Request("https://example.invalid"),fake,4096,service)
            self.assertEqual(err.exception.diagnostics,{"category":"http_error","http_status":503,"provider_code":"model_overloaded","service":service})
            self.assertNotIn("PRIVATE",str(err.exception))
        self.assertEqual(len(calls),2)
    def test_prism_malformed(self):
        class Fake:
            def __enter__(self):return self
            def __exit__(self,*a):pass
            def read(self,n):return b'{"model":"sarvam-prism","answers":{}}'
        with self.assertRaises(SarvamError):critique("test",demo_candidates("test"),"fake",lambda req,timeout:Fake())
    def test_mock_valid_live_schema(self):
        from dataclasses import asdict
        rows=[{k:v for k,v in asdict(x).items() if k!="id"} for x in demo_candidates("test")[:2]]
        class Fake:
            def __enter__(self):return self
            def __exit__(self,*a):pass
            def read(self,n):return json.dumps({"choices":[{"finish_reason":"stop","message":{"content":json.dumps({"candidates":rows})}}]}).encode()
        def opener(req,timeout):
            self.assertEqual(req.full_url,"https://api.sarvam.ai/v2/chat/completions");self.assertEqual(req.get_header("Api-subscription-key"),"fake");body=json.loads(req.data);self.assertEqual(body["response_format"],PLAN_FORMAT);self.assertEqual(body["reasoning_effort"],"none");self.assertEqual(body["max_tokens"],2200);self.assertFalse(body["stream"])
            return Fake()
        self.assertEqual(len(plan("test","fake",opener)),2)

class HTTPTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.s=make_server(0,self.tmp.name);self.t=threading.Thread(target=self.s.serve_forever,daemon=True);self.t.start()
        self.base=f"http://127.0.0.1:{self.s.server_address[1]}"
    def tearDown(self):self.s.shutdown();self.s.server_close();self.tmp.cleanup()
    def post(self,path,b,headers=None):
        req=Request(self.base+path,data=json.dumps(b).encode(),headers={"Content-Type":"application/json",**(headers or {})})
        with urlopen(req) as r:return json.load(r)
    def test_full_workflow(self):
        with urlopen(self.base+"/") as r:self.assertIn(b"KARYA",r.read())
        r=self.post("/api/plan",{"goal":"My goal","mode":"demo"})
        a=r["options"][0]["id"];r=self.post("/api/execute",{"run":r["id"],"action":a,"approve":True})
        with urlopen(self.base+r["receipt"]["download"]) as f:self.assertIn(b"My goal",f.read())
    def test_downloaded_english_workshop_and_recovery(self):
        import re
        from engine import digest
        with patch("server.sarvam.plan",side_effect=AssertionError("No live calls")), patch("server.sarvam.critique",side_effect=AssertionError("No live calls")):
            first=self.post("/api/plan",{"goal":ENGLISH_WORKSHOP_GOAL,"mode":"demo"})
            agenda=first["options"][0]
            self.assertEqual(agenda["title"],"45-minute workshop agenda")
            result=self.post("/api/execute",{"run":first["id"],"action":agenda["id"],"approve":True})
            with urlopen(self.base+result["receipt"]["download"]) as f: data=f.read()
            text=data.decode("utf-8")
            lengths=[int(n) for n in re.findall(r"^- (\d+) minutes:",text,re.M)]
            self.assertEqual(lengths,[5,10,20,10])
            self.assertEqual(sum(lengths),45)
            for expected in ("Saturday | 15 beginners | Free","Venue: not confirmed.","Total: 45 minutes."):
                self.assertIn(expected,text)
            self.assertEqual(digest(data),result["receipt"]["sha256"])
            self.assertTrue(verify_chain(result["events"],result["head"]))
            second=self.post("/api/plan",{"goal":ENGLISH_WORKSHOP_GOAL,"mode":"demo"})
            agenda=next(o for o in second["options"] if o["tool"]=="markdown")
            failed=self.post("/api/execute",{"run":second["id"],"action":agenda["id"],"approve":True,"fail_demo":True})
            self.assertIsNone(failed["receipt"])
            recovery=failed["events"][-1]["meta"]["recommended"]
            self.assertEqual(next(o["title"] for o in failed["options"] if o["id"]==recovery),"Workshop readiness checklist")
            with self.assertRaises(HTTPError):
                self.post("/api/execute",{"run":second["id"],"action":recovery,"approve":False})
            done=self.post("/api/execute",{"run":second["id"],"action":recovery,"approve":True})
            with urlopen(self.base+done["receipt"]["download"]) as f: checklist=f.read()
            self.assertIn(b"# Workshop readiness checklist",checklist)
            self.assertNotIn(b"# Coding club: beginner workshop agenda",checklist)
            self.assertEqual(digest(checklist),done["receipt"]["sha256"])
            self.assertTrue(verify_chain(done["events"],done["head"]))
    def test_planner_failure_log_is_safe_and_no_automatic_retry(self):
        import io
        from contextlib import redirect_stderr
        from server import log_plan_failure
        secret="synthetic private text marker"
        log=io.StringIO()
        with redirect_stderr(log),patch.dict("os.environ",{"SARVAM_API_KEY":"fake-only"}),patch("server.sarvam.plan",side_effect=SarvamError(secret,"http_error",{"http_status":429,"request_id":secret,"completion_id":secret})) as provider:
            with self.assertRaises(HTTPError) as err:
                self.post("/api/plan",{"goal":secret,"mode":"live"})
            self.assertEqual(err.exception.code,502)
            self.assertEqual(json.loads(err.exception.read())["diagnostics"]["category"],"http_error")
            provider.assert_called_once()
            log_plan_failure(secret,{"category":secret,"http_status":secret})
        self.assertEqual(log.getvalue().splitlines(),[
            "KARYA_PLAN_FAILURE step=plan status=502 category=http_error upstream_http=429",
            "KARYA_PLAN_FAILURE step=plan status=- category=unknown upstream_http=-",
        ])
        self.assertNotIn(secret,log.getvalue())
        with self.s.store.connect() as c:
            self.assertEqual(c.execute("SELECT COUNT(*) FROM runs").fetchone()[0],0)

    def test_live_placeholder_never_becomes_approved_run(self):
        from unittest.mock import patch
        observed=[{"title":"...","tool":"markdown","content":"...","p":.01,"benefit":0,"minutes":1,"risk":0,"caveat":"..."}]*2
        def invalid_plan(goal,key):
            return parse_plan_response({"choices":[{"finish_reason":"stop","message":{"content":json.dumps({"candidates":observed})}}]})
        with patch.dict("os.environ",{"SARVAM_API_KEY":"fixture"}), patch("server.sarvam.plan",side_effect=invalid_plan) as model:
            with self.assertRaises(HTTPError) as err:self.post("/api/plan",{"goal":"fictional study session","mode":"live"})
            self.assertEqual(err.exception.code,502)
            payload=json.loads(err.exception.read());self.assertIn("placeholder or duplicate",payload["error"]);self.assertEqual(payload["diagnostics"]["category"],"invalid_drafts")
            self.assertEqual(model.call_count,1)
        with self.s.store.connect() as c:
            self.assertEqual(c.execute("SELECT COUNT(*) FROM runs").fetchone()[0],0)
    def test_prism_mode_success_and_fallback(self):
        actions=demo_candidates("test"); scores={a.id:{"goal_fit":.7,"needs_context":.1} for a in actions}
        with patch.dict("os.environ",{"SARVAM_API_KEY":"fake"}), patch("server.sarvam.plan",return_value=actions), patch("server.sarvam.critique",return_value=scores):
            r=self.post("/api/plan",{"goal":"test","mode":"prism"})
            self.assertTrue(r["events"][0]["meta"]["prism_reviewed"]);self.assertIsNotNone(r["options"][0]["prism"])
        with patch.dict("os.environ",{"SARVAM_API_KEY":"fake"}), patch("server.sarvam.plan",return_value=actions), patch("server.sarvam.critique",side_effect=SarvamError("timeout")):
            r=self.post("/api/plan",{"goal":"test","mode":"prism"})
            self.assertFalse(r["events"][0]["meta"]["prism_reviewed"]);self.assertTrue(r["warning"])
    def test_voice_plan_requires_confirmed_intent(self):
        payload={"goal":"Plan a synthetic 9-person event","mode":"demo","intent_source":"voice"}
        with self.assertRaises(HTTPError) as error:self.post("/api/plan",payload)
        self.assertEqual(error.exception.code,400)
        review={k:"verified" for k in ("quantity","time","budget","context","output")}
        run=self.post("/api/plan",{**payload,"transcript_reviewed":True,"critical_review":review})
        self.assertTrue(run["events"][0]["meta"]["transcript_reviewed"])
        self.assertEqual(run["events"][0]["meta"]["intent_source"],"voice")
        self.assertEqual(run["events"][0]["meta"]["critical_review"],review)
        self.assertNotIn("critical_review",self.post("/api/plan",{"goal":"Typed goal","mode":"demo","critical_review":review})["events"][0]["meta"])
        self.assertIsNone(run["receipt"])
        self.assertTrue(verify_chain(run["events"],run["head"]))
    def test_voice_review_blocks_missing_and_unresolved_categories_before_live_call(self):
        payload={"goal":"Organize a fictional reading session","mode":"live","intent_source":"voice","transcript_reviewed":True}
        valid={"quantity":"verified","time":"verified","budget":"not_applicable","context":"verified","output":"verified"}
        invalid=[None,{},{"quantity":"verified"},{**valid,"quantity":"needs_edit"},{**valid,"context":True},{**valid,"extra":"verified"}]
        with patch.dict("os.environ",{"SARVAM_API_KEY":"fake"}), patch("server.sarvam.plan") as plan:
            for state in invalid:
                with self.subTest(state=state), self.assertRaises(HTTPError) as error:
                    self.post("/api/plan",{**payload,"critical_review":state})
                self.assertEqual(error.exception.code,400)
            self.assertEqual(plan.call_count,0)
        with self.s.store.connect() as connection:
            self.assertEqual(connection.execute("SELECT COUNT(*) FROM calls").fetchone()[0],0)

    def test_voice_review_audit_multilingual_and_unknown_facts(self):
        examples=[
          "Arrange a 30-minute reading club. Headcount is unknown. Create a reading list.",
          "कल 30 मिनट की reading club रखो। कितने लोग आएंगे पता नहीं। एक reading list बनाओ।",
          "రేపు 30 నిమిషాల reading club పెట్టు. ఎంతమంది వస్తారో తెలియదు. Reading list తయారు చేయి."
        ]
        review={"quantity":"verified","time":"verified","budget":"not_applicable","context":"verified","output":"verified"}
        for goal in examples:
            with self.subTest(goal=goal):
                r=self.post("/api/plan",{"goal":goal,"mode":"demo","intent_source":"voice","transcript_reviewed":True,"critical_review":review})
                self.assertEqual(r["goal"],goal)
                self.assertEqual(r["events"][0]["meta"]["critical_review"],review)
                self.assertTrue(verify_chain(r["events"],r["head"]))
                self.assertIsNone(r["receipt"])
    def test_voice_http_consent_and_three_language_wiring(self):
        from unittest.mock import patch
        fake_audio=base64.b64encode(b"ID3"+b"\x00"*32).decode()
        with patch.dict("os.environ",{"SARVAM_API_KEY":"fake","KARYA_MAX_VOICE_CALLS_PER_DAY":"6"}), patch("server.voice.transcribe") as stt, patch("server.voice.speak") as tts:
            raw=VoiceTests.recording()
            with self.assertRaises(HTTPError):self.post("/api/voice/transcribe",{**raw,"consent":False})
            self.assertEqual(stt.call_count,0)
            run=self.post("/api/plan",{"goal":"test","mode":"demo"})
            for lang,transcript in [("te-IN","తెలుగు test"),("hi-IN","हिंदी test"),("en-IN","English test")]:
                stt.return_value={"transcript":transcript,"language":lang,"reply_language":lang}
                tts.return_value={"audio":fake_audio,"mime":"audio/mpeg","text":"mock response"}
                self.assertEqual(self.post("/api/voice/transcribe",{**raw,"language":lang})["transcript"],transcript)
                self.assertEqual(self.post("/api/voice/speak",{"run":run["id"],"language":lang,"consent":True})["mime"],"audio/mpeg")
            self.assertEqual(stt.call_count,3);self.assertEqual(tts.call_count,3)
            with self.assertRaises(HTTPError):self.post("/api/voice/transcribe",raw)
            self.assertEqual(stt.call_count,3)
    def test_fixed_guide_speech_consent_and_bounds(self):
        from unittest.mock import patch
        from voice import guide_text,GUIDE_ANSWERS
        fake_audio=base64.b64encode(b"ID3"+b"\x00"*32).decode()
        with patch.dict("os.environ",{"SARVAM_API_KEY":"fake","KARYA_MAX_VOICE_CALLS_PER_DAY":"6"}), patch("server.voice.speak_guide",return_value={"audio":fake_audio,"mime":"audio/mpeg","text":"mock guide"}) as tts:
            for bad in [{"answer":"arbitrary private words","language":"en-IN","consent":True},{"answer":"welcome","language":"en-IN","consent":False},{"answer":"welcome","language":"en-IN","consent":True,"text":"arbitrary"},{"answer":"welcome","language":"xx","consent":True}]:
                with self.assertRaises(HTTPError):self.post("/api/voice/guide",bad)
            tts.assert_not_called()
            for lang in ("en-IN","te-IN","hi-IN"):
                self.assertEqual(self.post("/api/voice/guide",{"answer":"welcome","language":lang,"consent":True})["mime"],"audio/mpeg")
            self.assertEqual(tts.call_count,3)
        for answer in GUIDE_ANSWERS:
            for lang in ("en-IN","te-IN","hi-IN"):
                self.assertTrue(0<len(guide_text(answer,lang))<=350)
    def test_selected_conversation_language_only_changes_signed_readback(self):
        import guide_ai,voice
        wav=b"RIFF"+bytes(4)+b"WAVE"+bytes(36)
        body={"audio":base64.b64encode(wav).decode(),"mime":"audio/wav","language":"unknown","consent":True}
        transcript="Maa college presentation Dec 27, 3 students, budget ₹600."
        detection={"transcript":transcript,"language":"en-IN","reply_language":"en-IN","words":[]}
        audio={"audio":base64.b64encode(b"ID3"+bytes(32)).decode(),"mime":"audio/mpeg"}
        with patch.dict("os.environ",{"SARVAM_API_KEY":"fake","KARYA_MAX_VOICE_CALLS_PER_DAY":"12","KARYA_MAX_CALLS_PER_DAY":"30"}),patch("server.voice.transcribe",return_value=detection) as stt,patch("server.voice.synthesize",side_effect=lambda text,lang,key:{**audio,"text":text}) as tts:
            for invalid in ({"guide_reply_language":"te-IN"},{"guide_readback":False,"guide_reply_language":"te-IN"},
                            {"guide_readback":True,"guide_reply_language":"unknown"},{"guide_readback":True,"guide_reply_language":None},{"guide_readback":True,"guide_reply_language":["te-IN"]}):
                with self.subTest(invalid=invalid),self.assertRaises(HTTPError) as error:
                    self.post("/api/voice/transcribe",{**body,**invalid})
                self.assertEqual(error.exception.code,400)
            stt.assert_not_called();tts.assert_not_called()
            with self.s.store.connect() as c:self.assertEqual(c.execute("SELECT count(*) FROM calls").fetchone()[0],0)
            ordinary=self.post("/api/voice/transcribe",body)
            self.assertEqual(ordinary,detection)
            captured=self.post("/api/voice/transcribe",{**body,"guide_readback":True,"guide_reply_language":"te-IN"})
            for field,value in detection.items():self.assertEqual(captured[field],value)
            self.assertEqual(captured["guide_readback_language"],"te-IN")
            message=captured["guide_readback_message"];token=captured["guide_readback_token"]
            self.assertEqual(message,transcript+" "+voice.WORK_READBACK_PROMPTS["te-IN"])
            self.assertEqual(guide_ai.verify_token(token,"te-IN","private"),message)
            self.assertEqual(stt.call_count,2)
            expired=guide_ai.issue_token(message,"te-IN","private",now=0)
            for wrong in ({"token":token,"language":"en-IN","consent":True},{"token":expired,"language":"te-IN","consent":True},{"token":token+"x","language":"te-IN","consent":True},{"token":token,"language":"te-IN","consent":False}):
                with self.assertRaises(HTTPError):self.post("/api/guide/speak",wrong)
            tts.assert_not_called()
            result=self.post("/api/guide/speak",{"token":token,"language":"te-IN","consent":True})
            self.assertEqual(result["text"],message)
            tts.assert_called_once_with(message,"te-IN","fake")
            # A long exact transcript remains visible but no speech-token is issued.
            long={**detection,"transcript":"x"*350};stt.return_value=long
            fallback=self.post("/api/voice/transcribe",{**body,"guide_readback":True,"guide_reply_language":"te-IN"})
            self.assertEqual(fallback,long);self.assertEqual(stt.call_count,3)
            self.assertEqual(tts.call_count,1)
            with self.s.store.connect() as c:self.assertEqual(c.execute("SELECT count(*) FROM runs").fetchone()[0],0)

    def test_valid_blank_provider_is_only_recoverable_for_opted_in_guide(self):
        import guide_ai,voice
        wav=b"RIFF"+bytes(4)+b"WAVE"+bytes(36)
        body={"audio":base64.b64encode(wav).decode(),"mime":"audio/wav","language":"unknown","consent":True}
        with patch.dict("os.environ",{"SARVAM_API_KEY":"fake","KARYA_MAX_VOICE_CALLS_PER_DAY":"12","KARYA_MAX_CALLS_PER_DAY":"30"}),patch("voice._request") as provider:
            provider.return_value={"transcript":"  ","language_code":"te-IN"}
            with self.assertRaises(HTTPError) as ordinary:self.post("/api/voice/transcribe",body)
            self.assertEqual(ordinary.exception.code,502)
            recover=self.post("/api/voice/transcribe",{**body,"guide_allow_empty":True,"guide_readback":True})
            self.assertEqual(recover["transcript"],"");self.assertIs(recover["no_speech"],True)
            self.assertNotIn("guide_readback_token",recover)
            provider.return_value={"transcript":None,"language_code":"te-IN"}
            with self.assertRaises(HTTPError) as invalid:self.post("/api/voice/transcribe",{**body,"guide_allow_empty":True})
            self.assertEqual(invalid.exception.code,502)
            provider.return_value={"transcript":"₹600 Friday","language_code":"en-IN"}
            for lang in ("te-IN","hi-IN","en-IN"):
                detail=self.post("/api/voice/transcribe",{**body,"guide_readback":True,"guide_readback_kind":"detail","guide_reply_language":lang})
                self.assertEqual(detail["transcript"],"₹600 Friday")
                self.assertEqual(detail["guide_readback_message"],"₹600 Friday "+voice.WORK_DETAIL_READBACK_PROMPTS[lang])
                self.assertEqual(guide_ai.verify_token(detail["guide_readback_token"],lang,"private"),detail["guide_readback_message"])
                self.assertNotEqual(detail["guide_readback_message"],voice.work_task_readback("₹600 Friday",lang))
            n=provider.call_count
            for extra in ({"guide_readback_kind":"detail"},{"guide_readback":True,"guide_readback_kind":"arbitrary"},{"guide_readback":True,"guide_readback_kind":["detail"]}):
                with self.assertRaises(HTTPError) as bad:self.post("/api/voice/transcribe",{**body,**extra})
                self.assertEqual(bad.exception.code,400)
            self.assertEqual(provider.call_count,n)
            with self.s.store.connect() as c:self.assertEqual(c.execute("SELECT count(*) FROM runs").fetchone()[0],0)

    def test_voice_work_readback_scope_and_selected_review(self):
        import guide_ai,voice
        from unittest.mock import patch
        wav=b"RIFF"+bytes(4)+b"WAVE"+bytes(36)
        body={"audio":base64.b64encode(wav).decode(),"mime":"audio/wav","language":"unknown","consent":True}
        d={"transcript":"Prepare a fictional three-person presentation.","language":"en-IN","reply_language":"en-IN","words":[]}
        audio={"audio":base64.b64encode(b"ID3"+bytes(32)).decode(),"mime":"audio/mpeg"}
        with patch.dict("os.environ",{"SARVAM_API_KEY":"fake","KARYA_MAX_VOICE_CALLS_PER_DAY":"12","KARYA_MAX_CALLS_PER_DAY":"30"}),patch("server.voice.transcribe",return_value=d),patch("server.voice.synthesize",side_effect=lambda text,lang,key:{**audio,"text":text}) as tts:
            normal=self.post("/api/voice/transcribe",body)
            self.assertNotIn("guide_readback_token",normal)
            captured=self.post("/api/voice/transcribe",{**body,"guide_readback":True})
            token=captured["guide_readback_token"]
            message=captured["guide_readback_message"]
            self.assertTrue(message.startswith(d["transcript"]+" "));self.assertIn("use these words as my task",message)
            self.assertEqual(guide_ai.verify_token(token,"en-IN","private"),message)
            with self.assertRaises(HTTPError):self.post("/api/guide/speak",{"token":token,"language":"te-IN","consent":True})
            self.assertEqual(self.post("/api/guide/speak",{"token":token,"language":"en-IN","consent":True})["text"],message)
            run=self.post("/api/plan",{"goal":d["transcript"],"mode":"demo"})
            option=run["options"][0]
            request={"run":run["id"],"language":"en-IN","consent":True,"review_choice":option["id"],"head":run["head"]}
            calls=tts.call_count
            for bad in ({**request,"head":"not-current"},{**request,"review_choice":"unavailable"},{**request,"text":"arbitrary"},{**request,"consent":False}):
                with self.assertRaises(HTTPError):self.post("/api/voice/speak",bad)
            self.assertEqual(tts.call_count,calls)
            result=self.post("/api/voice/speak",request)
            self.assertIn(option["title"],result["text"]);self.assertIn(option["caveat"],result["text"])
            self.assertTrue(result["context_read"]);self.assertEqual(result["review_choice"],option["id"]);self.assertEqual(result["head"],run["head"])
            self.assertLessEqual(len(result["text"]),350)
            long={**run,"options":[{**option,"caveat":"x"*400}]}
            self.assertFalse(voice.selected_review_summary(long,option["id"],run["head"],"en-IN")[1])
            for lang in ("te-IN","hi-IN"):
                msg,complete=voice.selected_review_summary(run,option["id"],run["head"],lang)
                self.assertIn(option["title"],msg);self.assertLessEqual(len(msg),350)
            choice_request={"run":run["id"],"language":"en-IN","consent":True,"work_stage":"choices","head":run["head"]}
            choices=self.post("/api/voice/speak",choice_request)
            self.assertTrue(choices["context_read"]);self.assertIn("confirm option one",choices["text"]);self.assertIn(option["title"],choices["text"])
            with self.assertRaises(HTTPError):self.post("/api/voice/speak",{**choice_request,"head":"stale"})
            self.assertIsNone(voice.work_task_readback("x"*350,"en-IN"))
            # Overbound context returns a truthful manual-review fallback
            # before a Bulbul reservation or provider request.
            from dataclasses import replace
            with patch("server.sarvam.plan",return_value=[replace(a,caveat="x"*240) for a in demo_candidates(d["transcript"])]):
                long_run=self.post("/api/plan",{"goal":d["transcript"],"mode":"live"})
            long_option=long_run["options"][0]
            with self.s.store.connect() as connection:before=connection.execute("SELECT COUNT(*) FROM calls").fetchone()[0]
            calls=tts.call_count
            fallback=self.post("/api/voice/speak",{**request,"run":long_run["id"],"review_choice":long_option["id"],"head":long_run["head"]})
            self.assertFalse(fallback["context_read"]);self.assertFalse(fallback["model_used"]);self.assertIsNone(fallback["audio"])
            self.assertEqual(tts.call_count,calls)
            with self.s.store.connect() as connection:self.assertEqual(connection.execute("SELECT COUNT(*) FROM calls").fetchone()[0],before)
            for lang in ("en-IN","te-IN","hi-IN"):
                self.assertLessEqual(len(voice.WORK_EXPORT_PROMPTS[lang]),350)
            saved=self.post("/api/execute",{"run":run["id"],"action":option["id"],"approve":True})
            self.assertIsNotNone(saved["receipt"])
            with self.assertRaises(HTTPError):self.post("/api/voice/speak",{**request,"head":saved["head"]})
            export=self.post("/api/voice/speak",{**choice_request,"work_stage":"result","head":saved["head"]})
            self.assertTrue(export["context_read"]);self.assertIn("confirm PDF download",export["text"])
    def test_three_language_voice_to_approved_draft_offline(self):
        # Simulated provider outputs only: verify the app preserves the reviewed
        # transcript and artifact bytes without claiming acoustic/model accuracy.
        from dataclasses import asdict,replace
        from unittest.mock import patch
        hindi="शनिवार को 15 शुरुआती विद्यार्थियों के लिए 45 मिनट की मुफ्त coding workshop का agenda बनाओ। जगह अभी तय नहीं है।"
        hindi_content="शनिवार | 15 शुरुआती विद्यार्थी | मुफ्त\n- 5 मिनट: परिचय\n- 10 मिनट: डेमो\n- 20 मिनट: अभ्यास\n- 10 मिनट: सवाल\nजगह: अभी तय नहीं है।"
        hindi_options=[replace(a,title=t,content=c) for a,t,c in zip(demo_candidates(ENGLISH_WORKSHOP_GOAL)[:2],["वर्कशॉप एजेंडा","तैयारी सूची"],[hindi_content,"शनिवार की तैयारी: 15 विद्यार्थियों की मुफ्त 45 मिनट की कार्यशाला; जगह तय करनी है।"])]
        data=[("en-IN",ENGLISH_WORKSHOP_GOAL,demo_candidates(ENGLISH_WORKSHOP_GOAL)[:2],["Saturday","15 beginners","Free","45 minutes","Venue: not confirmed"]),
              ("te-IN",TELUGU_WORKSHOP_GOAL,demo_candidates(TELUGU_WORKSHOP_GOAL)[:2],["శనివారం","15 మంది","ఉచితం","45 నిమిషాలు","వేదిక: ఇంకా ఖరారు కాలేదు"]),
              ("hi-IN",hindi,hindi_options,["शनिवार","15 शुरुआती विद्यार्थी","मुफ्त","45 मिनट","जगह: अभी तय नहीं है"])]
        # The duration is explicit in the Hindi standalone agenda, too.
        hindi_options[0]=replace(hindi_options[0],content=hindi_content+"\nकुल: 45 मिनट।")
        review={key:"verified" for key in ("quantity","time","budget","context","output")}
        with patch.dict("os.environ",{"SARVAM_API_KEY":"fake","KARYA_MAX_CALLS_PER_DAY":"20","KARYA_MAX_VOICE_CALLS_PER_DAY":"6"}), patch("server.voice.transcribe") as stt,patch("server.sarvam.plan") as plan_mock:
            for lang,goal,actions,required in data:
                with self.subTest(lang=lang):
                    stt.return_value={"transcript":goal,"language":lang,"reply_language":lang}
                    recognized=self.post("/api/voice/transcribe",VoiceTests.recording(lang))
                    self.assertEqual(recognized["transcript"],goal)
                    rows=[{k:v for k,v in asdict(a).items() if k!="id"} for a in actions]
                    plan_mock.return_value=parse_plan_response({"choices":[{"finish_reason":"stop","message":{"content":json.dumps({"candidates":rows},ensure_ascii=False)}}]})
                    r=self.post("/api/plan",{"goal":recognized["transcript"],"mode":"live","intent_source":"voice","transcript_reviewed":True,"critical_review":review})
                    plan_mock.assert_called_with(goal,"fake")
                    self.assertIsNone(r["receipt"])
                    self.assertEqual(r["goal"],goal)
                    agenda=next(a for a in r["options"] if a["tool"]=="markdown")
                    for token in required:self.assertIn(token,agenda["content"])
                    result=self.post("/api/execute",{"run":r["id"],"action":agenda["id"],"approve":True})
                    self.assertTrue(verify_chain(result["events"],result["head"]))
                    with urlopen(self.base+result["receipt"]["download"]) as f:self.assertEqual(f.read(),agenda["content"].encode())
            self.assertEqual(stt.call_count,3);self.assertEqual(plan_mock.call_count,3)
    def test_hindi_supported_voice_tasks_fail_closed_and_approved_outputs(self):
        from dataclasses import asdict,replace
        from unittest.mock import patch
        a,b=demo_candidates(ENGLISH_WORKSHOP_GOAL)[:2]
        fixtures=[
          ("कल की परीक्षा की तैयारी के लिए checklist बनाओ।","checklist","परीक्षा की तैयारी", "- [ ] नोट्स पढ़ो\n- [ ] अभ्यास के सवाल हल करो\n- [ ] समय की योजना बनाओ"),
          ("क्लब के लिए सूचना का मसौदा बनाओ, समय अभी तय नहीं है।","draft_email","क्लब सूचना का मसौदा","विषय: क्लब सूचना\nसमय अभी तय नहीं है। अंतिम समय मिलने के बाद ही सूचना भेजें।")
        ]
        review={key:"verified" for key in ("quantity","time","budget","context","output")}
        with patch.dict("os.environ",{"SARVAM_API_KEY":"fake","KARYA_MAX_CALLS_PER_DAY":"20"}),patch("server.sarvam.plan") as mocked:
            for goal,tool,title,content in fixtures:
                with self.subTest(tool=tool):
                    rows=[{k:v for k,v in asdict(x).items() if k!="id"} for x in (
                        replace(a,tool=tool,title=title,content=content),
                        replace(b,tool="markdown",title="समीक्षा नोट",content="महत्वपूर्ण जानकारी की समीक्षा करें।")
                    )]
                    mocked.return_value=parse_plan_response({"choices":[{"finish_reason":"stop","message":{"content":json.dumps({"candidates":rows},ensure_ascii=False)}}]})
                    payload={"goal":goal,"mode":"live","intent_source":"voice","transcript_reviewed":True,"critical_review":review}
                    before=mocked.call_count
                    with self.assertRaises(HTTPError):self.post("/api/plan",{**payload,"transcript_reviewed":False})
                    self.assertEqual(mocked.call_count,before)
                    r=self.post("/api/plan",payload)
                    mocked.assert_called_with(goal,"fake")
                    self.assertIsNone(r["receipt"])
                    action=next(o for o in r["options"] if o["tool"]==tool)
                    with self.assertRaises(HTTPError):self.post("/api/execute",{"run":r["id"],"action":action["id"],"approve":False})
                    done=self.post("/api/execute",{"run":r["id"],"action":action["id"],"approve":True})
                    self.assertTrue(verify_chain(done["events"],done["head"]))
                    with urlopen(self.base+done["receipt"]["download"]) as f:self.assertEqual(f.read(),content.encode())
                    with self.assertRaises(HTTPError):self.post("/api/execute",{"run":r["id"],"action":action["id"],"approve":True})
                    bad=[dict(rows[0],tool="send_email"),rows[1]]
                    with self.assertRaises(SarvamError):
                        parse_plan_response({"choices":[{"finish_reason":"stop","message":{"content":json.dumps({"candidates":bad})}}]})
    def test_production_structured_workshop_route_actual_dynamic_values(self):
        from scripts.structured_workshop import UserReviewedWorkshop,demo_workshop
        from unittest.mock import patch
        from urllib.error import HTTPError
        from engine import digest,verify_chain
        facts={"day":"Tuesday","headcount":24,"duration":60,"free_budget":True,"unknown_venue":True,"confirmed":True,"language":"te-IN"}
        goal="మంగళవారం 24 మందికి 60 నిమిషాల ఉచిత వర్క్‌షాప్ అజెండా. వేదిక ఇంకా ఖరారు కాలేదు."
        review={k:"verified" for k in ("quantity","time","budget","context","output")}
        body={"goal":goal,"mode":"live","intent_source":"voice","transcript_reviewed":True,"critical_review":review,"workshop_review":facts}
        def planner(reviewed,key,goal):
            self.assertEqual(reviewed,UserReviewedWorkshop.from_request(facts))
            self.assertIn("మంగళవారం",goal)
            return demo_workshop(reviewed)
        with patch.dict("os.environ",{"SARVAM_API_KEY":"fake"}),patch("scripts.structured_workshop.request_workshop",side_effect=planner) as structured,patch("server.sarvam.plan") as generic:
            for invalid in ({"confirmed":False},{"headcount":True},{"headcount":0},{"duration":0},{"day":"Friday"},{"headcount":15},{"duration":45},{"free_budget":False},{"unknown_venue":False}):
                with self.subTest(invalid=invalid), self.assertRaises(HTTPError):
                    self.post("/api/plan",{**body,"workshop_review":{**facts,**invalid}})
            with self.assertRaises(HTTPError):self.post("/api/plan",{**body,"critical_review":{**review,"budget":"not_applicable"}})
            structured.assert_not_called();generic.assert_not_called()
            r=self.post("/api/plan",body)
            self.assertEqual(r["events"][0]["meta"]["workshop_review"],facts)
            self.assertIsNone(r["receipt"]);structured.assert_called_once();generic.assert_not_called()
            agenda=next(a for a in r["options"] if a["tool"]=="markdown")
            for literal in ("మంగళవారం","24 మంది","60 నిమిషాలు","ఉచితం","వేదిక: ఇంకా ఖరారు కాలేదు"):
                self.assertIn(literal,agenda["content"])
            from scripts.agenda_blocks import verify_agenda_minutes
            self.assertEqual(verify_agenda_minutes(agenda["content"],60)[1]["minutes_sum"],60)
            with self.assertRaises(HTTPError):self.post("/api/execute",{"run":r["id"],"action":agenda["id"],"approve":False})
            done=self.post("/api/execute",{"run":r["id"],"action":agenda["id"],"approve":True})
            self.assertTrue(verify_chain(done["events"],done["head"]))
            with urlopen(self.base+done["receipt"]["download"]) as f:self.assertEqual(f.read(),agenda["content"].encode())
        demo=self.post("/api/plan",{**body,"mode":"demo"})
        self.assertEqual(demo["mode"],"demo");self.assertEqual(demo["events"][0]["meta"]["workshop_review"],facts)

    def test_http_audit(self):
        r=self.post("/api/plan",{"goal":"My goal","mode":"demo"});r=self.post("/api/execute",{"run":r["id"],"action":r["options"][0]["id"],"approve":True})
        with urlopen(self.base+"/api/audit/"+r["id"]) as f:a=json.load(f)
        self.assertTrue(verify_chain(a["events"],a["head"]));self.assertNotIn("goal",a)
    def test_origin_rejected(self):
        with self.assertRaises(HTTPError) as e:self.post("/api/plan",{"goal":"test"},{"Origin":"https://evil.example"})
        self.assertEqual(e.exception.code,403)

class VoiceTests(unittest.TestCase):
    @staticmethod
    def recording(lang="unknown"):
        return {"audio":base64.b64encode(b"RIFF"+b"\x00"*4+b"WAVE"+b"\x00"*20).decode(),"mime":"audio/wav","language":lang,"consent":True}
    def test_multilingual_saaras_requests(self):
        from voice import transcribe
        cases=[("te-IN","రేపు ఒక workshop ప్లాన్ చేయాలి"),("hi-IN","कल अपुन को workshop करना है"),("en-IN","Plan a workshop tomorrow")]
        for lang,text in cases:
            with self.subTest(lang=lang):
                class MockResponse:
                    def __enter__(self):return self
                    def __exit__(self,*a):pass
                    def read(self,n):return json.dumps({"transcript":text,"language_code":lang}).encode()
                def opener(req,timeout):
                    self.assertEqual(req.full_url,"https://api.sarvam.ai/speech-to-text")
                    self.assertIn(b'saaras:v4',req.data);self.assertIn(b'codemix',req.data)
                    self.assertIn(lang.encode(),req.data)
                    return MockResponse()
                d=transcribe(self.recording(lang),"fake",opener)
                self.assertEqual(d["transcript"],text);self.assertEqual(d["reply_language"],lang)
    def test_keyterms_and_word_timing_single_request(self):
        from voice import transcribe
        from io import BytesIO
        payload={**self.recording("unknown"),"keyterms":["AI","agenda","AI","checklist"]}
        calls=[]
        def opener(req,timeout):
            calls.append(req)
            self.assertIn(b'name="timestamp_granularity"\r\n\r\nword',req.data)
            self.assertIn(b'name="keyterms"\r\n\r\n["AI", "agenda", "checklist"]',req.data)
            return BytesIO(json.dumps({"transcript":"Plan 8 sessions","language_code":"en-IN","language_probability":.83,"words":[{"text":"Plan","start":0.2,"end":0.7}]}).encode())
        d=transcribe(payload,"fake",opener)
        self.assertEqual(len(calls),1)
        self.assertEqual(d["words"],[{"text":"Plan","start":.2,"end":.7}])
        self.assertEqual(d["language_probability"],.83)
    def test_invalid_hints_and_metadata(self):
        from voice import decode_recording,transcribe
        from io import BytesIO
        for terms in (["x"]*13,["x"*65],"AI",["AI\nsecret"],[None]):
            with self.subTest(terms=terms):
                with self.assertRaises(ValueError):decode_recording({**self.recording(),"keyterms":terms})
        d=transcribe(self.recording("hi-IN"),"fake",lambda req,timeout:BytesIO(json.dumps({"transcript":"valid","language_code":"hi-IN","language_probability":.99,"words":[{"text":"bad","start":2,"end":1}]}).encode()))
        self.assertEqual(d["transcript"],"valid");self.assertIsNone(d["language_probability"]);self.assertEqual(d["words"],[])
    def test_empty_optional_vocabulary_omitted(self):
        from voice import transcribe
        from io import BytesIO
        def opener(req,timeout):
            self.assertNotIn(b'name="keyterms"',req.data)
            return BytesIO(b'{"transcript":"hello","language_code":"en-IN"}')
        self.assertEqual(transcribe(self.recording("en-IN"),"fake",opener)["transcript"],"hello")
    def test_multilingual_bulbul_requests(self):
        from voice import speak
        run={"options":[{"title":"Workshop agenda"}],"attempted":[],"receipt":None}
        for lang,phrase in [("te-IN","మార్గాలు"),("hi-IN","रास्ते"),("en-IN","possible routes")]:
            with self.subTest(lang=lang):
                encoded=base64.b64encode(b"ID3"+b"\x00"*32).decode()
                class MockResponse:
                    def __enter__(self):return self
                    def __exit__(self,*a):pass
                    def read(self,n):return json.dumps({"audios":[encoded]}).encode()
                def opener(req,timeout):
                    body=json.loads(req.data)
                    self.assertEqual(req.full_url,"https://api.sarvam.ai/text-to-speech")
                    self.assertEqual(body["model"],"bulbul:v3");self.assertEqual(body["speaker"],"shubh")
                    self.assertEqual(body["language_code"],lang);self.assertIn(phrase,body["text"])
                    self.assertEqual(body["pace"],0.9 if lang=="te-IN" else 1.0)
                    self.assertEqual(body["output_audio_codec"],"mp3");self.assertEqual(body["speech_sample_rate"],24000)
                    return MockResponse()
                self.assertEqual(speak(run,lang,"fake",opener)["audio"],encoded)
    def test_fixed_native_speech_prompts_and_exact_readback_payload(self):
        import voice,re
        from io import BytesIO
        ids=("work_language_offer","work_confirm_language_switch","work_welcome","more_details","work_recover_language","work_recover_intake","work_recover_confirm","work_recover_action")
        for answer in ids:
            self.assertIn(answer,voice.GUIDE_ANSWERS)
            for lang in ("en-IN","te-IN","hi-IN"):
                content=voice.guide_text(answer,lang)
                self.assertLessEqual(len(content),voice.MAX_SPEECH)
                if lang=="te-IN":self.assertRegex(content,r"[\u0c00-\u0c7f]")
                if lang=="hi-IN":self.assertRegex(content,r"[\u0900-\u097f]")
        for phrase in ("తెలుగు","హిందీ","ఇంగ్లీషు"):self.assertIn(phrase,voice.guide_text("work_language_offer","te-IN"))
        self.assertNotIn("use these words as my task",voice.guide_text("work_recover_intake","en-IN"))
        self.assertNotIn("ఇదే నా పని",voice.guide_text("work_recover_intake","te-IN"))
        self.assertNotIn("इन शब्दों को मेरा काम बनाएं",voice.guide_text("work_recover_intake","hi-IN"))
        for phrase in ("ఫలితం తయారు చేయండి","వివరాలు చూశాను ఫలితం తయారు చేయండి"):
            self.assertIn(phrase,voice.guide_text("work_confirm","te-IN"))
        for phrase in ("ఇదే నా పని","ఈ ప్రశ్న అడగండి"):self.assertIn(phrase,voice.WORK_READBACK_PROMPTS["te-IN"])
        for command in ("పిడిఎఫ్ సేవ్ చేయండి","డాక్యుమెంట్ డౌన్‌లోడ్ చేయండి","టెక్స్ట్ కాపీ చేయండి","ప్రింట్ పిడిఎఫ్","పిడిఎఫ్ డౌన్‌లోడ్ నిర్ధారించండి","డాక్యుమెంట్ డౌన్‌లోడ్ నిర్ధారించండి","టెక్స్ట్ కాపీ నిర్ధారించండి","ప్రింట్ పిడిఎఫ్ నిర్ధారించండి"):
            self.assertIn(command,voice.WORK_EXPORT_PROMPTS["te-IN"])
        self.assertLessEqual(len(voice.WORK_EXPORT_PROMPTS["te-IN"]),350)
        transcript="Maa college presentation, 3 students, Dec 27 10:00 AM, ₹600."
        exact=voice.work_task_readback(transcript,"te-IN")
        self.assertTrue(exact.startswith(transcript+" "))
        encoded=base64.b64encode(b"ID3"+bytes(32)).decode()
        calls=[]
        def fake(req,timeout):
            captured=json.loads(req.data);calls.append(captured)
            return BytesIO(json.dumps({"audios":[encoded]}).encode())
        # ROMAN-looking user speech must not be silently rewritten or
        # transliterated by TTS; only fixed extra narration is native script.
        self.assertEqual(voice.synthesize(exact,"te-IN","fake",fake)["text"],exact)
        self.assertEqual(calls[-1]["text"],exact);self.assertEqual(calls[-1]["pace"],0.9)
        for lang in ("en-IN","te-IN","hi-IN"):
            text=voice.guide_text("work_language_offer",lang)
            result=voice.speak_guide("work_language_offer",lang,"fake",fake)
            self.assertEqual(result["text"],text);self.assertEqual(calls[-1]["text"],text)
            self.assertEqual(calls[-1]["language_code"],lang)
            self.assertEqual(calls[-1]["pace"],0.9 if lang=="te-IN" else 1.0)
        before=len(calls)
        for lang in ("unknown","xx",None,["te-IN"]):
            with self.assertRaises(ValueError):voice.synthesize("Synthetic text",lang,"fake",fake)
        self.assertEqual(len(calls),before)

    def test_invalid_recording_no_call(self):
        from voice import decode_recording
        for payload in ({},{**self.recording(),"audio":"not a valid recording"},{**self.recording(),"language":"xx"}):
            with self.assertRaises(ValueError):decode_recording(payload)
    def test_voice_recovery_summary_is_honest(self):
        from voice import summary
        r={"options":[{"title":"test"}],"attempted":["0"],"receipt":None}
        self.assertIn("did not produce a verified file",summary(r,"en-IN"))
        r["receipt"]={ "sha256":"example"};r["valid_chain"]=True
        self.assertIn("verified",summary(r,"en-IN"))
    def test_voice_cap_and_global_cap(self):
        with tempfile.TemporaryDirectory() as t:
            store=Store(t);store.reserve_call(3,1)
            with self.assertRaises(ValueError):store.reserve_call(3,1)
            store.reserve_call(3);store.reserve_call(3)
            with self.assertRaises(ValueError):store.reserve_call(3)

if __name__=="__main__":unittest.main()
