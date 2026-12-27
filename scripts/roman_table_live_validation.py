"""Manual-only synthetic Roman-Telugu table validation: one real 105B call."""
import json, os, sys
from sarvam import plan, SarvamError, requested_format_contract
from scripts.specialist_live_validation import check

GOAL="Nenu 12 office chairs konadam vaida vestunna. Total budget INR 18000. Decision by 29 December; delivery date, supplier quote and warranty confirm kaledu. Rendu supplier options kosam polika pattika, supplier call check list kavali. Actual rates leda supplier names oohinchakandi. Telugu native lo ivvandi."
REQUIREMENTS=[
 ("12 chairs",r"12|పన్నెండు",r"కుర్చీ|కుర్చీలు|chairs?"),
 ("budget 18000",r"18[\s,]?000"),
 ("decision date",r"29",r"డిసెంబర్|december"),
 ("comparison table",r"పోలిక|తులన|compare|comparison",r"\|"),
 ("supplier-call checklist",r"సరఫరాదార|సప్లయర్|విక్రేత|supplier|vendor",r"చెక్.?లిస్ట్|తనిఖీ|జాబితా|checklist|\[ \]"),
 ("unconfirmed prices/delivery/warranty",r"ధర|కొటేషన్|కోట్|quote|price",r"డెలివరీ|రవాణా|delivery",r"వారంటీ|warranty",r"తెలియ|నిర్ధార|పెండింగ్|ఖరారు|unknown|పొంద|అడగ"),
]

def main():
    if os.getenv("KARYA_ALLOW_ROMAN_TABLE_LIVE")!="yes" or not os.getenv("SARVAM_API_KEY"):
        print("NOT RUN: explicit opt-in and configured key required.");return 2
    if requested_format_contract(GOAL)!={"markdown":True,"table":True}:
        print("NOT RUN: local Roman table contract failed; no provider call.");return 2
    try:
        actions=plan(GOAL,os.environ["SARVAM_API_KEY"],output_language="te-IN")
        errors=check("te-IN",GOAL,REQUIREMENTS,actions)
        print("Roman-Telugu 105B one-call result:", "FAIL" if errors else "PASS",json.dumps(errors,ensure_ascii=False))
        return int(bool(errors))
    except SarvamError as e:
        print("Roman-Telugu one-call FAIL:",e,json.dumps(e.diagnostics,ensure_ascii=False));return 1
if __name__=="__main__":sys.exit(main())
