"""No-credit regression for first-action language consistency in presentation drafts."""
import io,json,unittest
from presentation_contract import (student_presentation_contract,student_presentation_prompt,
                                   student_presentation_issues,presentation_language_hint,
                                   presentation_allow_mixed_language)
from result_translation import validate_preview
from sarvam import plan,SarvamError

GOAL="Prepare a solar energy presentation on January 12. Three students, five slides, zero budget, duration unknown. Give a slide outline, team roles and a final checklist."
SPEC=student_presentation_contract(GOAL)
EN="""# Solar energy presentation
Context: 3 students, 5 slides, budget ₹0, January 12; duration unknown.
## Slide outline
1. Opening: define solar energy.
2. Technology: explain solar panels.
3. Uses: show a practical household example.
4. Benefits: explain renewable electricity.
5. Conclusion: summarize the main ideas.
## Team roles
1. Student: gather source material.
2. Student: create the slides.
3. Student: review and present.
## Final checklist
- [ ] Check sources.
- [ ] Review the slide order.
- [ ] Confirm student roles.
First action: Open the slide 1 outline and draft the first topic."""
TE="""# సౌర శక్తి ప్రెజెంటేషన్
సందర్భం: 3 విద్యార్థులు, 5 స్లైడ్స్, బడ్జెట్ ₹0, జనవరి 12; వ్యవధి తెలియదు.
## స్లైడ్ రూపురేఖలు
1. ప్రారంభం: సౌర శక్తిని వివరించండి.
2. సాంకేతికత: సోలార్ ప్యానెల్‌లను వివరించండి.
3. ఉపయోగాలు: ఇంటి ఉదాహరణ చూపించండి.
4. ప్రయోజనాలు: పునరుత్పాదక విద్యుత్ వివరించండి.
5. ముగింపు: ముఖ్య విషయాలను సంగ్రహించండి.
## బృంద బాధ్యతలు
1. విద్యార్థి: మూల సమాచారాన్ని సేకరించండి.
2. విద్యార్థి: స్లైడ్స్ తయారు చేయండి.
3. విద్యార్థి: సమీక్షించి ప్రదర్శించండి.
## చివరి తనిఖీ జాబితా
- [ ] ఆధారాలను తనిఖీ చేయండి.
- [ ] స్లైడ్స్ క్రమాన్ని సమీక్షించండి.
- [ ] విద్యార్థుల బాధ్యతలు నిర్ధారించండి.
మొదటి చర్య: స్లైడ్ 1 రూపురేఖ తెరిచి మొదటి అంశం రాయండి."""
HI="""# सौर ऊर्जा प्रस्तुति
संदर्भ: 3 छात्र, 5 स्लाइड, बजट ₹0, जनवरी 12; अवधि अज्ञात।
## स्लाइड रूपरेखा
1. शुरुआत: सौर ऊर्जा समझाएँ।
2. तकनीक: सौर पैनल समझाएँ।
3. उपयोग: घर का उदाहरण दिखाएँ।
4. लाभ: नवीकरणीय बिजली समझाएँ।
5. निष्कर्ष: मुख्य विचार बताएँ।
## टीम की भूमिकाएँ
1. छात्र: स्रोत जानकारी जुटाएँ।
2. छात्र: स्लाइड बनाएँ।
3. छात्र: समीक्षा और प्रस्तुति दें।
## अंतिम जाँच सूची
- [ ] स्रोत जाँचें।
- [ ] स्लाइड क्रम की समीक्षा करें।
- [ ] छात्र भूमिकाएँ पक्की करें।
पहला कदम: स्लाइड 1 की रूपरेखा खोलकर पहला विषय लिखें।"""
# Actual hosted rejected-language shapes, captured from a fictional test.
WRONG_TE=(
    "మొదటి చర్య: ఓపెన్ చేసి స్లైడ్ 1 అవుట్‌లైన్ రాయడం ప్రారంభించండి.",
    "మొదటి చర్య: స్లైడ్ 1 అవుట్‌లైన్ ఓపెన్ చేసి మొదటి టాపిక్ డ్రాఫ్ట్ చేయండి.",
)
def action(content,replacement):
    return content.rsplit("\n",1)[0]+"\n"+replacement
def provider_response(first,second):
    rows=[]
    for i,content in enumerate((first,second),1):
        rows.append({"title":"Presentation route "+str(i),"tool":"markdown","content":content,
                     "p":.8,"benefit":.85,"minutes":3,"risk":.1,"caveat":"Review the unknown duration."})
    return {"choices":[{"finish_reason":"stop","message":{"content":json.dumps({"candidates":rows},ensure_ascii=False)}}]}

class PresentationLanguageTests(unittest.TestCase):
    def test_clear_english_hint_not_latin_only(self):
        self.assertEqual(SPEC,{"slides":5,"members":3,"duration_unprovided":True})
        self.assertEqual(presentation_language_hint(GOAL,"auto"),"en-IN")
        for task in (
            "Maa college presentation 3 students 5 slides, slide outline, team roles and final checklist kavali.",
            "Mujhe college presentation 3 students 5 slides, slide outline, team roles and final checklist chahiye.",
            GOAL+" Answer in Roman Telugu.",
            GOAL+" Answer in French.",
            GOAL+" Give English headings and Telugu first action.",
            GOAL+" మా కాలేజీ",
            "Prepare a presentation about Ramesh. 3 students, 5 slides.",
        ):
            self.assertEqual(presentation_language_hint(task,"auto"),"auto",task)
        self.assertEqual(presentation_language_hint(GOAL+" Answer in Telugu","te-IN"),"te-IN")
        self.assertEqual(presentation_language_hint(GOAL,"hi-IN"),"hi-IN")
        self.assertEqual(presentation_language_hint("తెలుగు ప్రెజెంటేషన్","en-IN"),"en-IN")
        # A proper Latin name is not by itself a Roman-language instruction.
        self.assertEqual(presentation_language_hint(GOAL.replace("solar energy","Ramesh's solar energy"),"auto"),"en-IN")
        prompt=student_presentation_prompt(SPEC,"en-IN")
        self.assertIn("End with First action:",prompt)
        self.assertNotIn("మొదటి చర్య:",prompt);self.assertNotIn("पहला कदम:",prompt)

    def test_native_and_roman_code_mix_and_explicit_language(self):
        for lang,doc in (("en-IN",EN),("te-IN",TE),("hi-IN",HI)):
            self.assertEqual(student_presentation_issues(doc,SPEC,lang),[])
            self.assertEqual(student_presentation_issues(doc,SPEC,"auto"),[])
        named=action(EN,"First action: Open the slide 1 outline for రవి and draft the first topic.")
        self.assertEqual(student_presentation_issues(named,SPEC,"en-IN"),[])
        te_mixed=action(TE,"మొదటి చర్య: PowerPoint లో స్లైడ్ 1 రూపురేఖ తెరిచి మొదటి అంశం రాయండి.")
        hi_mixed=action(HI,"पहला कदम: PowerPoint में स्लाइड 1 की रूपरेखा खोलकर पहला विषय लिखें।")
        te_loanwords=action(TE,"మొదటి చర్య: Microsoft PowerPoint slide 1 outline తెరిచి రాయండి.")
        self.assertEqual(student_presentation_issues(te_loanwords,SPEC,"te-IN"),[])
        self.assertEqual(student_presentation_issues(te_mixed,SPEC,"te-IN"),[])
        self.assertEqual(student_presentation_issues(hi_mixed,SPEC,"hi-IN"),[])
        roman_te=action(EN,"Modati adugu: Slide 1 outline open chesi first topic rayandi.")
        roman_hi=action(EN,"Pehla kadam: Slide 1 outline kholo aur pehla topic likho.")
        self.assertEqual(student_presentation_issues(roman_te,SPEC,"auto"),[])
        self.assertEqual(student_presentation_issues(roman_hi,SPEC,"auto"),[])
        self.assertIn("first_action_language",student_presentation_issues(roman_te,SPEC,"en-IN"))
        self.assertIn("first_action_language",student_presentation_issues(action(TE,"First action: Open slide 1 outline."),SPEC,"te-IN"))
        self.assertIn("first_action_language",student_presentation_issues(action(HI,"First action: Open slide 1 outline."),SPEC,"hi-IN"))
        self.assertTrue(presentation_allow_mixed_language(GOAL+" Use English headings and Telugu first action."))
        self.assertEqual(student_presentation_issues(action(EN,WRONG_TE[0]),SPEC,"auto",True),[])
        # Existing heading and label-colon-on-own-line shapes remain valid.
        for heading in ("## First action\nOpen slide 1 outline and draft the first topic.",
                        "First action:\nOpen slide 1 outline and draft the first topic."):
            self.assertEqual(student_presentation_issues(action(EN,heading),SPEC,"en-IN"),[])

    def test_actual_mismatch_rejected_without_rewrite_or_retry(self):
        for wrong in WRONG_TE:
            self.assertEqual(student_presentation_issues(action(EN,wrong),SPEC,"en-IN"),["first_action_language"])
            self.assertEqual(student_presentation_issues(action(EN,wrong),SPEC,"auto"),["first_action_language"])
        calls=[]
        def mock(first,second):
            def respond(req,timeout):
                body=json.loads(req.data)
                calls.append(body)
                return io.BytesIO(json.dumps(provider_response(first,second),ensure_ascii=False).encode())
            return respond
        alternate=EN.replace("Solar energy presentation","Solar energy discussion presentation").replace("define solar energy","explain a solar energy example")
        bad_first=action(EN,WRONG_TE[0]);bad_second=action(alternate,WRONG_TE[1])
        with self.assertRaises(SarvamError) as error:
            plan(GOAL,"fake-key",open_fn=mock(bad_first,bad_second))
        self.assertEqual(len(calls),1)
        self.assertEqual(error.exception.diagnostics["category"],"format_contract")
        self.assertEqual(error.exception.diagnostics["presentation_issues"],[{"candidate":0,"issues":["first_action_language"]},{"candidate":1,"issues":["first_action_language"]}])
        prompt=calls[0]["messages"][0]["content"]
        self.assertIn("clearly written in English",prompt)
        self.assertIn("End with First action:",prompt)
        self.assertNotIn("మొదటి చర్య:",prompt);self.assertNotIn("पहला कदम:",prompt)
        self.assertEqual(calls[0]["messages"][1]["content"],GOAL)
        accepted=plan(GOAL,"fake-key",open_fn=mock(EN,alternate))
        self.assertEqual(len(calls),2)
        self.assertEqual([a.content for a in accepted],[EN,alternate])
        # Explicit language always wins over the task's written language.
        accepted=plan(GOAL+" మా కాలేజీ","fake-key",open_fn=mock(EN,alternate),output_language="en-IN")
        self.assertEqual(len(calls),3);self.assertEqual(accepted[0].content,EN)
        self.assertIn("Write the artifact title, content and caveat in English",calls[-1]["messages"][0]["content"])

    def test_translation_remains_separate_from_new_planner_validation(self):
        self.assertEqual(validate_preview(EN,"te-IN",TE),TE)
        self.assertEqual(validate_preview(TE,"en-IN",EN),EN)
        self.assertEqual(validate_preview(EN,"hi-IN",HI),HI)
        self.assertEqual(validate_preview(HI,"en-IN",EN),EN)

if __name__=="__main__":unittest.main()
