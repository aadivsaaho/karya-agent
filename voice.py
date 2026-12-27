"""Opt-in Sarvam speech adapter; no retries, no storage, bounded input/output."""
from __future__ import annotations
import base64, binascii, json, secrets
from urllib.request import Request,urlopen
from urllib.error import HTTPError,URLError
from sarvam import SarvamError, provider_http_error, strict_loads
from engine import string

STT="https://api.sarvam.ai/speech-to-text"
TTS="https://api.sarvam.ai/text-to-speech"
STT_MODEL="saaras:v4"
TTS_MODEL="bulbul:v3"
SPEAKER="shubh"
LANGUAGES={"unknown","te-IN","hi-IN","en-IN"}
SPOKEN_LANGUAGES=LANGUAGES-{"unknown"}
MAX_AUDIO=1_000_000
MAX_SPEECH=350
MAX_KEYTERMS=12  # local narrower limit; provider permits up to 50
MAX_WORDS=256
FORMATS={
    "audio/webm":("voice.webm",lambda b:b.startswith(b"\x1a\x45\xdf\xa3")),
    "audio/ogg":("voice.ogg",lambda b:b.startswith(b"OggS")),
    "audio/mp4":("voice.m4a",lambda b:len(b)>12 and b[4:8]==b"ftyp"),
    "audio/mpeg":("voice.mp3",lambda b:b.startswith(b"ID3") or len(b)>2 and b[0]==255 and b[1]&0xe0==0xe0),
    "audio/wav":("voice.wav",lambda b:len(b)>12 and b[:4]==b"RIFF" and b[8:12]==b"WAVE"),
}
def decode_recording(payload):
    if not isinstance(payload,dict):raise ValueError("Recording object required")
    mime=payload.get("mime")
    if not isinstance(mime,str):raise ValueError("Recording format required")
    mime=mime.split(";")[0].lower()
    lang=payload.get("language","unknown")
    if lang not in LANGUAGES or mime not in FORMATS:raise ValueError("Unsupported language or recording format")
    encoded=payload.get("audio")
    if not isinstance(encoded,str) or not 16<=len(encoded)<=4*((MAX_AUDIO+2)//3):
        raise ValueError("Recording exceeds size limits or is empty")
    try:raw=base64.b64decode(encoded,validate=True)
    except (ValueError,binascii.Error):raise ValueError("Invalid recording encoding") from None
    if not 12<=len(raw)<=MAX_AUDIO or not FORMATS[mime][1](raw):
        raise ValueError("Invalid recording bytes or format")
    keyterms(payload)
    return raw,mime,lang

def keyterms(payload):
    terms=payload.get("keyterms",[])
    if not isinstance(terms,list) or len(terms)>MAX_KEYTERMS:
        raise ValueError("Use up to 12 optional vocabulary terms")
    cleaned=[]
    for term in terms:
        if not isinstance(term,str) or not 1<=len(term.strip())<=64 or any(ord(c)<32 for c in term):
            raise ValueError("Each vocabulary term must be 1–64 characters")
        term=term.strip()
        if term not in cleaned:cleaned.append(term)
    return cleaned

def word_times(data):
    # Optional timing metadata only, not word confidence. Ignore malformed metadata.
    rows=data.get("words")
    if not isinstance(rows,list) or len(rows)>MAX_WORDS:return []
    result=[]
    for row in rows:
        if not isinstance(row,dict):return []
        word=row.get("text"); start=row.get("start"); end=row.get("end")
        if not isinstance(word,str) or not 1<=len(word)<=128:return []
        if any(isinstance(v,bool) or not isinstance(v,(float,int)) or not 0<=v<=30 for v in (start,end)):return []
        if not 0<=start<=end<=30:return []
        result.append({"text":word,"start":start,"end":end})
    return result

def _request(req,open_fn,max_bytes,service):
    try:
        with open_fn(req,timeout=35) as response:
            raw=response.read(max_bytes+1)
        if len(raw)>max_bytes:raise SarvamError("Speech response too large","oversized_response",{"service":service})
        return strict_loads(raw)
    except HTTPError as e:
        raise provider_http_error(e,service) from None
    except (URLError,TimeoutError,OSError):
        raise SarvamError("Speech service unavailable or timed out. No retry.","transport_error",{"service":service}) from None
    except (ValueError,TypeError,RecursionError):
        raise SarvamError("Speech service returned malformed data.","invalid_envelope",{"service":service}) from None

def transcribe(payload,key,open_fn=urlopen):
    if not key:raise SarvamError("Missing SARVAM_API_KEY")
    raw,mime,lang=decode_recording(payload)
    boundary="karya"+secrets.token_hex(16)
    parts=[]
    fields=[("model",STT_MODEL),("mode","codemix"),("language_code",lang),("timestamp_granularity","word")]
    terms=keyterms(payload)
    if terms:fields.append(("keyterms",json.dumps(terms,ensure_ascii=False)))
    for name,val in fields:
        parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{val}\r\n'.encode())
    filename=FORMATS[mime][0]
    parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{filename}"\r\nContent-Type: {mime}\r\n\r\n'.encode()+raw+b"\r\n")
    parts.append(f"--{boundary}--\r\n".encode())
    request=Request(STT,data=b"".join(parts),headers={"api-subscription-key":key,"Content-Type":f"multipart/form-data; boundary={boundary}"},method="POST")
    d=_request(request,open_fn,64_000,"Saaras")
    try:
        transcript=string(d.get("transcript"),2000)
        detected=d.get("language_code")
        if not isinstance(detected,str) or len(detected)>16:detected=None
        # Urdu-dominant Dakhani input can be transcribed via auto detection; use
        # the Hindi voice for spoken summaries, not an unsupported Urdu TTS code.
        reply=lang if lang in SPOKEN_LANGUAGES else detected if detected in SPOKEN_LANGUAGES else "hi-IN" if detected=="ur-IN" else "en-IN"
        probability=d.get("language_probability") if lang=="unknown" else None
        if isinstance(probability,bool) or not isinstance(probability,(int,float)) or not 0<=probability<=1:
            probability=None
        return {"transcript":transcript,"language":detected if isinstance(detected,str) else None,"reply_language":reply,
                "language_probability":probability,"words":word_times(d)}
    except (AttributeError,ValueError,TypeError):raise SarvamError("Speech transcript empty or invalid; try typing instead.") from None

def summary(run,lang):
    if lang not in SPOKEN_LANGUAGES:raise ValueError("Choose a supported reply language")
    count=len(run["options"])
    if run.get("receipt") and run.get("valid_chain"):
        phrases={"en-IN":"Your approved local file is ready. I verified its bytes and audit chain. You can download it.",
        "te-IN":"మీరు అనుమతించిన ఫైల్ సిద్ధంగా ఉంది. దాని కంటెంట్ మరియు ఆడిట్ రికార్డును ధృవీకరించాను. ఇప్పుడు డౌన్‌లోడ్ చేసుకోవచ్చు.",
        "hi-IN":"आपकी मंज़ूरी वाली फ़ाइल तैयार है। मैंने उसका कंटेंट और ऑडिट रिकॉर्ड जाँचा है। अब आप डाउनलोड कर सकते हैं।"}
    elif run.get("attempted"):
        phrases={"en-IN":"The action did not produce a verified file. Review an available alternative and approve it before trying again.",
        "te-IN":"ఈ ప్రయత్నంలో ధృవీకరించిన ఫైల్ రాలేదు. మరో మార్గాన్ని సమీక్షించి అనుమతించిన తర్వాతే మళ్లీ ప్రయత్నిద్దాం.",
        "hi-IN":"इस कोशिश में सत्यापित फ़ाइल नहीं बनी। दूसरा रास्ता देखकर मंज़ूरी दें, फिर कोशिश करेंगे।"}
    else:
        title=run["options"][0]["title"]
        phrases={"en-IN":f"I found {count} possible routes. My recommendation is {title}. Review the draft and approve it before I create the file.",
        "te-IN":f"నేను {count} మార్గాలు కనుగొన్నాను. నా సూచన: {title}. ముసాయిదాను చూసి అనుమతిస్తేనే ఫైల్ తయారు చేస్తాను.",
        "hi-IN":f"मुझे {count} रास्ते मिले। मेरी सलाह है: {title}। ड्राफ्ट देखकर मंज़ूरी दें, तभी मैं फ़ाइल बनाऊँगा।"}
    return string(phrases[lang],MAX_SPEECH)

def speak(run,lang,key,open_fn=urlopen):
    if not key:raise SarvamError("Missing SARVAM_API_KEY")
    text=summary(run,lang)
    payload={"text":text,"language_code":lang,"model":TTS_MODEL,"speaker":SPEAKER,
             "output_audio_codec":"mp3","speech_sample_rate":24000,"pace":1.0}
    request=Request(TTS,data=json.dumps(payload,ensure_ascii=False).encode(),headers={"api-subscription-key":key,"Content-Type":"application/json"},method="POST")
    d=_request(request,open_fn,1_200_000,"Bulbul")
    try:
        audio=d["audios"][0]
        buf=base64.b64decode(audio,validate=True)
        if not 10<=len(buf)<=750_000 or not (buf.startswith(b"ID3") or buf[0]==255 and buf[1]&0xe0==0xe0):
            raise ValueError("Invalid MP3")
        return {"audio":audio,"mime":"audio/mpeg","text":text}
    except (ValueError,KeyError,IndexError,TypeError,binascii.Error):raise SarvamError("Speech audio was missing or invalid.") from None


def transliterate(payload,key,open_fn=urlopen):
    """Bounded Sarvam script conversion; source and target never inferred."""
    value=string(payload.get("text"),1000)
    source,target=payload.get("source"),payload.get("target")
    if (source,target) not in {("te-IN","en-IN"),("hi-IN","en-IN"),("en-IN","te-IN"),("en-IN","hi-IN")}:raise ValueError("Choose supported script directions")
    if payload.get("consent") is not True:raise ValueError("Explicit script conversion consent required")
    req=Request("https://api.sarvam.ai/transliterate",data=json.dumps({"input":value,"source_language_code":source,"target_language_code":target,"numerals_format":"international","spoken_form":False},ensure_ascii=False).encode(),headers={"api-subscription-key":key,"Content-Type":"application/json"},method="POST")
    d=_request(req,open_fn,12000,"Transliteration")
    try:return {"text":string(d.get("transliterated_text"),2000),"source":source,"target":target}
    except (AttributeError,TypeError,ValueError):raise SarvamError("Invalid script conversion. Review original text.","invalid_envelope") from None
