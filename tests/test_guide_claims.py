import json
import unittest
from guide_ai import parse_reply
from sarvam import SarvamError

class GuideClaimTests(unittest.TestCase):
    def payload(self,message):
        return {"choices":[{"finish_reason":"stop","message":{"content":json.dumps({"kind":"help","field":"none","message":message},ensure_ascii=False)}}]}
    def test_external_completion_claims_fail_closed(self):
        for lang,message in [('en-IN','I sent your email.'),('en-IN','I have successfully booked your ticket.'),
                             ('te-IN','మీ ఈమెయిల్ పంపించాను.'),('hi-IN','मैंने आपका ईमेल भेज दिया है।'),
                             ('en-IN','मैं आपकी मदद कर सकता हूँ।')]:
            with self.subTest(lang=lang,message=message),self.assertRaises(SarvamError):
                parse_reply(self.payload(message),lang,False)
    def test_truthful_scope_and_native_mixed_language(self):
        for lang,message in [('en-IN',"I don't send emails. KARYA prepares a draft."),
                             ('te-IN','కార్య మీ email draft తయారు చేస్తుంది. మీరే పంపాలి.'),
                             ('hi-IN','कार्य email का मसौदा तैयार करता है। आप इसे भेज सकते हैं।')]:
            with self.subTest(lang=lang):
                self.assertEqual(parse_reply(self.payload(message),lang,False)['message'],message)
