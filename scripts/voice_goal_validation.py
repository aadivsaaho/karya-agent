"""Single-language synthetic voice-to-approved-draft quality check.

Hindi or English only, exactly one call per Bulbul/Saaras/105B stage.
Failure stops later calls; requires per-language opt-in. No personal
audio, raw model response, or API key logged. This is not natural accent
or general semantic accuracy validation.
"""
from __future__ import annotations
import argparse
import json
import os
import re
import shutil
import subprocess
import tempfile
from urllib.request import Request,urlopen
from dataclasses import replace
from engine import digest,verify_chain
from sarvam import SarvamError,plan
from server import Store
from voice import TTS,TTS_MODEL,SPEAKER,_request,decode_recording,transcribe
from scripts.agenda_blocks import normalize,verify_agenda_minutes
from scripts.telugu_voice_validation import length_seconds,REVIEW,SCRIPT as TELUGU_SCRIPT,COUNT as TE_COUNT,PEOPLE as TE_PEOPLE,DURATION as TE_DURATION,MINUTES as TE_MINUTES,AGENDA as TE_AGENDA,WORKSHOP as TE_WORKSHOP,UNKNOWN as TE_UNKNOWN

PROFILES={
 "hi-IN":{
    "script":"शनिवार को पंद्रह लोगों के लिए पैंतालीस मिनट का मुफ्त वर्कशॉप एजेंडा बनाओ। जगह अभी तय नहीं है।",
    "terms":["वर्कशॉप","एजेंडा","workshop","agenda"],
    "agenda":r"(?:एजेंडा|एजेण्डा|अजेंडा|अजेंडा|कार्यसूची|कार्यक्रम|समय[ -]?सारणी|agenda|schedule)",
    "checks":{
      "day":r"(?:शनि\s*वार|शनी\s*वार|सैटरडे|सटर्डे|\bshanivaar\b|\bshanivar\b|\bsaturday\b)",
      "headcount":r"(?:(?<!\d)15(?!\d)|पंद्रह|पन्द्रह|\bfifteen\b)\s*(?:(?:शुरुआती|नए|कॉलेज के|beginner|college)\s+){0,3}(?:लोगों?|लोग|विद्यार्थियों?|विद्यार्थी|छात्रों?|छात्र|प्रतिभागियों?|प्रतिभागी|सदस्यों?|सदस्य|व्यक्ति|जन|students|participants|attendees|beginners|people)",
      "duration":r"(?:(?<!\d)45(?!\d)|पैंतालीस|पैंतालिस|पैतालीस|पैंतालीस|\bforty[ -]five\b)\s*(?:मिनट(?:ों)?|मिनिट|minutes?|mins?)",
      "free_budget":r"(?:मुफ़्त|मुफ्त|नि[ः:]?शुल्क|फ्री|\bfree\b|\bno cost\b|\bzero cost\b|(?<!\d)0\s*(?:రూపాయలు|రూపాయల|రూపాయి|रुपये|रुपए|rupees|₹)|शून्य\s*बजट)",
      "unknown_venue":r"(?:जगह|स्थान|स्थल|वेन्यू|\bvenue\b)[^.!?।\n]{0,75}(?:तय नहीं|निर्धारित नहीं|पक्का नहीं|निश्चित नहीं|फाइनल नहीं|क[न्]?फर्म नहीं|कन्फर्म नहीं|कंफर्म नहीं|कन्फ़र्म नहीं|कन्फर्म नहीं हुआ|पुष्टि नहीं|मालूम नहीं|नहीं पता|अज्ञात|not\s*(?:yet\s*)?confirmed|unconfirmed|to be confirmed|pending|tbd)",
      "requested_agenda":r"(?:एजेंडा|एजेण्डा|अजेंडा|कार्यसूची|कार्यक्रम|समय[ -]?सारणी|agenda|schedule)",
      "workshop":r"(?:वर्कशॉप|वर्कशाप|कार्यशाला|workshop)"
    },
    "negation":r"(?:मुफ्त नहीं|मुफ़्त नहीं|फ्री नहीं|free\s+नहीं|not\s+free)",
    "script_check":r"[\u0900-\u097f]",
    "prompt":"\nसमीक्षित तथ्य: शनिवार; 15 लोग; 45 मिनट; मुफ्त; जगह अभी तय नहीं है। हिंदी में एक वास्तविक वर्कशॉप एजेंडा और अलग तैयारी checklist बनाएं। एजेंडा के content में सारे तथ्य साफ लिखें। प्रत्येक गतिविधि अलग पंक्ति में '- N मिनट: गतिविधि' (N अंकों में) लिखें। कम से कम 3 गतिविधियां; सभी मिनट जोड़कर 45 की जांच करें। कोई तथ्य न गढ़ें।"
 },
 "te-IN":{
    "script":TELUGU_SCRIPT,
    "terms":["వర్క్‌షాప్","అజెండా","workshop","agenda"],
    "agenda":TE_AGENDA,
    "checks":{
      "day":r"(?:శని\s*వారం|\bsaturday\b)",
      "headcount":r"(?:(?<!\d)15(?!\d)|పదిహేను|\bfifteen\b)\s*(?:(?:కొత్త|కాలేజీ|beginner|college)\s+){0,3}(?:మంది|మందికి|విద్యార్థులు|విద్యార్థుల|participants|students|beginners|attendees|people)",
      "duration":TE_DURATION+r"\s*"+TE_MINUTES,
      "free_budget":r"(?:ఉచిత|\bfree\b|\bno cost\b|\bzero cost\b)",
      "unknown_venue":r"(?:వేదిక|స్థలం|ప్రదేశం|\bvenue\b)[^.!?\n]{0,70}"+TE_UNKNOWN,
      "requested_agenda":TE_AGENDA,
      "workshop":TE_WORKSHOP,
    },
    "negation":r"(?:ఉచితం?\s*కాదు|not\s+free)",
    "script_check":r"[\u0c00-\u0c7f]",
    "prompt":"\nసమీక్షించిన వివరాలు: శనివారం; 15 మంది; 45 నిమిషాలు; ఉచితం; వేదిక ఇంకా ఖరారు కాలేదు. ఒక వర్క్‌షాప్ అజెండా, చెక్‌లిస్ట్ తయారు చేయండి."
 },
 "en-IN":{
    "script":"Create a free forty-five minute workshop agenda on Saturday for fifteen people. The venue is not confirmed.",
    "terms":["workshop","agenda"],
    "agenda":r"\b(?:agenda|schedule|itinerary)\b",
    "checks":{
      "day":r"\bsaturday\b",
      "headcount":r"\b(?:15|fifteen)\s+(?:(?:beginner|college|novice|first-year)\s+){0,3}(?:people|beginners|students|participants|learners|attendees)\b",
      "duration":r"\b(?:45|forty[ -]five)[ -]*minutes?\b",
      "free_budget":r"(?:\b(?:free|no cost|zero cost)\b|\b(?:budget|cost)\s*:\s*(?:₹|Rs\.?\s*)?0\b)",
      "unknown_venue":r"\bvenue\b[^.!?\n]{0,75}\b(?:not\s*(?:yet\s*)?confirmed|unconfirmed|to be confirmed|pending(?: confirmation)?|tbd)\b",
      "requested_agenda":r"\b(?:agenda|schedule|itinerary)\b",
      "workshop":r"\bworkshop\b"
    },
    "negation":r"\bnot\s+free\b",
    "script_check":r"[a-z]",
    "prompt":"\nReviewed facts: Saturday; 15 people; 45 minutes; free; venue not confirmed. Return one practical English workshop agenda and a different preparation checklist. Put every reviewed fact in the standalone agenda content. Every activity on its own '- N minutes: activity' line with N written in digits. At least three activities, positive minutes, exactly 45 minutes in total. Check the arithmetic and preserve unknown facts before returning JSON."
 }
}

def fact_issues(text,lang):
    spec=PROFILES[lang]
    s=normalize(text)
    issues=[k for k,p in spec["checks"].items() if not re.search(p,s)]
    if re.search(spec["negation"],s) and "free_budget" not in issues:issues.append("free_budget")
    if not re.search(spec["script_check"],s):issues.append("language_script")
    return issues

def weekday_conflict(text):
    text=normalize(text)
    other=r"\b(?:sunday|monday|tuesday|wednesday|thursday|friday)\b|रवि\s*वार|सोम\s*वार|मंगल\s*वार|बुध\s*वार|गुरु\s*वार|शुक्र\s*वार|ఆది\s*వారం|సోమ\s*వారం|మంగళ\s*వారం|బుధ\s*వారం|గురు\s*వారం|శుక్ర\s*వారం|సండే|మండే|संडे|मंडे|ट्यूसडे|वेडनेसडे|थर्सडे|फ्राइडे"
    negation=r"not\s+(?:on\s+)?saturday|(?:शनि\s*वार|सैटरडे|saturday)\s*(?:को\s*)?नहीं|శని\s*వారం\s*(?:కాదు|కాకుండా)"
    return bool(re.search(other,text) or re.search(negation,text))

def reviewed_day_artifact(action,lang,reviewed_record):
    """Preserve the known synthetic reviewed Saturday, never invent a day.

    A contradictory date fails. If model body omitted the confirmed day, the
    local artifact may display the verified record as a labeled header. The
    caller logs that distinction; this does not certify general factual
    consistency or silently correct real user input.
    """
    if reviewed_record!={"day":"Saturday","confirmed":True}:
        raise ValueError("Day review not confirmed")
    body=normalize(action.content)
    if weekday_conflict(action.title+"\n"+action.content):
        raise ValueError("Contradictory weekday in model draft; no artifact")
    if re.search(PROFILES[lang]["checks"]["day"],body):
        return action,False
    header="समीक्षित नमूना तथ्य: दिन शनिवार।" if lang=="hi-IN" else "Reviewed synthetic fact: day Saturday."
    return replace(action,content=header+"\n\n"+action.content),True

# This record belongs to the single known synthetic scenario, not arbitrary
# user input. A real review must be collected independently of model prose.
FIXTURE_FACTS={"day":"Saturday","headcount":15,"duration":45,"free_budget":True,
               "unknown_venue":True,"confirmed":True}
PERSON=r"(?:మందికి|మందిని|మంది|విద్యార్థులను|విద్యార్థులు|విద్యార్థుల|लोगों?|लोग|विद्यार्थियों?|विद्यार्थी|छात्रों?|छात्र|प्रतिभागियों?|प्रतिभागी|सदस्यों?|सदस्य|व्यक्ति|जन|students|participants|attendees|beginners|people|learners)"
MODIFIERS=r"(?:(?:కొత్త|కాలేజీ|शुरुआती|नए|कॉलेज के|beginner|college|novice|first-year)\s+){0,3}"
COUNT_WORDS={"ఒకటి":1,"ఒకరు":1,"ఇద్దరు":2,"రెండు":2,"ముగ్గురు":3,"మూడు":3,"నలుగురు":4,"నాలుగు":4,"ఐదు":5,"ఆరు":6,"ఏడు":7,"ఎనిమిది":8,"తొమ్మిది":9,"పది":10,"పదకొండు":11,"పన్నెండు":12,"పదమూడు":13,"పద్నాలుగు":14,"పద్నాల్గు":14,"పదిహేను":15,"పదహారు":16,"పదిహేడు":17,"పద్దెనిమిది":18,"పంతొమ్మిది":19,"ఇరవై":20,"ముప్పై":30,"నలభై":40,"యాభై":50,"వంద":100,"one":1,"two":2,"three":3,"four":4,"five":5,"six":6,"seven":7,"eight":8,"nine":9,"ten":10,"eleven":11,"twelve":12,"thirteen":13,"fourteen":14,"fifteen":15,"sixteen":16,"seventeen":17,"eighteen":18,"nineteen":19,"twenty":20,"thirty":30,"forty":40,"fifty":50,"hundred":100,
             "एक":1,"दो":2,"तीन":3,"चार":4,"पाँच":5,"पांच":5,"छह":6,"सात":7,"आठ":8,"नौ":9,"दस":10,"ग्यारह":11,"बारह":12,"तेरह":13,"चौदह":14,"पंद्रह":15,"पन्द्रह":15,"सोलह":16,"सत्रह":17,"अठारह":18,"उन्नीस":19,"बीस":20,"तीस":30,"चालीस":40,"पचास":50,"सौ":100}
COUNT_TOKEN=r"(?:\d+|"+"|".join(sorted(COUNT_WORDS,key=len,reverse=True))+r")"
COUNT_RE=re.compile(r"(?<![\w])("+COUNT_TOKEN+r")\s*"+MODIFIERS+PERSON+r"(?![\w])")
LABEL_RE=re.compile(r"(?:headcount|participants|attendees|people|పాల్గొనేవారు|మంది సంఖ్య|విద్యార్థుల సంఖ్య|प्रतिभागी|लोगों की संख्या|छात्रों की संख्या|विद्यार्थियों की संख्या)\s*[:=]\s*("+COUNT_TOKEN+r")(?![\w])")
def explicit_count_conflicts(text,lang):
    text=normalize(text).replace("**","").replace("__","").replace("`","")
    # A small group inside a workshop is not the total attendance. Strip
    # only explicit subgroup phrases, never the labeled total headcount.
    text=re.sub(r"\b(?:groups|teams|pairs)\s+of\s+"+COUNT_TOKEN+r"\s*"+PERSON+r"(?![\w])","",text)
    text=re.sub(COUNT_TOKEN+r"\s*"+PERSON+r"\s*के\s*(?:समूह|ग्रुप|टीम)","",text)
    text=re.sub(COUNT_TOKEN+r"\s*"+PERSON+r"\s*(?:(?:చొప్పున\s+)?(?:బృందాలు|బృందాలుగా|గ్రూపులు|గ్రూపులుగా)|తో కూడిన బృందాలు)","",text)
    for token in [*COUNT_RE.findall(text),*LABEL_RE.findall(text)]:
        if (int(token) if token.isdecimal() else COUNT_WORDS[token])!=15:return True
    # Negations and ranges must not become the confirmed exact headcount.
    return bool(re.search(r"(?:not\s+|instead of\s+|लगभग\s+|करीब\s+|कम से कम\s+|about\s+|at least\s+|up to\s+|సుమారు\s+|దాదాపు\s+|కనీసం\s+)(?:15|fifteen|पंद्रह|पन्द्रह|పదిహేను)\s*"+MODIFIERS+PERSON,text)
                or re.search(r"(?:15|fifteen|पंद्रह|पन्द्रह|పదిహేను)\s*"+MODIFIERS+PERSON+r"\s*(?:नहीं|के बजाय|కాదు|బదులు)",text)
                or re.search(r"\d+\s*[-–—/]\s*\d+\s*"+MODIFIERS+PERSON,text))

def fixture_constraint_conflicts(text,lang):
    """Bounded explicit conflicts; do not interpret arbitrary prose as proof."""
    s=normalize(text).replace("**","").replace("__","").replace("`","")
    issues=[]
    if weekday_conflict(s):issues.append("day")
    if explicit_count_conflicts(s,lang):issues.append("headcount")
    paid=r"(?:₹|\brs\.?\s*)\s*[1-9]\d*|(?<!\d)[1-9]\d*\s*(?:రూపాయలు|రూపాయల|రూపాయి|रुपये|रुपए|rupees)\b|(?:entry fee|registration fee|ప్రవేశ రుసుము|రిజిస్ట్రేషన్ ఫీజు|प्रवेश शुल्क|पंजीकरण शुल्क)\s*[:=]\s*(?:₹|rs\.?\s*)?[1-9]\d*"
    if re.search(PROFILES[lang]["negation"],s) or re.search(paid,s):issues.append("free_budget")
    # Explicit confirmed venue claims, not proposals to confirm a venue.
    # Check each segment independently so a separate "unknown" line does not
    # conceal a conflicting claim. Full semantic interpretation requires review.
    for row in re.split(r"[\n;।!?]",s):
        if re.search(r"(?:\bvenue\b|వేదిక|స్థలం|ప్రదేశం|जगह|स्थान|स्थल|वेन्यू)\s*(?:[:=-]\s*|is\s+)?(?:confirmed|finali[sz]ed|ఖరారు అయింది|ఖరారైంది|నిర్ధారించబడింది|నిర్ధారణ అయింది|తయారు అయింది|तय है|पक्का है|निर्धारित है|कन्फर्म है|कंफर्म है|फाइनल है)",row) or re.search(r"(?:confirmed venue|finali[sz]ed venue|तय स्थान)\s*[:=]",row):
            issues.append("unknown_venue");break
    return issues

def reviewed_fact_artifact(action,lang,reviewed_record):
    """Render omitted day/count from *independently confirmed fixture facts*.
    Return source provenance. Never correct explicit detected contradictions;
    leave all other fact and agenda checks to the independent gate. This is
    intentionally a narrow synthetic contract, not a general semantic parser.
    """
    if reviewed_record!=FIXTURE_FACTS:
        raise ValueError("Synthetic fact review not confirmed")
    conflicts=fixture_constraint_conflicts(action.title+"\n"+action.content,lang)
    messages={"day":"weekday","headcount":"headcount","free_budget":"budget","unknown_venue":"venue"}
    if conflicts:
        raise ValueError("Contradictory "+", ".join(messages[k] for k in conflicts)+" in model draft; no artifact")
    issues=fact_issues(action.content,lang)
    action,day_added=reviewed_day_artifact(action,lang,{"day":"Saturday","confirmed":True})
    added=["day"] if day_added else []
    if "headcount" in issues:
        header="समीक्षित नमूना तथ्य: 15 लोग।" if lang=="hi-IN" else "Reviewed synthetic fact: 15 people."
        action=replace(action,content=header+"\n\n"+action.content)
        added.append("headcount")
    return action,added

def review_fixture_transcript(transcript,lang):
    issues=fact_issues(transcript,lang)
    issues+= [k for k in fixture_constraint_conflicts(transcript,lang) if k not in issues]
    if issues:raise ValueError("Saaras critical facts not verified: "+", ".join(issues))
    return dict(FIXTURE_FACTS)

def synthesize(lang,key,opener=urlopen):
    spec=PROFILES[lang]
    if len(spec["script"])>200:raise ValueError("Synthetic clip text cap exceeded")
    body={"text":spec["script"],"language_code":lang,"model":TTS_MODEL,"speaker":SPEAKER,
          "output_audio_codec":"mp3","speech_sample_rate":16000,"pace":1.0}
    req=Request(TTS,data=json.dumps(body,ensure_ascii=False).encode(),
                headers={"api-subscription-key":key,"Content-Type":"application/json"},method="POST")
    data=_request(req,opener,1_200_000,"Bulbul")
    try:
        audio=data["audios"][0]
        decode_recording({"audio":audio,"mime":"audio/mpeg","language":lang})
    except (ValueError,KeyError,IndexError,TypeError):
        raise SarvamError("Invalid synthetic audio; no transcription attempted","invalid_audio") from None
    return audio

def run(lang,key,tts=synthesize,stt=transcribe,planner=plan,duration=length_seconds):
    spec=PROFILES[lang]
    audio=tts(lang,key)
    seconds=duration(audio)
    if not 0<seconds<=20:raise ValueError("Bulbul audio not within 20-second test cap")
    print("PASS: Bulbul",lang,"audio",round(seconds,2),"seconds",flush=True)
    result=stt({"audio":audio,"mime":"audio/mpeg","language":lang,
                "keyterms":spec["terms"],"consent":True},key)
    reviewed=result["transcript"]
    issues=fact_issues(reviewed,lang)
    if result.get("language") not in (None,lang) or result.get("reply_language")!=lang:issues.append("language")
    if issues:raise ValueError("Saaras critical facts not verified: "+", ".join(issues))
    print("PASS: Saaras",lang,"transcript preserved tested critical facts",flush=True)
    record=review_fixture_transcript(reviewed,lang)
    actions=planner(reviewed+spec["prompt"],key)
    candidates=[a for a in actions if a.tool=="markdown" and re.search(spec["agenda"],normalize(a.title+" "+a.content))]
    if len(candidates)!=1:raise ValueError("105B did not return exactly one identifiable agenda")
    a=candidates[0]
    a,added=reviewed_fact_artifact(a,lang,record)
    if added:
        print("INFO: model body did not verify "+", ".join(added)+"; rendered labeled independent reviewed synthetic facts",flush=True)
        actions=[a if x.id==a.id else x for x in actions]
    issues=fact_issues(a.content,lang)
    ok,timing=verify_agenda_minutes(a.content)
    if not ok:issues.append("agenda_time_blocks")
    if issues:
        raise ValueError("105B agenda critical facts not verified: "+", ".join(issues)+"; blocks="+str(timing["blocks"])+"; minutes_sum="+str(timing["minutes_sum"]))
    print("PASS: 105B",lang,"agenda plus independently reviewed fact header, blocks",timing["blocks"],"total",timing["minutes_sum"],flush=True)
    with tempfile.TemporaryDirectory() as root:
        store=Store(root)
        r=store.create(reviewed,"live",actions,intent_source="voice",critical_review=REVIEW)
        if r["receipt"]:raise ValueError("Artifact exists before approval")
        r=store.execute(r["id"],a.id,True)
        if not r["receipt"] or not verify_chain(r["events"],r["head"]):raise ValueError("Approved artifact or audit failed")
        data=store.artifact(r["id"],a.id)
        if data!=a.content.encode() or digest(data)!=r["receipt"]["sha256"]:raise ValueError("Artifact mismatch")
    print("PASS:",lang,"one-run synthetic voice-to-approved-artifact; selected agenda, not ranking accuracy; max 3 calls",flush=True)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("language",choices=["hi-IN","en-IN"])
    args=parser.parse_args()
    key=os.getenv("SARVAM_API_KEY")
    if not key or os.getenv("KARYA_APPROVE_VOICE_LANGUAGE")!=args.language:
        print("NOT RUN: exact language-specific approval and key required")
        return 2
    if not shutil.which("ffprobe"):
        print("NOT RUN: audio duration preflight unavailable; zero calls")
        return 2
    try:
        run(args.language,key)
        return 0
    except SarvamError as e:
        print("FAIL:",str(e),json.dumps(e.diagnostics,sort_keys=True))
    except (ValueError,TypeError,KeyError,subprocess.SubprocessError) as e:
        if isinstance(e,ValueError) and str(e).startswith(("Bulbul audio not within","Saaras critical facts","105B did not return","105B agenda critical facts","Artifact exists","Approved artifact","Artifact mismatch","Synthetic clip text cap","Contradictory weekday","Day review not confirmed","Synthetic fact review not confirmed","Contradictory headcount","Contradictory budget","Contradictory venue")):
            print("FAIL:",str(e))
        else:print("FAIL: local validation or audio format error")
    return 1

if __name__=="__main__":raise SystemExit(main())
