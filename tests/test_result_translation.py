"""No provider credits: verify receipt-backed result previews through the public WSGI route."""
import io,json,sqlite3,tempfile,unittest
from pathlib import Path
from unittest.mock import Mock, patch
from engine import Action,digest,english_workshop_candidates,telugu_workshop_candidates
from limited_live import make_wsgi,END
from result_translation import MAX_SOURCE,corroborated_native_language,placeholder_tokens,translate,validate_preview
from sarvam import SarvamError
from server import Store

SRC="# Trip checklist\n- [ ] Confirm 10:30 AM timing by 29 December\n- [ ] Set ₹2,000 budget\n- [ ] Verify fare; unknown\nhttps://example.org/info"
# The validator deliberately preserves numeric order, so use a translation that retains that order.
TE="# ప్రయాణ జాబితా\n- [ ] 10:30 AM సమయాన్ని 29 డిసెంబర్ లోపు నిర్ధారించండి\n- [ ] ₹2,000 బడ్జెట్ పెట్టండి\n- [ ] ప్రయాణ ఛార్జీ నిర్ధారించండి; తెలియదు\nhttps://example.org/info"

class TranslationTests(unittest.TestCase):
    def test_adapter_uses_existing_model_and_checks_response(self):
        def fake(req,timeout):
            body=json.loads(req.data)
            self.assertEqual(body["model"],"sarvam-105b")
            self.assertEqual(body["messages"][1]["content"],SRC)
            self.assertEqual(body["response_format"]["json_schema"]["name"],"karya_translation")
            return io.BytesIO(json.dumps({"choices":[{"finish_reason":"stop","message":{"content":json.dumps({"content":TE})}}]}).encode())
        self.assertEqual(translate(SRC,"te-IN","fake-key",fake),TE)
        for altered in (TE.replace("2,000","3,000"),TE.replace("29","30"),TE.replace("10:30","10:00"),
                        TE.replace("- [ ] ","",1),TE.replace("example.org","example.com"),
                        TE.replace("₹",""),TE.replace("లోపు","నాడు"),TE+"\nExtra",SRC):
            with self.subTest(altered=altered):
                with self.assertRaises(SarvamError):validate_preview(SRC,"te-IN",altered)
        table="# Budget\n| Item | Amount |\n| --- | --- |\n| Travel | ₹2,000 |"
        table_te="# బడ్జెట్\n| అంశం | మొత్తం |\n| --- | --- |\n| ప్రయాణం | ₹2,000 |"
        self.assertEqual(validate_preview(table,"te-IN",table_te),table_te)
        with self.assertRaises(SarvamError):validate_preview(table,"te-IN",table_te.replace("| ప్రయాణం |","ప్రయాణం "))


    def test_actual_translation_fixture_date_time_reordered(self):
        # Captured controlled one-call provider output, run 52234941596.
        actual="# ట్రిప్ చెక్‌లిస్ట్\n- [ ] 29 డిసెంబర్ లోపు 10:30 AM టైమింగ్‌ను నిర్ధారించండి\n- [ ] ₹2,000 బడ్జెట్‌ను సెట్ చేయండి\n- [ ] ఛార్జీని ధృవీకరించండి; తెలియదు\nhttps://example.org/info"
        self.assertEqual(validate_preview(SRC,"te-IN",actual),actual)
        for corrupted in (actual.replace("10:30 AM","10:30 PM"),actual.replace("10:30 AM","10:30"),
                          actual.replace("డిసెంబర్","నవంబర్"),actual.replace("29 డిసెంబర్","30 డిసెంబర్"),
                          actual.replace("లోపు","నాడు"),actual.replace("10:30","10:31")):
            with self.subTest(corrupted=corrupted):
                with self.assertRaises(SarvamError):validate_preview(SRC,"te-IN",corrupted)
        hindi="# यात्रा सूची\n- [ ] 29 दिसंबर तक 10:30 AM का समय पक्का करें\n- [ ] ₹2,000 का बजट तय करें\n- [ ] किराया जाँचें; अज्ञात है\nhttps://example.org/info"
        self.assertEqual(validate_preview(SRC,"hi-IN",hindi),hindi)
        self.assertEqual(validate_preview(actual,"en-IN",SRC),SRC)
        self.assertEqual(validate_preview(hindi,"en-IN",SRC),SRC)
        with self.assertRaises(SarvamError):validate_preview(actual,"en-IN",SRC.replace("by 29","on 29"))
        with self.assertRaises(SarvamError):validate_preview(hindi,"en-IN",SRC.replace("by 29","on 29"))
        on_src=actual.replace("లోపు","నాడు")
        on_en=SRC.replace("by 29","on 29")
        self.assertEqual(validate_preview(on_src,"en-IN",on_en),on_en)
        with self.assertRaises(SarvamError):validate_preview(on_src,"en-IN",SRC)
        with self.assertRaises(SarvamError):validate_preview(SRC,"hi-IN",hindi.replace("दिसंबर","नवंबर"))
        with self.assertRaises(SarvamError):validate_preview("Travel budget ₹2,000; meals ₹500","te-IN","ప్రయాణ బడ్జెట్ ₹500; భోజనం ₹2,000")
        with self.assertRaises(SarvamError):validate_preview("Bring 2 bags for 4 guests","te-IN","4 సంచులు 2 అతిథులకు తీసుకురండి")
        with self.assertRaises(SarvamError):validate_preview("10:30 AM by 29 December, 4 guests","te-IN","29 డిసెంబర్ లోపు 10:30 AM, 4 అతిథులు")
        with self.assertRaises(SarvamError):validate_preview("By 29 December and on 30 November","te-IN","30 డిసెంబర్ లోపు మరియు 29 నవంబర్ నాడు")
        with self.assertRaises(SarvamError):validate_preview("10:30 AM and 6:00 PM","te-IN","6:00 PM మరియు 10:30 AM సమయాలు")

    def test_mixed_source_native_ordinal_and_attached_meridiem_preserve_facts(self):
        # Synthetic equivalent of a reported mixed-language document, not a
        # captured user's source or the unavailable provider response.
        source=("# College presentation - December 27\n\n"
                "**Context:** 3 students, 5 slides, budget ₹600, December 27 ఉదయం 10:00 AM-కు presentation.\n\n"
                "## Agenda\n- 10:00 AM: 3 students begin.\n- 10:05 AM: Introduction.\n"
                "- [ ] Confirm venue; unknown.\nhttps://example.org/agenda")
        te=("# కాలేజీ ప్రెజెంటేషన్ - 27వ డిసెంబర్\n\n"
            "**సందర్భం:** 3 మంది స్టూడెంట్స్, 5 స్లైడ్స్, బడ్జెట్ ₹600, 27వ డిసెంబర్ ఉదయం 10:00 AMకు ప్రెజెంటేషన్.\n\n"
            "## కార్యక్రమం\n- 10:00 AM: 3 మంది విద్యార్థులు ప్రారంభిస్తారు.\n- 10:05 AM: పరిచయం.\n"
            "- [ ] వేదికను నిర్ధారించండి; తెలియదు.\nhttps://example.org/agenda")
        en=source.replace("ఉదయం 10:00 AM-కు presentation.", "at 10:00 AM presentation.")
        hi=("# कॉलेज प्रस्तुति - 27 दिसंबर\n\n"
            "**संदर्भ:** 3 छात्र, 5 स्लाइड, बजट ₹600, 27 दिसंबर सुबह 10:00 AM प्रस्तुति।\n\n"
            "## कार्यक्रम\n- 10:00 AM: 3 छात्र शुरू करते हैं।\n- 10:05 AM: परिचय।\n"
            "- [ ] स्थान की पुष्टि करें; अज्ञात।\nhttps://example.org/agenda")
        for a,b,target in ((source,te,"te-IN"),(source,hi,"hi-IN"),(te,en,"en-IN"),
                           (te,hi,"hi-IN"),(hi,te,"te-IN")):
            with self.subTest(target=target):
                self.assertEqual(validate_preview(a,target,b),b)
        self.assertEqual(validate_preview(source,"te-IN",te.replace("AMకు","AMకి")),te.replace("AMకు","AMకి"))
        # Day-first and month-first ordinals are the same date, but explicit
        # deadline and appointment words must remain attached to the same date.
        deadline="Submit by December 27."
        native="డిసెంబర్ 27వ తేదీ లోపు సమర్పించండి."
        self.assertEqual(validate_preview(deadline,"te-IN",native),native)
        self.assertEqual(validate_preview(native,"en-IN",deadline),deadline)
        appointment="Meet on December 27."
        native_on="డిసెంబర్ 27వ తేదీన కలవండి."
        self.assertEqual(validate_preview(appointment,"te-IN",native_on),native_on)
        self.assertEqual(validate_preview(native_on,"en-IN",appointment),appointment)
        for a,b,target in (
            (deadline,native.replace("లోపు","నాడు"),"te-IN"),
            (native,deadline.replace("by","on"),"en-IN"),
            (native_on,appointment.replace("on","by"),"en-IN"),
            (source,te.replace("27వ డిసెంబర్","28వ డిసెంబర్",1),"te-IN"),
            (source,te.replace("27వ డిసెంబర్","27వ నవంబర్",1),"te-IN"),
            (source,te.replace("27వ డిసెంబర్","27వ రోజు",1),"te-IN"),
            (source,te.replace("10:00 AMకు","10:00 PMకు"),"te-IN"),
            (source,te.replace("10:00 AMకు","10:00కు"),"te-IN"),
            (source,te.replace("10:00 AMకు","10:00 AMకుSomething"),"te-IN"),
            (source,te.replace("10:00 AMకు","10:01 AMకు"),"te-IN"),
            (source,te.replace("₹600","₹601"),"te-IN"),
            (source,te.replace("3 మంది స్టూడెంట్స్, 5 స్లైడ్స్","5 మంది స్టూడెంట్స్, 3 స్లైడ్స్"),"te-IN"),
            (source,te.replace("## కార్యక్రమం","కార్యక్రమం"),"te-IN"),
            (source,te.replace("తెలియదు","నిర్ధారించారు"),"te-IN"),
            (source,te.replace("example.org","example.net"),"te-IN"),
        ):
            with self.subTest(target=target,b=b):
                with self.assertRaises(SarvamError):validate_preview(a,target,b)

    def test_actual_native_echo_and_script_label_inflation(self):
        # Actual controlled TE->EN call, run 52235816729: model echoed
        # this source verbatim instead of translating it.
        actual="# ట్రిప్ చెక్‌లిస్ట్\n- [ ] 29 డిసెంబర్ లోపు 10:30 AM టైమింగ్‌ను నిర్ధారించండి\n- [ ] ₹2,000 బడ్జెట్‌ను సెట్ చేయండి\n- [ ] ఛార్జీని ధృవీకరించండి; తెలియదు\nhttps://example.org/info"
        def response(content):
            def fake(req,timeout):
                body=json.loads(req.data)
                self.assertEqual(body["messages"][1]["content"],actual)
                prompt=body["messages"][0]["content"]
                self.assertIn("TARGET LANGUAGE: English",prompt)
                self.assertIn("source is predominantly written in Telugu",prompt)
                self.assertIn("Never echo the source unchanged",prompt)
                return io.BytesIO(json.dumps({"choices":[{"finish_reason":"stop","message":{"content":json.dumps({"content":content})}}]}).encode())
            return fake
        with self.assertRaises(SarvamError):translate(actual,"en-IN","fake-key",response(actual))
        self.assertEqual(translate(actual,"en-IN","fake-key",response(SRC)),SRC)
        # The guard cannot be fooled by substantial preserved URL text or
        # by changing one native character while leaving the rest native.
        native="# ప్రయాణం\n- [ ] వివరాలు తనిఖీ చేయండి\nKARYA PDF URL INR AM\nhttps://example.org/english-translation-words-should-not-count"
        for target in ("en-IN","hi-IN"):
            with self.assertRaises(SarvamError):validate_preview(native,target,native)
            with self.assertRaises(SarvamError):validate_preview(native,target,native.replace("ప్రయాణం","ప్రయాణము"))
        with self.assertRaises(SarvamError):
            validate_preview("# ప్రయాణం","en-IN","# PDF")
        english="# Trip\n- [ ] Check details\nKARYA PDF URL INR AM\nhttps://example.org/english-translation-words-should-not-count"
        hindi="# यात्रा\n- [ ] विवरण जाँचें\nKARYA PDF URL INR AM\nhttps://example.org/english-translation-words-should-not-count"
        self.assertEqual(validate_preview(native,"en-IN",english),english)
        self.assertEqual(validate_preview(native,"hi-IN",hindi),hindi)

    def test_explicit_uncertainty_preserved_without_claiming_general_semantics(self):
        en="The venue is not confirmed"
        te="వేదిక ఇంకా నిర్ధారణ కాలేదు"
        hi="स्थान की पुष्टि नहीं हुई है"
        for source,target,valid,flipped in (
            (en,"te-IN",te,"వేదిక నిర్ధారించబడింది"),
            (en,"hi-IN",hi,"स्थान की पुष्टि हुई है"),
            (te,"en-IN",en,"The venue is confirmed"),
            (hi,"en-IN",en,"The venue is confirmed"),
            ("Fare unverified","te-IN","ఛార్జీ ధృవీకరించబడలేదు","ఛార్జీ ధృవీకరించబడింది"),
            ("Fare unknown","hi-IN","किराया अज्ञात","किराया ज्ञात"),
        ):
            with self.subTest(source=source,target=target):
                self.assertEqual(validate_preview(source,target,valid),valid)
                with self.assertRaises(SarvamError):validate_preview(source,target,flipped)
        # Not a blanket negation rule: no explicit uncertainty about this fact.
        self.assertEqual(validate_preview("The venue is not unknown","te-IN","వేదిక తెలుసు"),"వేదిక తెలుసు")

    def test_full_workshop_native_uncertainty_equivalents_and_positive_reversals(self):
        # Same canonical 331-byte fixed sample used in the observed production
        # failure. Equivalent native wording here is a synthetic replay, not the
        # unavailable live response nor proof of the exact production cause.
        source=english_workshop_candidates()[0].content
        self.assertEqual(digest(source.encode()),"066e2c7db4e783a6414fa4fb4cae50181e6c7386d25eb06bf9b578ed0765b0b1")
        te="# కోడింగ్ క్లబ్: ప్రారంభ కార్యశాల ప్రణాళిక\n\nశనివారం | 15 మంది ప్రారంభ విద్యార్థులు | ఉచితం\n\n- 5 నిమిషాలు: పరిచయాలు, లక్ష్యాలు\n- 10 నిమిషాలు: చిన్న కోడ్ డెమో\n- 20 నిమిషాలు: జంటలు లేదా చిన్న బృందాలలో సాధన\n- 10 నిమిషాలు: ప్రశ్నలు, తదుపరి అడుగులు\n\nమొత్తం: 45 నిమిషాలు.\nవేదిక: ఇంకా ఖరారు చేయలేదు.\nతదుపరి అడుగు: వేదిక, అందుబాటులో ఉన్న పరికరాలను నిర్ధారించండి.\n"
        hi="# कोडिंग क्लब: शुरुआती कार्यशाला का कार्यक्रम\n\nशनिवार | 15 शुरुआती छात्र | निःशुल्क\n\n- 5 मिनट: परिचय और लक्ष्य\n- 10 मिनट: छोटा कोड प्रदर्शन\n- 20 मिनट: जोड़े या छोटे समूहों में अभ्यास\n- 10 मिनट: प्रश्न और अगले कदम\n\nकुल: 45 मिनट।\nस्थान: अभी तय नहीं हुआ है।\nअगला कदम: स्थान और उपलब्ध उपकरणों की पुष्टि करें।\n"
        for target,valid,bad in (
            ("te-IN",te,te.replace("ఇంకా ఖరారు చేయలేదు","ఖరారు చేశారు")),
            ("hi-IN",hi,hi.replace("अभी तय नहीं हुआ है","तय हो गया है")),
        ):
            with self.subTest(target=target):
                self.assertEqual(validate_preview(source,target,valid),valid)
                self.assertEqual(validate_preview(valid,"en-IN",source),source)
                with self.assertRaisesRegex(SarvamError,"explicit uncertainty"):
                    validate_preview(source,target,bad)
                with self.assertRaisesRegex(SarvamError,"explicit uncertainty"):
                    validate_preview(valid,"en-IN",source.replace("not confirmed","confirmed"))
        unverified="Live fares and temple timings are unverified."
        equivalent="ప్రస్తుత ఛార్జీలు, ఆలయ సమయాలు ధృవీకరించబడని వివరాలు."
        self.assertEqual(validate_preview(unverified,"te-IN",equivalent),equivalent)
        with self.assertRaisesRegex(SarvamError,"explicit uncertainty"):
            validate_preview(unverified,"te-IN","ప్రస్తుత ఛార్జీలు, ఆలయ సమయాలు ధృవీకరించబడిన వివరాలు.")
        # Exercise the receipt-backed endpoint logic with the entire fixture.
        with tempfile.TemporaryDirectory() as temp:
            store=Store(temp);run=store.create("Fictional workshop","demo",english_workshop_candidates())
            saved=store.execute(run["id"],"0",True);reserve=Mock()
            with patch("result_translation.translate",return_value=te) as provider:
                preview=store.result_preview(run["id"],"te-IN","fake-key",reserve)
                self.assertEqual(preview["content"],te)
                self.assertEqual(preview["sha256"],digest(te.encode()))
                self.assertEqual(preview["source_sha256"],saved["receipt"]["sha256"])
                reserve.assert_called_once();provider.assert_called_once()
            self.assertEqual(store.artifact(run["id"],"0"),source.encode())
            self.assertEqual(store.get_run(run["id"])["receipt"],saved["receipt"])
        # Positive assertions are not mistaken for uncertainty.
        self.assertEqual(validate_preview("Venue confirmed.","hi-IN","स्थान तय हुआ है।"),"स्थान तय हुआ है।")
        self.assertEqual(validate_preview("Venue confirmed.","te-IN","వేదిక ఖరారు చేశారు."),"వేదిక ఖరారు చేశారు.")

    def test_actual_live_workshop_missing_blank_lines_repaired_without_content_changes(self):
        # Actual one-call provider output from run 52259743643, job 161610399321.
        source=english_workshop_candidates()[0].content
        self.assertEqual(digest(source.encode()),"066e2c7db4e783a6414fa4fb4cae50181e6c7386d25eb06bf9b578ed0765b0b1")
        actual="# కోడింగ్ క్లబ్: బిగినర్ వర్క్‌షాప్ ఎజెండా\nశనివారం | 15 మంది బిగినర్స్ | ఉచితం\n- 5 నిమిషాలు: పరిచయాలు మరియు లక్ష్యాలు\n- 10 నిమిషాలు: చిన్న కోడ్ డెమోన్‌స్ట్రేషన్\n- 20 నిమిషాలు: జంటలుగా లేదా చిన్న గ్రూపులుగా ప్రాక్టీస్\n- 10 నిమిషాలు: ప్రశ్నలు మరియు తదుపరి దశలు\nమొత్తం: 45 నిమిషాలు.\nవేదిక: ఇంకా నిర్ధారించబడలేదు.\nతదుపరి దశ: వేదిక మరియు అందుబాటులో ఉన్న పరికరాలను నిర్ధారించడం."
        restored="# కోడింగ్ క్లబ్: బిగినర్ వర్క్‌షాప్ ఎజెండా\n\nశనివారం | 15 మంది బిగినర్స్ | ఉచితం\n\n- 5 నిమిషాలు: పరిచయాలు మరియు లక్ష్యాలు\n- 10 నిమిషాలు: చిన్న కోడ్ డెమోన్‌స్ట్రేషన్\n- 20 నిమిషాలు: జంటలుగా లేదా చిన్న గ్రూపులుగా ప్రాక్టీస్\n- 10 నిమిషాలు: ప్రశ్నలు మరియు తదుపరి దశలు\n\nమొత్తం: 45 నిమిషాలు.\nవేదిక: ఇంకా నిర్ధారించబడలేదు.\nతదుపరి దశ: వేదిక మరియు అందుబాటులో ఉన్న పరికరాలను నిర్ధారించడం."
        self.assertEqual(validate_preview(source,"te-IN",actual),restored)
        self.assertEqual([line for line in restored.splitlines() if line.strip()],actual.splitlines())
        self.assertEqual(validate_preview(source,"te-IN",restored),restored) # idempotent cache read
        self.assertEqual(validate_preview(source,"te-IN",actual.replace("\n","\n\n",1)),restored)
        lines=actual.splitlines()
        invalid=[
            actual.replace("15 మంది","16 మంది"),
            actual.replace("నిర్ధారించబడలేదు","నిర్ధారించబడింది"),
            "\n".join(lines[:4]+lines[5:]), # missing 20-minute substantive line
            actual+"\nమరొక పని చేయండి.", # added substantive line
            "\n".join(lines[:2]+[lines[3],lines[2]]+lines[4:]), # numeric bullets swapped
            actual.replace("ఉచితం","ఉచితం https://example.org"),
        ]
        for bad in invalid:
            with self.subTest(bad=bad):
                with self.assertRaises(SarvamError):validate_preview(source,"te-IN",bad)
        def fake(req,timeout):
            return io.BytesIO(json.dumps({"choices":[{"finish_reason":"stop","message":{"content":json.dumps({"content":actual})}}]}).encode())
        self.assertEqual(translate(source,"te-IN","fake-key",fake),restored)
        with tempfile.TemporaryDirectory() as temp:
            store=Store(temp);run=store.create("Fictional workshop","demo",english_workshop_candidates())
            saved=store.execute(run["id"],"0",True);reserve=Mock()
            with patch("result_translation.translate",return_value=actual) as provider:
                preview=store.result_preview(run["id"],"te-IN","fake-key",reserve)
                self.assertEqual(preview["content"],restored)
                self.assertEqual(preview["sha256"],digest(restored.encode()))
                self.assertEqual(preview["source_sha256"],saved["receipt"]["sha256"])
                cached=store.result_preview(run["id"],"te-IN","fake-key",reserve)
                self.assertTrue(cached["cached"]);self.assertEqual(cached["content"],restored)
                reserve.assert_called_once();provider.assert_called_once()
            self.assertEqual(store.artifact(run["id"],"0"),source.encode())
            self.assertEqual(store.get_run(run["id"])["receipt"],saved["receipt"])

    def test_same_target_mixed_requested_locale_is_not_a_confirmed_source(self):
        mixed="# College presentation\n**సందర్భం:** 3 మంది విద్యార్థులు, 5 స్లైడ్స్, ₹600.\n- Review slides; unknown venue."
        te="# కాలేజీ ప్రెజెంటేషన్\n**సందర్భం:** 3 మంది విద్యార్థులు, 5 స్లైడ్స్, ₹600.\n- స్లైడ్స్ సమీక్షించండి; వేదిక తెలియదు."
        known="# కాలేజీ ప్రెజెంటేషన్\n- AI సాంకేతిక పరిచయం మరియు PDF సమీక్షించండి.\nhttps://example.org/info"
        self.assertIsNone(corroborated_native_language(mixed,"te-IN"))
        self.assertEqual(corroborated_native_language(known,"te-IN"),"te-IN")
        self.assertIsNone(corroborated_native_language("Nenu 3 students ki slides tayaru cheyali","en-IN"))
        self.assertIsNone(corroborated_native_language("Nenu 3 students ki slides tayaru cheyali","te-IN"))
        echo=mixed.replace("; unknown venue","")
        for lang in ("en-IN","te-IN"):
            with self.assertRaisesRegex(SarvamError,"echoed the source"):
                validate_preview(echo,lang,echo)
            with self.assertRaises(SarvamError):validate_preview(mixed,lang,mixed)
        self.assertEqual(validate_preview(mixed,"te-IN",te),te)
        with tempfile.TemporaryDirectory() as temp:
            store=Store(temp);reserve=Mock()
            actions=[Action("0","Plan","markdown",mixed,.9,.9,2,.1,"Review"),
                     Action("1","Alternative","markdown",mixed.replace("College","Alternate"),.8,.8,3,.1,"Review")]
            run=store.create("Fictional presentation","prism",actions,output_language="te-IN")
            saved=store.execute(run["id"],"0",True)
            self.assertIsNone(saved["source_language"])
            with patch("result_translation.translate",return_value=te) as provider:
                preview=store.result_preview(run["id"],"te-IN","fake-key",reserve)
                self.assertEqual(preview["kind"],"translation_preview")
                self.assertIsNone(preview["source_language"])
                self.assertEqual(preview["content"],te)
                self.assertNotEqual(preview["sha256"],saved["receipt"]["sha256"])
                self.assertTrue(store.result_preview(run["id"],"te-IN","fake-key",reserve)["cached"])
                reserve.assert_called_once();provider.assert_called_once()
            self.assertEqual(store.artifact(run["id"],"0"),mixed.encode())
            self.assertEqual(store.get_run(run["id"])["receipt"],saved["receipt"])
            self.assertEqual(store.get_run(run["id"])["head"],saved["head"])
            for language,candidates in (("te-IN",telugu_workshop_candidates()),("en-IN",english_workshop_candidates())):
                with self.subTest(language=language):
                    demo=store.create("Fixed sample","demo",candidates)
                    demo=store.execute(demo["id"],"0",True)
                    self.assertEqual(demo["source_language"],language)
                    with patch("result_translation.translate") as provider:
                        original=store.result_preview(demo["id"],language,None,reserve)
                        self.assertEqual(original["kind"],"original")
                        self.assertEqual(original["sha256"],demo["receipt"]["sha256"])
                        provider.assert_not_called()
            reserve.assert_called_once()

    def test_source_length_cap_keeps_original_and_same_language_without_reservation(self):
        with tempfile.TemporaryDirectory() as temp:
            store=Store(temp)
            content="# ముసాయిదా\n"+"క"*(MAX_SOURCE+1)
            actions=[Action("0","Plan","markdown",content,.9,.9,2,.1,"Review"),
                     Action("1","Alternative","markdown",content.replace("ముసాయిదా","ప్రత్యామ్నాయం"),.8,.8,3,.1,"Review")]
            run=store.create("A long but valid draft","prism",actions,output_language="te-IN")
            saved=store.execute(run["id"],"0",True)
            reserve=Mock()
            with patch("result_translation.translate") as provider:
                same=store.result_preview(run["id"],"te-IN","fake-key",reserve)
                self.assertEqual(same["kind"],"original")
                self.assertEqual(same["content"],content)
                with self.assertRaisesRegex(ValueError,"too long"):
                    store.result_preview(run["id"],"en-IN","fake-key",reserve)
                reserve.assert_not_called();provider.assert_not_called()
            self.assertEqual(store.get_run(run["id"])["receipt"],saved["receipt"])
            self.assertEqual(store.artifact(run["id"],"0"),content.encode())

    def test_explicit_relation_is_bound_to_each_named_date_not_a_line_wide_keyword(self):
        # Independent synthetic reproducer: the old line-wide check accepted a
        # deadline swapped with a meeting date, even though all digits were intact.
        en="Submit the report by 9 February and attend the meeting on 10 February."
        te="9 ఫిబ్రవరి లోపు నివేదిక సమర్పించండి మరియు 10 ఫిబ్రవరి నాడు సమావేశానికి హాజరు కండి."
        hi="9 फ़रवरी तक रिपोर्ट जमा करें और 10 फ़रवरी को बैठक में शामिल हों।"
        te_swapped="9 ఫిబ్రవరి నాడు నివేదిక సమర్పించండి మరియు 10 ఫిబ్రవరి లోపు సమావేశానికి హాజరు కండి."
        hi_swapped="9 फ़रवरी को रिपोर्ट जमा करें और 10 फ़रवरी तक बैठक में शामिल हों।"
        for source,target,valid,bad in (
            (en,"te-IN",te,te_swapped),(en,"hi-IN",hi,hi_swapped),
            (te,"hi-IN",hi,hi_swapped),(hi,"te-IN",te,te_swapped),
            (te,"en-IN",en,en.replace("by 9","on 9").replace("on 10","by 10")),
            (hi,"en-IN",en,en.replace("by 9","on 9").replace("on 10","by 10")),
        ):
            with self.subTest(source=source,target=target):
                self.assertEqual(validate_preview(source,target,valid),valid)
                with self.assertRaises(SarvamError):validate_preview(source,target,bad)
        # Reverse order of relation types, not dates. Valid translations were
        # previously rejected because the first English 'on' saw a later 'by'.
        first_on="Attend the meeting on 9 February; submit the report by 10 February."
        first_on_te="9 ఫిబ్రవరి నాడు సమావేశానికి హాజరు కండి; 10 ఫిబ్రవరి లోపు నివేదిక సమర్పించండి."
        first_on_hi="9 फ़रवरी को बैठक में शामिल हों; 10 फ़रवरी तक रिपोर्ट जमा करें।"
        self.assertEqual(validate_preview(first_on,"te-IN",first_on_te),first_on_te)
        self.assertEqual(validate_preview(first_on,"hi-IN",first_on_hi),first_on_hi)
        # Unrelated temporal vocabulary cannot satisfy a deadline marker.
        with self.assertRaises(SarvamError):
            validate_preview("Submit by 9 February; check the venue.",
                             "te-IN","9 ఫిబ్రవరి నాడు సమర్పించండి; ముందుగా వేదికను తనిఖీ చేయండి.")
        # Keep legitimate date position changes and date plus time grammar.
        timed="Confirm 10:30 AM by 9 February."
        self.assertEqual(validate_preview(timed,"te-IN",
            "9 ఫిబ్రవరి లోపు 10:30 AM సమయాన్ని నిర్ధారించండి."),
            "9 ఫిబ్రవరి లోపు 10:30 AM సమయాన్ని నిర్ధారించండి.")
        direct="Confirm by 9 February at 10:30 AM."
        self.assertEqual(validate_preview(direct,"te-IN",
            "9 ఫిబ్రవరి 10:30 AM లోపు నిర్ధారించండి."),
            "9 ఫిబ్రవరి 10:30 AM లోపు నిర్ధారించండి.")
        self.assertEqual(validate_preview("Send by February 9.","hi-IN","9 फ़रवरी तक भेजें।"),"9 फ़रवरी तक भेजें।")
        # Unlabelled dates and date placeholders remain valid, while the
        # existing calendar and placeholder guards are unchanged.
        neutral="February 9 is the first event."
        self.assertEqual(validate_preview(neutral,"hi-IN","9 फ़रवरी पहला कार्यक्रम है।"),"9 फ़रवरी पहला कार्यक्रम है।")
        self.assertEqual(validate_preview("Send by [Date].","te-IN","[Date] లోపు పంపండి."),"[Date] లోపు పంపండి.")
        with self.assertRaises(SarvamError):validate_preview(en,"te-IN",te.replace("ఫిబ్రవరి","మార్చి",1))

    def test_unresolved_fill_in_fields_are_not_translated_or_invented(self):
        # Baseline accepted fabricated Ravi/Ramesh in place of user fields.
        source="# Letter\nDear [Your Name], please confirm the meeting.\nSign: [Signature]"
        valid="# पत्र\nप्रिय [Your Name], कृपया बैठक की पुष्टि करें।\nहस्ताक्षर: [Signature]"
        self.assertEqual(validate_preview(source,"hi-IN",valid),valid)
        for bad in (
            "# पत्र\nरवि जी, कृपया बैठक की पुष्टि करें।\nहस्ताक्षर: रमेश",
            valid.replace("[Your Name]","रवि"),
            valid.replace("[Signature]",""),
            valid.replace("[Your Name]","[आपका नाम]"),
            valid.replace("[Your Name]","[Recipient Name]"),
            valid.replace("[Signature]","[Signature] [Date]"),
        ):
            with self.subTest(bad=bad):
                with self.assertRaisesRegex(SarvamError,"unresolved fill-in"):
                    validate_preview(source,"hi-IN",bad)
        source="Send the invitation to [Name] on [Date]."
        valid="ఆహ్వానాన్ని [Name] కు [Date] న పంపండి."
        self.assertEqual(validate_preview(source,"te-IN",valid),valid)
        with self.assertRaisesRegex(SarvamError,"unresolved fill-in"):
            validate_preview(source,"te-IN",valid.replace("[Name]","[Date]",1).replace("[Date] న","[Name] న"))
        table="| Supplier | [Name] | Unknown |\n| --- | --- | --- |"
        valid="| సరఫరాదారు | [Name] | తెలియదు |\n| --- | --- | --- |"
        self.assertEqual(validate_preview(table,"te-IN",valid),valid)
        with self.assertRaisesRegex(SarvamError,"unresolved fill-in"):
            validate_preview(table,"te-IN",valid.replace("[Name] | తెలియదు","తెలియదు | [Name]"))
        native="దయచేసి [మీ పేరు] నమోదు చేయండి."
        self.assertEqual(validate_preview(native,"en-IN","Please enter [మీ పేరు]."),"Please enter [మీ పేరు].")
        hindi="कृपया [आपका नाम] दर्ज करें।"
        self.assertEqual(validate_preview(hindi,"te-IN","దయచేసి [आपका नाम] నమోదు చేయండి."),"దయచేసి [आपका नाम] నమోదు చేయండి.")
        with self.assertRaisesRegex(SarvamError,"unresolved fill-in"):
            validate_preview(hindi,"en-IN","Please enter your name.")
        # Double brackets are a deliberate blank marker even with an uncommon label.
        self.assertEqual(placeholder_tokens("Ask [[reference contact]] first."),[("[[reference contact]]",0)])
        # The model prompt promises the guard rather than relying on correction or an additional call.
        def fake(req,timeout):
            body=json.loads(req.data)
            self.assertIn("Do not fill, add, remove or translate these labels",body["messages"][0]["content"])
            return io.BytesIO(json.dumps({"choices":[{"finish_reason":"stop","message":{"content":json.dumps({"content":"Please enter [మీ పేరు]."})}}]}).encode())
        self.assertEqual(translate(native,"en-IN","fake-key",fake),"Please enter [మీ పేరు].")

    def test_bracketed_prose_citations_and_markdown_links_are_not_fill_in_fields(self):
        for ordinary in (
            "[Name](https://example.org)", "![Name](https://example.org)",
            "[Name][Date]", "[Date]: https://example.org", "[^Date]",
            "[1]", "[x]", "[ ]", "[for reference]", "array[Name]", r"\[Name\]",
        ):
            with self.subTest(ordinary=ordinary):
                self.assertEqual(placeholder_tokens(ordinary),[])
        self.assertEqual(placeholder_tokens("[Add specific facts and recipient details.]"),
                         [("[Add specific facts and recipient details.]",0)])
        source="- [ ] Read [Name](https://example.org) [for reference] [1]"
        valid="- [ ] [పేరు](https://example.org) చదవండి [సూచన కోసం] [1]"
        self.assertEqual(validate_preview(source,"te-IN",valid),valid)
        # Exact previous controlled provider outputs still pass.
        actual_te="# ట్రిప్ చెక్‌లిస్ట్\n- [ ] 29 డిసెంబర్ లోపు 10:30 AM టైమింగ్‌ను నిర్ధారించండి\n- [ ] ₹2,000 బడ్జెట్‌ను సెట్ చేయండి\n- [ ] ఛార్జీని ధృవీకరించండి; తెలియదు\nhttps://example.org/info"
        actual_hi="# ट्रिप चेकलिस्ट\n- [ ] 29 दिसंबर तक 10:30 AM टाइमिंग कन्फर्म करें\n- [ ] ₹2,000 बजट सेट करें\n- [ ] किराया वेरिफाई करें; अज्ञात\nhttps://example.org/info"
        self.assertEqual(validate_preview(SRC,"te-IN",actual_te),actual_te)
        self.assertEqual(validate_preview(SRC,"hi-IN",actual_hi),actual_hi)

    def test_public_session_verified_source_cache_and_budget(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            key=root/"key";key.write_text("fake-key-only-for-tests");key.chmod(0o600)
            app=make_wsgi("https://example.pythonanywhere.com",root/"quota.sqlite",key,root/"sessions",clock=lambda:END-1)
            def req(path,body=None,cookie="",origin="https://example.pythonanywhere.com"):
                raw=json.dumps(body or {}).encode()
                env={"PATH_INFO":path,"REQUEST_METHOD":"POST" if body is not None else "GET",
                     "HTTP_HOST":"example.pythonanywhere.com","HTTP_ORIGIN":origin,"HTTP_COOKIE":cookie,
                     "CONTENT_TYPE":"application/json","CONTENT_LENGTH":str(len(raw)),"wsgi.input":io.BytesIO(raw)}
                result=[]
                data=b"".join(app(env,lambda status,headers:result.extend([int(status.split()[0]),dict(headers)])))
                return result[0],result[1],data
            cookie=req("/")[1]["Set-Cookie"].split(";")[0]
            other=req("/")[1]["Set-Cookie"].split(";")[0]
            self.assertEqual(json.loads(req("/api/status",cookie=cookie)[2])["translation_max_source_chars"],MAX_SOURCE);
            def post(path,body,who=cookie,origin="https://example.pythonanywhere.com"):
                code,_,data=req(path,body,who,origin);return code,json.loads(data)
            def reserved():
                with sqlite3.connect(root/"quota.sqlite") as con:return con.execute("SELECT count(*) FROM reservations WHERE model='105b'").fetchone()[0]
            candidates=[Action("0","Plan","markdown",SRC,.9,.9,2,.1,"Review unknowns"),
                        Action("1","Alternative","markdown",SRC.replace("Trip checklist","Alternate trip checklist"),.8,.8,5,.1,"Review")]
            with patch("sarvam.plan",return_value=candidates),patch("sarvam.critique",side_effect=SarvamError("mock unavailable")):
                code,planned=post("/api/plan",{"mode":"prism","goal":"Trip checklist","output_language":"en-IN"})
            self.assertEqual(code,200)
            rid=planned["id"]; payload={"run":rid,"language":"te-IN","consent":True}; before=reserved()
            with patch("result_translation.translate",return_value=TE) as provider:
                self.assertEqual(post("/api/result/translate",payload)[0],400) # no approved artifact
                self.assertEqual(post("/api/result/translate",{**payload,"consent":False})[0],400)
                self.assertEqual(reserved(),before); provider.assert_not_called()
                code,saved=post("/api/execute",{"run":rid,"action":"0","approve":True})
                self.assertEqual(code,200)
                original=saved["receipt"]; original_head=saved["head"]
                self.assertEqual(post("/api/result/translate",payload,other)[0],400)
                self.assertEqual(post("/api/result/translate",payload,cookie,"https://invalid.example")[0],403)
                self.assertEqual(post("/api/result/translate",{**payload,"text":"injected"})[0],400)
                self.assertEqual(reserved(),before);provider.assert_not_called()
                code,preview=post("/api/result/translate",payload)
                self.assertEqual(code,200);self.assertEqual(preview["kind"],"translation_preview")
                self.assertEqual(preview["content"],TE);self.assertEqual(preview["sha256"],digest(TE.encode()))
                self.assertEqual(preview["source_sha256"],original["sha256"]);self.assertFalse(preview["cached"])
                self.assertEqual(reserved(),before+1);provider.assert_called_once()
                code,cached=post("/api/result/translate",payload)
                self.assertEqual(code,200);self.assertTrue(cached["cached"]);self.assertEqual(cached["content"],TE)
                # The explicit English request is not proof of actual language.
                # A cached Telugu variant stays unchanged; an explicit English
                # selection can request its own separate reviewed result.
                self.assertIsNone(saved["source_language"])
                with patch("result_translation.translate",return_value=SRC) as english:
                    code,same=post("/api/result/translate",{**payload,"language":"en-IN"})
                    self.assertEqual(code,200);self.assertEqual(same["kind"],"translation_preview")
                    self.assertEqual(same["content"],SRC);english.assert_called_once()
                self.assertEqual(reserved(),before+2);provider.assert_called_once()
                run=json.loads(req("/api/run/"+rid,cookie=cookie)[2])
                self.assertEqual(run["receipt"],original);self.assertEqual(run["head"],original_head)
                self.assertEqual(req(original["download"],cookie=cookie)[2],SRC.encode())
                # A rejected model output consumes one reservation; it is not returned or cached.
                with patch("result_translation.translate",return_value=TE):
                    self.assertEqual(post("/api/result/translate",{**payload,"language":"hi-IN"})[0],502)
                self.assertEqual(reserved(),before+3)
                with sqlite3.connect(root/"quota.sqlite") as con:
                    self.assertEqual(con.execute("SELECT count(*) FROM reservations WHERE model='105b'").fetchone()[0],before+3)
                run=json.loads(req("/api/run/"+rid,cookie=cookie)[2])
                self.assertEqual(run["receipt"],original);self.assertEqual(run["head"],original_head)
                key.unlink()
                self.assertEqual(post("/api/result/translate",payload)[0],403) # inactive trial refuses endpoint
