"""Opt-in synthetic Telugu voice -> reviewed text -> 105B draft; max three requests.

No automatic retries. No personal audio or raw model text is logged. The
speech and agenda checks are deliberately narrow fixtures, not a natural
accent or general semantic accuracy guarantee. Local files are temporary.
"""
from __future__ import annotations
import base64
import json
import os
import re
import shutil
import subprocess
import tempfile
import unicodedata
from pathlib import Path
from urllib.request import Request
from engine import digest, verify_chain
from sarvam import SarvamError, plan
from server import Store
from voice import TTS, TTS_MODEL, SPEAKER, _request, decode_recording, transcribe
from urllib.request import urlopen
from scripts.agenda_blocks import verify_agenda_minutes

SCRIPT = "శనివారం పదిహేను మందికి నలభై ఐదు నిమిషాల ఉచిత వర్క్‌షాప్ అజెండా తయారు చేయి. వేదిక ఇంకా ఖరారు కాలేదు."
LANG = "te-IN"
REVIEW = {k: "verified" for k in ("quantity","time","budget","context","output")}

def norm(s):
    return "".join(str(unicodedata.decimal(c)) if c.isdecimal() else c
                   for c in unicodedata.normalize("NFC",s).casefold()
                   if c not in ("\u200c","\u200d"))

COUNT = r"(?:(?<!\d)15(?!\d)|పదిహేను)"
PEOPLE = r"(?:మంది|మందికి|విద్యార్థులు|participants|students|beginners|attendees|people)"
DURATION = r"(?:(?<!\d)45(?!\d)|నలభై\s*(?:ఐదు|అయిదు))"
MINUTES = r"(?:నిమిష(?:ాలు|ాల|ం|ా|ల)?|minutes?|mins?)"
AGENDA = r"(?:అజెండా|ఎజెండా|agenda)"
WORKSHOP = r"(?:వర్క్\s*షాప్|వర్క్\s*శాప్|workshop)"
UNKNOWN = r"(?:ఖరారు\s*కాలేదు|నిర్ధార(?:ణ|ించబడ)\s*కాలేదు|నిర్ణయించలేదు|నిర్ధారించలేదు|తెలియదు|ఫిక్స్\s*కాలేదు|ఫైనల్\s*కాలేదు|confirm(?:ed)?\s*కాలేదు|not\s*(?:yet\s*)?confirmed|unconfirmed|tbd|to be confirmed)"

def fact_issues(text):
    x=norm(text)
    checks={
        "day":r"(?:శని\s*వారం|\bsaturday\b)",
        "headcount":COUNT+r"\s*(?:"+r"beginner\s+|college\s+"+r")?"+PEOPLE,
        "duration":DURATION+r"\s*"+MINUTES,
        "free_budget":r"(?:ఉచిత|\bfree\b|\bno cost\b)",
        "unknown_venue":r"(?:వేదిక|స్థలం|ప్రదేశం|\bvenue\b)[^.!?\n]{0,70}"+UNKNOWN,
        "requested_agenda":AGENDA,
        "workshop":WORKSHOP,
    }
    missing=[name for name,pattern in checks.items() if not re.search(pattern,x)]
    if re.search(r"(?:ఉచితం?\s*కాదు|not\s+free)",x) and "free_budget" not in missing:missing.append("free_budget")
    return missing

def agenda_issues(text):
    x=norm(text)
    issues=fact_issues(x)
    valid,_=verify_agenda_minutes(x)
    if not valid:issues.append("agenda_time_blocks")
    if not re.search(r"[\u0c00-\u0c7f]",x):issues.append("telugu_text")
    return issues

def synthesize(key, opener=urlopen):
    body={"text":SCRIPT,"language_code":LANG,"model":TTS_MODEL,"speaker":SPEAKER,
          "output_audio_codec":"mp3","speech_sample_rate":16000,"pace":1.0}
    req=Request(TTS,data=json.dumps(body,ensure_ascii=False).encode(),
                headers={"api-subscription-key":key,"Content-Type":"application/json"},method="POST")
    d=_request(req,opener,1_200_000,"Bulbul")
    try:
        audio=d["audios"][0]
        decode_recording({"audio":audio,"mime":"audio/mpeg","language":LANG})
    except (ValueError,TypeError,KeyError,IndexError):
        raise SarvamError("Invalid synthetic Telugu audio; no transcription attempted","invalid_audio") from None
    return audio

def length_seconds(audio):
    # Temporary synthetic audio only; never persisted or uploaded as evidence.
    with tempfile.TemporaryDirectory() as root:
        path=Path(root)/"test.mp3"
        path.write_bytes(base64.b64decode(audio,validate=True))
        result=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration",
                               "-of","default=noprint_wrappers=1:nokey=1",str(path)],
                              capture_output=True,text=True,timeout=10,check=True)
        return float(result.stdout.strip())

def run(key, tts=synthesize, stt=transcribe, planner=plan, duration=length_seconds):
    # Exactly one request per stage; a failed check terminates subsequent calls.
    audio=tts(key)
    seconds=duration(audio)
    if not 0 < seconds <= 20:
        raise ValueError("Bulbul audio duration outside 20-second test cap")
    print("PASS: Bulbul Telugu audio format and duration",round(seconds,2),"seconds",flush=True)
    transcript=stt({"audio":audio,"mime":"audio/mpeg","language":LANG,
                    "keyterms":["వర్క్‌షాప్","అజెండా"],"consent":True},key)
    reviewed=transcript["transcript"]
    issues=fact_issues(reviewed)
    if transcript.get("language") not in (None,LANG) or transcript.get("reply_language")!=LANG:issues.append("language")
    if not re.search(r"[\u0c00-\u0c7f]",reviewed):issues.append("telugu_text")
    if issues:raise ValueError("Saaras critical facts not verified: "+", ".join(issues))
    print("PASS: Saaras Telugu transcript preserved tested critical facts; no real-accent claim",flush=True)
    # Separate confirmed facts are injected only after the actual transcript
    # passed the checks. They are not used to replace the transcribed user goal.
    prompt=reviewed+"\nసమీక్షించిన వివరాలు: శనివారం; 15 మంది; 45 నిమిషాలు; ఉచితం; వేదిక ఇంకా ఖరారు కాలేదు. ఒక తెలుగు వర్క్‌షాప్ అజెండా, ఒక చెక్‌లిస్ట్ ఇవ్వండి. అజెండా content లో అన్ని వివరాలు ఉంచండి. '- N నిమిషాలు: కార్యాచరణ' రూపంలో కనీసం మూడు భాగాలు, మొత్తం 45 నిమిషాలు ఇవ్వండి."
    actions=planner(prompt,key)
    candidates=[a for a in actions if a.tool=="markdown" and re.search(AGENDA,norm(a.title+" "+a.content))]
    if len(candidates)!=1:raise ValueError("105B did not return exactly one identifiable agenda")
    agenda=candidates[0]
    issues=agenda_issues(agenda.content)
    if issues:
        _,timing=verify_agenda_minutes(agenda.content)
        raise ValueError("105B agenda critical facts not verified: "+", ".join(issues)+"; blocks="+str(timing["blocks"])+"; minutes_sum="+str(timing["minutes_sum"]))
    print("PASS: 105B Telugu agenda facts and 45-minute blocks verified",flush=True)
    with tempfile.TemporaryDirectory() as root:
        store=Store(root)
        r=store.create(reviewed,"live",actions,intent_source="voice",critical_review=REVIEW)
        if r["receipt"]:raise ValueError("Artifact existed before synthetic approval")
        r=store.execute(r["id"],agenda.id,True)
        if not r["receipt"] or not verify_chain(r["events"],r["head"]):raise ValueError("Synthetic approved artifact or audit failed")
        actual=store.artifact(r["id"],agenda.id)
        if actual!=agenda.content.encode() or digest(actual)!=r["receipt"]["sha256"]:raise ValueError("Artifact mismatch")
    print("PASS: Telugu synthetic voice-to-approved-artifact; selected agenda, not ranking accuracy; max 3 calls",flush=True)

def main():
    key=os.getenv("SARVAM_API_KEY")
    if not key or os.getenv("KARYA_APPROVE_TELUGU_THREE_CALLS")!="yes":
        print("NOT RUN: explicit Telugu three-call approval and configured server key required")
        return 2
    if not shutil.which("ffprobe"):
        print("NOT RUN: audio duration preflight unavailable; zero calls")
        return 2
    try:
        run(key)
        return 0
    except SarvamError as e:
        print("FAIL:",str(e),json.dumps(e.diagnostics,sort_keys=True))
    except (ValueError,KeyError,TypeError,subprocess.SubprocessError):
        # ValueErrors are fixed diagnostic messages emitted by this script.
        # Do not print arbitrary raw model values or process output.
        import sys
        e=sys.exc_info()[1]
        if isinstance(e,ValueError) and str(e).startswith(("Bulbul audio duration","Saaras critical facts","105B did not return","105B agenda critical facts","Artifact existed","Synthetic approved","Artifact mismatch")):
            print("FAIL:",str(e))
        else:print("FAIL: local validation or audio format error")
    return 1

if __name__=="__main__":
    raise SystemExit(main())
