"""No-credit checks for explicit, counted presentation deliverables."""
import json
import re
from pathlib import Path
import unittest
from unittest.mock import patch
from presentation_contract import (student_presentation_contract, student_presentation_issues,
                                   student_presentation_prompt,student_presentation_pair_distinct,_presentation_row_key)
from sarvam import plan, SarvamError, _WELCOME_GOALS, PLAN_FORMAT

GOALS=(
    "College presentation tomorrow at 10 AM. Three students, five slides. Give a slide outline, team roles and final checklist.",
    "Maa college project presentation repu. Mugguru students, aidu slides. Outline, team roles and checklist ivvandi.",
    "College project kal present karna hai. Teen students, paanch slides. Outline, team roles aur checklist dein.",
    "మా కాలేజీ ప్రాజెక్ట్ ప్రెజెంటేషన్ రేపు. మూడు విద్యార్థులు, ఐదు స్లైడ్లు. స్లైడ్ రూపురేఖలు, బృంద బాధ్యతలు, చివరి తనిఖీ జాబితా ఇవ్వండి.",
    "कॉलेज प्रस्तुति कल है। तीन छात्र, पाँच स्लाइडें। स्लाइड रूपरेखा, टीम की भूमिकाएँ और अंतिम जाँच सूची दें।",
    "మా కాలేజీ ప్రెజెంటేషన్ రేపు. 3 స్టూడెంట్స్, 5 స్లైడ్స్. అవుట్‌లైన్, టీమ్ రోల్స్, ఫైనల్ చెక్‌లిస్ట్ ఇవ్వండి.",
)
SPEC={"slides":5,"members":3,"duration_unprovided":True}
EN="""# College project presentation
Context: Three students, five slides, tomorrow 10 AM. Duration unconfirmed.
## Slide outline
1. Explain the problem and its purpose.
2. Define the first key concept.
3. Illustrate the concept with an example.
4. Discuss evidence and limitations.
5. Summarize conclusions and questions.
## Team roles
1. Student A writes the introduction and checks the topic.
2. Student B prepares the illustrated example and evidence.
3. Student C verifies conclusions, coordinates rehearsal and backs up the file.
## Final checklist
- [ ] Verify facts and references.
- [ ] Save the five-slide deck and backup PDF.
- [ ] Rehearse the transitions before tomorrow.
First action: Open the outline and write the title of slide 1."""
TE="""# కాలేజీ ప్రాజెక్ట్ ప్రెజెంటేషన్
మూడు విద్యార్థులు, ఐదు స్లైడ్లు. వ్యవధి తెలియదు.
## స్లైడ్ రూపురేఖలు
1. సమస్యను వివరించండి.
2. ప్రధాన భావన చెప్పండి.
3. ఉదాహరణను చూపించండి.
4. ఆధారాలు మరియు పరిమితులు వివరించండి.
5. ఫలితాలను సంక్షిప్తంగా చెప్పండి.
## బృంద బాధ్యతలు
1. విద్యార్థి ఒకరు పరిచయం రాయాలి.
2. రెండవ విద్యార్థి ఉదాహరణలు సిద్ధం చేయాలి.
3. మూడవ విద్యార్థి ఆధారాలు ధృవీకరించాలి.
## చివరి తనిఖీ జాబితా
- [ ] విషయాలు సరిచూడండి.
- [ ] స్లైడ్లను సేవ్ చేయండి.
- [ ] ప్రాక్టీస్ చేయండి.
మొదటి చర్య: స్లైడ్ 1 శీర్షిక రాయండి."""
HI="""# कॉलेज प्रस्तुति
तीन छात्र, पाँच स्लाइडें। अवधि तय नहीं।
## स्लाइड रूपरेखा
1. समस्या का परिचय दें।
2. मुख्य अवधारणा समझाएँ।
3. उदाहरण तैयार करें।
4. प्रमाण और सीमाएँ बताएँ।
5. निष्कर्ष लिखें।
## टीम की भूमिकाएँ
1. छात्र एक परिचय तैयार करे।
2. छात्र दो उदाहरण बनाए।
3. छात्र तीन प्रमाण और निष्कर्ष जाँचे।
## अंतिम जाँच सूची
- [ ] तथ्य जाँचें।
- [ ] प्रस्तुति और बैकअप सेव करें।
- [ ] बोलने का अभ्यास करें।
पहला कदम: स्लाइड 1 का शीर्षक लिखें।"""
def response(a,b):
    def row(title,content):
        return {"title":title,"tool":"markdown","content":content,"p":.8,"benefit":.7,"minutes":4,"risk":.2,"caveat":"Confirm details"}
    return {"choices":[{"finish_reason":"stop","message":{"content":json.dumps({"candidates":[row("Option A",a),row("Option B",b)]},ensure_ascii=False)}}]}
class StudentPresentation(unittest.TestCase):
    def test_explicit_multilingual_contract(self):
        for goal in GOALS:
            with self.subTest(goal=goal):
                self.assertEqual(student_presentation_contract(goal),SPEC)
        for locale in _WELCOME_GOALS:
            self.assertEqual(student_presentation_contract(locale[0]),{"slides":6,"members":4,"duration_unprovided":True})
        self.assertFalse(student_presentation_contract(GOALS[0]+" Presentation duration is 15 minutes.")["duration_unprovided"])
        self.assertTrue(student_presentation_contract(GOALS[0]+" Practice for 15 minutes.")["duration_unprovided"])
    def test_ambiguous_or_unrelated_requests_unchanged(self):
        for goal in (
            "Prepare a college project outline, team roles and checklist.",
            GOALS[0].replace("five slides","five or six slides"),
            GOALS[0].replace("five slides","at least five slides"),
            GOALS[0].replace("five slides","around five slides"),
            GOALS[0].replace("five slides","five slides or add six slides"),
            GOALS[0].replace("slide outline","online team role"),
            GOALS[5].replace("అవుట్‌లైన్","ఆన్‌లైన్"),
            GOALS[0]+" The checklist is optional.",
            GOALS[0].replace("final checklist","no checklist"),
            "For work, compare five slides and three team members in a slide outline, team roles and checklist.",
            "Plan a one-day temple trip for five people. Give a checklist.",
        ):
            with self.subTest(goal=goal):self.assertIsNone(student_presentation_contract(goal))
        with patch("sarvam.structured_request") as req:
            plan("Prepare a college project outline","mock",output_language="en-IN")
            self.assertNotIn("EXPLICIT STUDENT PRESENTATION CONTRACT",req.call_args.args[2])
    def test_valid_localized_content(self):
        for content in (EN,TE,HI):
            with self.subTest(content=content[:30]):self.assertEqual(student_presentation_issues(content,SPEC),[])
    def test_bounded_bad_outputs(self):
        for content,expected in (
            (EN.replace("5. Summarize conclusions and questions.\n",""),"slide_outline"),
            (EN.replace("5. Summarize conclusions and questions.","5. Explain the problem and its purpose."),"slide_outline"),
            (EN.replace("5. Summarize conclusions and questions.","4. Summarize conclusions and questions."),"slide_outline"),
            (EN.replace("3. Student C verifies conclusions, coordinates rehearsal and backs up the file.\n",""),"team_roles"),
            (EN.replace("3. Student C verifies conclusions, coordinates rehearsal and backs up the file.","3. Student B prepares the illustrated example and evidence."),"team_roles"),
            (EN.replace("- [ ] Save the five-slide deck and backup PDF.\n- [ ] Rehearse the transitions before tomorrow.\n",""),"checklist_items"),
            (EN.replace("Open the outline and write the title of slide 1.","3 students practice."),"first_action"),
            (EN.replace("Duration unconfirmed.","Duration: 30 minutes."),"unconfirmed_duration"),
            (EN+"\n## Presentation agenda\n- 10:00 AM: opener\n- 10:30 AM: finish\n","unconfirmed_duration"),
        ):
            with self.subTest(issue=expected):self.assertIn(expected,student_presentation_issues(content,SPEC))
        self.assertEqual(student_presentation_issues(EN+"\n## Practice schedule\n- 10:00 AM: practise\n- 10:15 AM: recap",SPEC),[])
        self.assertEqual(student_presentation_issues(EN+"\n## Presentation agenda\n- 10:00 AM: opener\n- 10:30 AM: finish",{**SPEC,"duration_unprovided":False}),[])
    def test_same_real_entry_path_and_no_paid_calls(self):
        for goal,lang,content in ((GOALS[0],"en-IN",EN),(GOALS[3],"te-IN",TE),(GOALS[4],"hi-IN",HI)):
            with patch("sarvam.structured_request") as req:
                plan(goal,"mock",output_language=lang)
                prompt=req.call_args.args[2]
                self.assertIn("precisely 5 numbered slide",prompt)
                self.assertIn("precisely 3 numbered",prompt)
                self.assertIn("do not invent an end time",prompt)
                self.assertEqual(req.call_args.args[3]["json_schema"]["schema"]["properties"]["candidates"]["items"]["properties"]["tool"]["enum"],["markdown"])
                parser=req.call_args.args[4]
                with self.assertRaises(SarvamError) as duplicate:
                    parser(response(content,content+"\nExtra useful note."))
                self.assertEqual(duplicate.exception.diagnostics["category"],"format_contract")
                self.assertEqual(duplicate.exception.diagnostics["presentation_pair_issue"],"duplicate_outline_roles")
                changes={
                    "en-IN":("Explain the problem and its purpose.","Start with a concrete audience question about the problem."),
                    "te-IN":("సమస్యను వివరించండి.","సమస్యకు ఒక ఉదాహరణను ముందుగా చూపించండి."),
                    "hi-IN":("समस्या का परिचय दें।","समस्या का एक उपयोगी उदाहरण पहले दिखाएँ।"),
                }
                original,replacement=changes[lang]
                distinct=content.replace(original,replacement,1)
                self.assertNotEqual(distinct,content)
                self.assertEqual(len(parser(response(content,distinct))),2)
                for i in (0,1):
                    bad=content.replace("5.","4.",1)
                    with self.assertRaises(SarvamError) as error:
                        parser(response(bad,content) if i==0 else response(content,bad))
                    self.assertEqual(error.exception.diagnostics["category"],"format_contract")
                    self.assertIn("slide_outline",error.exception.diagnostics["presentation_issues"][0]["issues"])
    def test_duplicate_core_ignores_title_context_and_cosmetic_changes(self):
        # Equivalent synthetic rows to the observed hosted title-only pair.
        # Two individually complete alternatives are not diverse merely
        # because their names or ancillary sections have changed.
        first=EN.replace("College project presentation","Solar energy presentation draft",1)
        title_only=first.replace("Solar energy presentation draft","Solar energy team prep brief",1)
        self.assertEqual(student_presentation_issues(first,SPEC),[])
        self.assertEqual(student_presentation_issues(title_only,SPEC),[])
        self.assertFalse(student_presentation_pair_distinct([first,title_only]))
        cosmetic=title_only.replace("Context:","Reviewed context:").replace("Verify facts and references.","Review all references and facts.").replace("Open the outline and write the title of slide 1.","Draft the first slide title now.")
        cosmetic=cosmetic.replace("Explain the problem and its purpose.","  EXPLAIN the problem and its purpose!")
        self.assertFalse(student_presentation_pair_distinct([first,cosmetic]))
        self.assertEqual(_presentation_row_key("Solar-panel: **Review**."),_presentation_row_key("SOLAR PANEL review!"))
        # Native vowel/combining marks must not be stripped as punctuation.
        self.assertNotEqual(_presentation_row_key("కలం"),_presentation_row_key("కాలం"))
        self.assertNotEqual(_presentation_row_key("C++ versus Java"),_presentation_row_key("C versus Java"))
        distinct_outline=title_only.replace("Explain the problem and its purpose.","Begin with a worked example and ask what problem it solves.")
        distinct_roles=title_only.replace("Student A writes the introduction and checks the topic.","Student A prepares audience questions and organizes opening examples.")
        for alternate in (distinct_outline,distinct_roles):
            with self.subTest(alternate=alternate[:50]):
                self.assertEqual(student_presentation_issues(alternate,SPEC),[])
                self.assertTrue(student_presentation_pair_distinct([first,alternate]))
        # No speculative semantic comparison: related but differently
        # developed approaches pass; a third repeated option is rejected.
        self.assertTrue(student_presentation_pair_distinct([first,distinct_outline,distinct_roles]))
        self.assertFalse(student_presentation_pair_distinct([first,distinct_outline,title_only]))
        with patch("sarvam.structured_request") as req:
            plan(GOALS[0],"mock",output_language="en-IN")
            prompt=req.call_args.args[2]
            self.assertIn("substantively distinct in their slide-outline or team-responsibility rows",prompt)
            self.assertIn("do not fabricate differences",prompt)
            parser=req.call_args.args[4]
            with self.assertRaises(SarvamError) as error:parser(response(first,title_only))
            self.assertEqual(error.exception.diagnostics,{"category":"format_contract","presentation_pair_issue":"duplicate_outline_roles"})
            self.assertEqual(len(parser(response(first,distinct_outline))),2)

    def test_existing_historical_valid_student_capture(self):
        data=json.loads((Path(__file__).parent/"fixtures/welcome_five_live_dec28.json").read_text())
        rows=data["outputs"]["0"]
        spec=student_presentation_contract(_WELCOME_GOALS[0][0])
        for row in rows:self.assertEqual(student_presentation_issues(row["content"],spec),[])
        with patch("sarvam.structured_request") as req:
            plan(_WELCOME_GOALS[0][0],"dummy",output_language="en-IN")
            self.assertEqual(len(req.call_args.args[4](response(rows[0]["content"],rows[1]["content"]))),2)

    def test_auto_native_headings_and_no_speech_guess(self):
        # Synthetic loanword shape, not a real speech recording/transcript.
        goal=GOALS[5].replace("ప్రెజెంటేషన్","projection")
        self.assertEqual(student_presentation_contract(goal),SPEC)
        self.assertIsNone(student_presentation_contract(goal.replace("అవుట్‌లైన్","ఆన్‌లైన్")))
        with patch("sarvam.structured_request") as req:
            plan(goal,"dummy",output_language="auto")
            prompt=req.call_args.args[2]
            for label in ("## స్లైడ్ రూపురేఖలు","## బృంద బాధ్యతలు","## చివరి తనిఖీ జాబితా","మొదటి చర్య:","## स्लाइड रूपरेखा","पहला कदम:","First action:"):
                self.assertIn(label,prompt)
            self.assertIn("rather than guessing a subject or correcting speech silently",prompt)
            self.assertNotIn("Write the artifact title, content and caveat in Telugu",prompt)
            self.assertEqual(req.call_args.args[0],goal)
    def test_equivalent_valid_native_markdown_forms(self):
        alternate=TE.replace("## బృంద బాధ్యతలు","## విద్యార్థుల పాత్రలు").replace("## చివరి తనిఖీ జాబితా","## ఫైనల్ చెక్ లిస్ట్")
        alternate=alternate.replace("మొదటి చర్య: స్లైడ్ 1 శీర్షిక రాయండి.","## మొదటి అడుగు\n- స్లైడ్ 1 శీర్షిక రాయండి.")
        alternate=re.sub(r"(?m)^(\d+[.])\s+",r"- \1 ",alternate)
        self.assertEqual(student_presentation_issues(alternate,SPEC),[])
        for bad,issue in (
            (alternate.replace("- 5. ఫలితాలను సంక్షిప్తంగా చెప్పండి.","- 4. ఫలితాలను సంక్షిప్తంగా చెప్పండి."),"slide_outline"),
            (alternate.replace("- 3. మూడవ విద్యార్థి ఆధారాలు ధృవీకరించాలి.\n",""),"team_roles"),
            (alternate.replace("- స్లైడ్ 1 శీర్షిక రాయండి.","- 3 students practice."),"first_action"),
            (alternate+"\n## అజెండా\n- 10:00 AM ప్రారంభం\n- 10:30 AM ముగింపు","unconfirmed_duration"),
            (alternate+"\n## వ్యవధి: 30 నిమిషాలు","unconfirmed_duration"),
        ):
            self.assertIn(issue,student_presentation_issues(bad,SPEC))
        with patch("sarvam.structured_request") as req:
            plan(GOALS[5],"dummy",output_language="auto")
            parser=req.call_args.args[4]
            with self.assertRaises(SarvamError) as duplicate:
                parser(response(TE,alternate))
            self.assertEqual(duplicate.exception.diagnostics["presentation_pair_issue"],"duplicate_outline_roles")
            distinct=alternate.replace("సమస్యను వివరించండి.","సమస్యకు ఒక ఉదాహరణను ముందుగా చూపించండి.",1)
            self.assertEqual(len(parser(response(TE,distinct))),2)
    def test_numbered_nested_headings_still_require_every_row(self):
        slide_rows,tail=EN.split("## Team roles\n",1)
        role_rows,end=tail.split("## Final checklist\n",1)
        slide_rows=re.sub(r"(?m)^(\d+)[.]\s+(.+)$",r"### Slide \1: \2",slide_rows)
        role_rows=re.sub(r"(?m)^(\d+)[.]\s+(.+)$",r"### Student \1: \2",role_rows)
        alternate=slide_rows+"## Team roles\n"+role_rows+"## Final checklist\n"+end
        self.assertEqual(student_presentation_issues(alternate,SPEC),[])
        self.assertIn("slide_outline",student_presentation_issues(alternate.replace("### Slide 5: ","### Slide 4: "),SPEC))
        self.assertIn("team_roles",student_presentation_issues(alternate.replace("### Student 3: ","### Student 2: "),SPEC))
        self.assertIn("slide_outline",student_presentation_issues(alternate.replace("### Slide 5: Summarize conclusions and questions.","### Slide 5"),SPEC))

    def test_prior_actual_native_telugu_pair_remains_accepted(self):
        fixture=json.loads((Path(__file__).parent/"fixtures/student_native_live_dec28.json").read_text())
        rows=fixture["outputs"]
        spec=student_presentation_contract(fixture["goal"])
        self.assertEqual(spec,SPEC)
        with patch("sarvam.structured_request") as req:
            for lang in ("auto","te-IN"):
                plan(fixture["goal"],"dummy",output_language=lang)
                parsed=req.call_args.args[4](response(rows[0]["content"],rows[1]["content"]))
                self.assertEqual([item.content for item in parsed],[row["content"] for row in rows])
