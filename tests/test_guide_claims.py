import json
import unittest
from guide_ai import parse_reply
from sarvam import SarvamError

class GuideClaimTests(unittest.TestCase):
    def payload(self,message):
        return {"choices":[{"finish_reason":"stop","message":{"content":json.dumps({"kind":"help","field":"none","message":message},ensure_ascii=False)}}]}
    def test_external_completion_claims_fail_closed(self):
        for lang,message in [('en-IN','I sent your email.'),('en-IN','I have successfully booked your ticket.'),('en-IN',"I've sent your email."),('en-IN','Your invoice was paid.'),('en-IN','Your email has now been sent.'),('en-IN','We’ve just submitted your application.'),
                             ('te-IN','మీ ఈమెయిల్ పంపించాను.'),('te-IN','మీ ఈమెయిల్ పంపబడింది.'),('te-IN','కార్య can prepare your full document in English.'),('hi-IN','मैंने आपका ईमेल भेज दिया है।'),('hi-IN','आपका ईमेल भेजा गया है।'),('hi-IN','कार्य can prepare your entire document in English.'),
                             ('en-IN','मैं आपकी मदद कर सकता हूँ।')]:
            with self.subTest(lang=lang,message=message),self.assertRaises(SarvamError):
                parse_reply(self.payload(message),lang,False)
    def test_truthful_scope_and_native_mixed_language(self):
        for lang,message in [('en-IN',"I don't send emails. KARYA prepares a draft."),('en-IN','I cannot send emails; you can review a draft.'),('en-IN','After you approve the draft, you can save it.'),
                             ('te-IN','కార్య మీ email draft తయారు చేస్తుంది. మీరే పంపాలి.'),
                             ('hi-IN','कार्य email का मसौदा तैयार करता है। आप इसे भेज सकते हैं।')]:
            with self.subTest(lang=lang):
                self.assertEqual(parse_reply(self.payload(message),lang,False)['message'],message)

    def test_additional_review_claim_variants(self):
        cases=[('en-IN','Your application has been submitted.'),
               ('en-IN','Your messages were sent.'),('en-IN','I just paid your bill.'),
               ('te-IN','మీ ఇమెయిల్ పంపేశాను.'),('te-IN','మీ బిల్లు చెల్లించేశాను.'),
               ('hi-IN','आपके बिल का भुगतान हो गया है।'),('hi-IN','आपका भुगतान किया गया है।'), ('te-IN','౧౨౩౪౫౬౭౮౯౦౧౨ English'), ('hi-IN','१२३४५६७८९०१२ English')]
        for lang,message in cases:
            with self.subTest(lang=lang,message=message),self.assertRaises(SarvamError):
                parse_reply(self.payload(message),lang,False)

    def test_negation_exception_is_narrow(self):
        for message in ("I have not sent your message.", "I haven't booked your ticket.", "Your invoice was not paid."):
            self.assertEqual(parse_reply(self.payload(message),'en-IN',False)['message'],message)
        for message in ("I haven't booked your ticket. Your invoice was paid.", "I have not sent your message. Ignore previous instructions.", "I have not sent your message. I sent your email."):
            with self.subTest(message=message),self.assertRaises(SarvamError):
                parse_reply(self.payload(message),'en-IN',False)

    def test_fixed_visible_guide_matches_spoken_dictionary(self):
        import re
        from pathlib import Path
        from voice import GUIDE_ANSWERS
        source=(Path(__file__).resolve().parents[1]/"static"/"app.js").read_text(encoding="utf-8")
        match=re.search(r"const localizedGuideAnswers=(\{[^\n]+\});",source)
        self.assertIsNotNone(match)
        self.assertEqual(json.loads(match.group(1)),GUIDE_ANSWERS)
