"""Read-only source-level regression for the deployed conversational intent gate."""
import json
from pathlib import Path
import subprocess
import unittest

class VoiceIntakeTests(unittest.TestCase):
    def test_scoped_multilingual_intake_and_genuine_tasks(self):
        source = Path(__file__).resolve().parents[1] / "static" / "app.js"
        cases = [
            ("అసలు నీ పని ఏంది?", "question", "welcome"),
            ("నువ్వు ఏం చేస్తావు?", "question", "welcome"),
            ("ఇది ఎలా పనిచేస్తుంది?", "question", "welcome"),
            ("కార్య ఎప్పుడు పని చేస్తుంది?", "question", "welcome"),
            ("నాకు సరే దీని గురించి ఇంకా అర్థం కాలేదు. ఒకసారి full details-గా చెప్తావా కార్య గురించి?", "question", "more_details"),
            ("Nuvvu em chesthavu?", "question", "welcome"),
            ("आप क्या करते हैं?", "question", "welcome"),
            ("Karya kaise kaam karta hai?", "question", "welcome"),
            ("When can I use KARYA?", "question", "welcome"),
            ("How long can I talk?", "question", "voice_limit"),
            ("What about this?", None, None),
            ("Can you draft a slide on how KARYA works for my class of 20 students on Friday?", "task", None),
            ("నా కాలేజ్ ప్రెజెంటేషన్ కోసం ఆరు స్లైడ్లు తయారు చేయండి", "task", None),
            ("शुक्रवार को चार छात्रों के लिए presentation checklist बनाएं", "task", None),
            ("Ask KARYA what is the weather in London?", "dynamicQuestion", None),
        ]
        script = r"""
const fs=require('node:fs'), src=fs.readFileSync(process.argv[1], 'utf8');
const range=(a,b)=>src.slice(src.indexOf(a),src.indexOf(b,src.indexOf(a)));
const normalize=range(' function normalize(', ' function recognize(');
const conversational=src.split('\n').find(x=>x.includes('const conversationalWords='));
const intake=range(' function extractWorkQuestion(', ' function eligibleWorkIntent(');
const classify=new Function('let floating=true;'+conversational+'\n'+normalize+'\n'+intake+'\nreturn raw=>{let value=normalize(raw),intent=intakeIntent(value,raw),q=extractWorkQuestion(value);return [intent,intent==="question"?(knownFaq(value)||(q&&knownFaq(normalize(q)))):null]}')();
const cases=JSON.parse(process.argv[2]);
process.stdout.write(JSON.stringify(cases.map(([q])=>classify(q))));
"""
        got = json.loads(subprocess.check_output(["node", "-e", script, str(source), json.dumps(cases, ensure_ascii=False)], text=True))
        for (utterance, intent, answer), actual in zip(cases, got):
            with self.subTest(utterance=utterance):
                self.assertEqual(actual, [intent, answer])

if __name__ == "__main__":
    unittest.main()
