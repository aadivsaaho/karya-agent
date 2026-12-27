"""Manual-only, three synthetic 105B calls, no retries or Prism calls.
The outputs are synthetic and can be reviewed in the workflow log.
"""
import json
import os
import re
import tempfile
import sys
from engine import digest, verify_chain
from sarvam import plan, SarvamError
from server import Store

CASES = [
    ("en-IN", "I keep postponing a purchase preparation task. Make a professional procurement comparison table and an actionable supplier-call checklist for buying 12 folding chairs for a community class. Total budget INR 18000, decision by 29 December. Supplier, delivery cost and warranty are unknown. Do not invent prices or suppliers. Both comparison and checklist must be usable.", [
        ("12 chairs", r"\b12\b", r"chairs?"),
        ("budget 18000", r"18[\s,]?000"),
        ("deadline", r"(?:29\s*(?:december|dec)|(?:december|dec)\s*29)"),
        ("comparison", r"compar|table|\|"),
        ("supplier-call checklist", r"checklist|\[ \]", r"call|contact|supplier"),
        ("delivery", r"deliver"), ("warranty", r"warrant")]),
    ("te-IN", "నేను BSc కంప్యూటర్ సైన్స్ మొదటి సంవత్సరం విద్యార్థిని. డిసెంబర్ 29 ఉదయం 10 గంటలకు 4 మంది గ్రూపుతో కాలేజీలో AI ప్రాజెక్ట్ సమర్పించాలి. బడ్జెట్ 0 రూపాయలు. 6 స్లైడ్ల ప్రెజెంటేషన్ రూపురేఖలు, ప్రతి సభ్యుని బాధ్యతలు, చివరి సమర్పణ చెక్‌లిస్ట్ కావాలి. అంశం ఇంకా నిర్ణయించలేదు. తెలుగు భాషలో ఇవ్వండి.", [
        ("BSc", r"b\.?\s*sc|బిఎస్సీ|బీఎస్సీ"),
        ("deadline date", r"29", r"డిసెంబర్|december"),
        ("10 AM", r"10", r"ఉదయం|am|a\.m\."),
        ("4 members", r"4|నలుగురు|నాలుగు", r"సభ్య|గ్రూపు|బృంద"),
        ("zero budget", r"0\s*రూపాయ|₹\s*0|సున్నా|బడ్జెట్[^\n]{0,20}0"),
        ("slides", r"6|ఆరు", r"స్లైడ్|slides"),
        ("responsibilities", r"బాధ్యత|పాత్ర|పని విభజన|సభ్యుడు\s*[1-4]"),
        ("checklist", r"చెక్.?లిస్ట్|తనిఖీ|\[ \]"),
        ("topic unknown", r"అంశ|టాపిక్", r"నిర్ణయ|తెలియ|ఖరారు|ఎంచు")]),
    ("hi-IN", "मैं टालता आ रहा हूँ: परिवार के 5 लोगों के लिए 29 दिसंबर को हैदराबाद से मंदिर यात्रा की तैयारी करनी है। कुल बजट ₹4000, मंदिर अभी तय नहीं। एक यात्रा-तैयारी योजना और सामान की चेकलिस्ट चाहिए। वास्तविक समय, किराया और दर्शन स्लॉट सत्यापित नहीं हैं; कोई काल्पनिक जानकारी न दें। हिंदी में लिखें।", [
        ("5 people", r"5|पाँच|पांच", r"लोग|सदस्य|परिवार"),
        ("29 December", r"29", r"दिसंबर|दिसम्बर"),
        ("Hyderabad", r"हैदराबाद|hyderabad"),
        ("budget 4000", r"4[\s,]?000"),
        ("temple unknown", r"मंदिर", r"तय नहीं|चुनना|चयन|निर्धारित नहीं|अज्ञात|पुष्टि"),
        ("itinerary", r"योजना|तैयारी|यात्रा"),
        ("checklist", r"चेकलिस्ट|सूची|\[ \]", r"सामान|पैक"),
        ("unverified travel facts", r"किराया|भाड़ा", r"दर्शन", r"सत्यापित|पुष्टि|जांच|जाँच|अनिश्चित|पता")]),
]

def check(language, goal, requirements, actions):
    errors = []
    for idx,a in enumerate(actions):
        content = a.content.casefold()
        if a.tool != "markdown":
            errors.append(f"candidate {idx+1}: composite artifact must be standalone markdown")
        if language == "en-IN":
            comparison_header=any(line.count("|")>=3 and re.search(r"\b(?:supplier|route|option|vendor)\s*(?:a|1)\b",line,re.I) and re.search(r"\b(?:supplier|route|option|vendor)\s*(?:b|2)\b",line,re.I) for line in content.splitlines())
            if not comparison_header:
                errors.append(f"candidate {idx+1}: actual side-by-side supplier comparison columns")
        if language == "en-IN" and re.search(r"[\u0900-\u097f\u0c00-\u0c7f]",content):
            errors.append(f"candidate {idx+1}: extraneous non-English script")
        for label,*patterns in requirements:
            if any(not re.search(p,content,re.I) for p in patterns):
                errors.append(f"candidate {idx+1}: {label}")
        if language == "te-IN" and not re.search(r"[\u0c00-\u0c7f]",content):
            errors.append(f"candidate {idx+1}: Telugu script")
        if language == "hi-IN" and not re.search(r"[\u0900-\u097f]",content):
            errors.append(f"candidate {idx+1}: Hindi script")
        if a.tool == "markdown" and not re.search(r"(?im)^\s*[-*# ]*(?:\*\*)?(first action|మొదటి చర్య|पहला कदम)(?:\*\*)?\s*[:：]",content):
            errors.append(f"candidate {idx+1}: labelled first action")
        with tempfile.TemporaryDirectory() as folder:
            store=Store(folder)
            run=store.create(goal,"live",actions)
            result=store.execute(run["id"],a.id,True)
            data=store.artifact(run["id"],a.id)
            if not result["receipt"] or not verify_chain(result["events"],result["head"]) or digest(data)!=result["receipt"]["sha256"] or data!=a.content.encode():
                errors.append(f"candidate {idx+1}: artifact verification")
        print(f"REVIEW synthetic {language} option {idx+1}: "+json.dumps({"title":a.title,"tool":a.tool,"content":a.content,"caveat":a.caveat},ensure_ascii=False),flush=True)
    return errors

def main():
    if os.getenv("KARYA_ALLOW_SPECIALIST_LIVE_VALIDATION")!="yes" or not os.getenv("SARVAM_API_KEY"):
        print("NOT RUN: explicit opt-in and configured key required.")
        return 2
    failed=0
    calls=0
    selected=os.getenv("KARYA_SPECIALIST_LANG","all")
    cases=[case for case in CASES if selected in ("all",case[0])]
    if not cases:
        print("NOT RUN: invalid language selector.")
        return 2
    for language,goal,requirements in cases:
        calls+=1
        try:
            actions=plan(goal,os.environ["SARVAM_API_KEY"],output_language=language)
            errors=check(language,goal,requirements,actions)
            print(f"{language}: {'FAIL' if errors else 'PASS'} {json.dumps(errors,ensure_ascii=False)}",flush=True)
            failed+=bool(errors)
        except SarvamError as e:
            print(f"{language}: FAIL {e}; {json.dumps(e.diagnostics)}",flush=True)
            failed+=1
            if e.diagnostics.get("http_status") in (401,402,403,429):
                print("STOP: credential, credit or rate-limit issue.")
                break
        except ValueError as e:
            print(f"{language}: FAIL {e}",flush=True)
            failed+=1
    print(f"Completed {calls} planned provider calls, {failed} failed; semantic criteria require human review.",flush=True)
    return int(bool(failed) or calls!=len(cases))

if __name__=="__main__":
    sys.exit(main())
