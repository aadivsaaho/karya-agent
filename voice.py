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
# Bulbul v3 docs recommend Shubh for Telugu and 0.8–0.9 pace for relaxed instruction.
# Keep the same reviewed speaker/model and all non-Telugu payloads unchanged.
TTS_PACE={"te-IN":0.9}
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
        raw_transcript=d.get("transcript")
        # Only a successful provider response containing a blank string may
        # be retried by listening to a fresh utterance. Malformed data and
        # provider HTTP/rate/transport errors still fail closed.
        transcript="" if payload.get("guide_allow_empty") is True and isinstance(raw_transcript,str) and not raw_transcript.strip() else string(raw_transcript,2000)
        detected=d.get("language_code")
        if not isinstance(detected,str) or len(detected)>16:detected=None
        # Urdu-dominant Dakhani input can be transcribed via auto detection; use
        # the Hindi voice for spoken summaries, not an unsupported Urdu TTS code.
        reply=lang if lang in SPOKEN_LANGUAGES else detected if detected in SPOKEN_LANGUAGES else "hi-IN" if detected=="ur-IN" else "en-IN"
        probability=d.get("language_probability") if lang=="unknown" else None
        if isinstance(probability,bool) or not isinstance(probability,(int,float)) or not 0<=probability<=1:
            probability=None
        return {"transcript":transcript,"language":detected if isinstance(detected,str) else None,"reply_language":reply,
                "language_probability":probability,"words":word_times(d),**({"no_speech":True} if not transcript else {})}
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
        titles=[str(o.get("title",""))[:85] for o in run["options"][:2]]
        names={"en-IN":["Option 1","Option 2"],"te-IN":["మొదటి ఎంపిక","రెండో ఎంపిక"],"hi-IN":["पहला विकल्प","दूसरा विकल्प"]}[lang]
        routes=". ".join(f"{n}: {t}" for n,t in zip(names,titles))
        phrases={"en-IN":f"I found {count} possible routes. {routes}. Read the choices and approve the draft on screen before saving.",
        "te-IN":f"నేను {count} మార్గాలు కనుగొన్నాను. {routes}. డ్రాఫ్ట్ చూసి స్క్రీన్‌పై ఆమోదించిన తర్వాతే ఫైల్ సేవ్ అవుతుంది.",
        "hi-IN":f"मुझे {count} रास्ते मिले। {routes}। मसौदा देखकर स्क्रीन पर मंज़ूरी दें, तभी फ़ाइल सहेजी जाएगी।"}
    return string(phrases[lang],MAX_SPEECH)

WORK_READBACK_PROMPTS={
 "en-IN":"For a task say: use these words as my task. For a guide question say: ask this question.",
 "te-IN":"మీ పని ఇదే అయితే, ఇదే నా పని అని చెప్పండి. ప్రశ్న అడగాలంటే, ఈ ప్రశ్న అడగండి అని చెప్పండి.",
 "hi-IN":"काम है तो बोलें: इन शब्दों को मेरा काम बनाएं। गाइड सवाल है तो बोलें: यह सवाल पूछें।",
}
WORK_DETAIL_READBACK_PROMPTS={"en-IN":"To add this detail to your task, say: add this detail.","te-IN":"ఈ వివరాన్ని మీ పనికి చేర్చాలంటే, ఈ వివరాన్ని చేర్చండి అని చెప్పండి.","hi-IN":"इसे अपने काम में जोड़ने के लिए बोलें: यह जानकारी जोड़ें।"}
def work_task_readback(transcript,lang,kind="task"):
    """Exact actual transcript followed only by fixed local instructions."""
    if not isinstance(transcript,str) or not transcript.strip() or lang not in SPOKEN_LANGUAGES:return None
    if kind not in ("task","detail"):return None
    message=transcript+" "+(WORK_DETAIL_READBACK_PROMPTS if kind=="detail" else WORK_READBACK_PROMPTS)[lang]
    return message if len(message)<=MAX_SPEECH else None

WORK_EXPORT_PROMPTS={
 "en-IN":"Your approved local file is ready. Say: save as PDF, download formatted document, copy text, or save as print PDF. Then say: confirm PDF download, confirm formatted document download, confirm copy text, or confirm print PDF. Read the first step shown; try two minutes.",
 "te-IN":"ఆమోదించిన ఫైల్ సిద్ధంగా ఉంది. చెప్పండి. పిడిఎఫ్ సేవ్ చేయండి. డాక్యుమెంట్ డౌన్‌లోడ్ చేయండి. టెక్స్ట్ కాపీ చేయండి. ప్రింట్ పిడిఎఫ్. తర్వాత తగిన నిర్ధారణ చెప్పండి. పిడిఎఫ్ డౌన్‌లోడ్ నిర్ధారించండి. డాక్యుమెంట్ డౌన్‌లోడ్ నిర్ధారించండి. టెక్స్ట్ కాపీ నిర్ధారించండి. ప్రింట్ పిడిఎఫ్ నిర్ధారించండి. చూపిన మొదటి అడుగు రెండు నిమిషాలు ప్రయత్నించండి.",
 "hi-IN":"मंज़ूर फ़ाइल तैयार है। बोलें: पीडीएफ सहेजें, दस्तावेज़ डाउनलोड करें, टेक्स्ट कॉपी करें, या प्रिंट पीडीएफ। फिर बोलें: पीडीएफ डाउनलोड पुष्टि करें, दस्तावेज़ डाउनलोड पुष्टि करें, टेक्स्ट कॉपी पुष्टि करें, या प्रिंट पीडीएफ पुष्टि करें। दिखा पहला कदम दो मिनट शुरू करें।",
}
def work_run_summary(run,head,stage,lang):
    if lang not in SPOKEN_LANGUAGES or head!=run.get("head") or stage not in {"choices","result"}:raise ValueError("Choose the current work step")
    if stage=="result":
        if not run.get("receipt") or not run.get("valid_chain"):raise ValueError("The verified result is not saved")
        return WORK_EXPORT_PROMPTS[lang],True
    if run.get("receipt") or len(run.get("options",[]))<2:raise ValueError("The current draft choices are unavailable")
    titles=[o["title"] for o in run["options"][:2]]
    commands={
        "en-IN":f"Option one: {titles[0]}. Option two: {titles[1]}. Say choose first draft or choose second draft. Then say confirm option one or confirm option two.",
        "te-IN":f"మొదటి ఎంపిక. {titles[0]}. రెండో ఎంపిక. {titles[1]}. మొదటి డ్రాఫ్ట్ ఎంచుకోండి అని చెప్పండి. లేదా రెండో డ్రాఫ్ట్ ఎంచుకోండి. తర్వాత మొదటి ఎంపిక నిర్ధారించండి, లేదా రెండో ఎంపిక నిర్ధారించండి.",
        "hi-IN":f"पहला विकल्प: {titles[0]}। दूसरा विकल्प: {titles[1]}। पहला मसौदा चुनें या दूसरा मसौदा चुनें बोलें। फिर पहले विकल्प की पुष्टि करें या दूसरे विकल्प की पुष्टि करें बोलें।",
    }[lang]
    if len(commands)>MAX_SPEECH:return {"en-IN":"Read the complete draft choices on screen before selecting.","te-IN":"ఎంచుకునే ముందు పూర్తి డ్రాఫ్ట్ ఎంపికలను స్క్రీన్‌పై చూడండి.","hi-IN":"चुनने से पहले पूरे मसौदा विकल्प स्क्रीन पर पढ़ें।"}[lang],False
    return commands,True

def selected_review_summary(run,choice,head,lang):
    """Speak only stored exact title/caveat and a bounded original excerpt.
    A long warning/title is never truncated and treated as fully heard."""
    if lang not in SPOKEN_LANGUAGES or head!=run.get("head") or run.get("receipt") or choice in run.get("attempted",[]):raise ValueError("Choose the current unapproved draft")
    options=run.get("options",[])
    option=next((o for o in options if o.get("id")==choice),None)
    if option is None:raise ValueError("Choose the current unapproved draft")
    number=options.index(option)+1
    title=option.get("title","");caveat=option.get("caveat","");warning=run.get("warning") or ""
    if not isinstance(title,str) or not title.strip() or not isinstance(caveat,str) or not isinstance(warning,str):raise ValueError("Invalid stored draft context")
    labels={
        "en-IN":("Option","Important context may be missing. Acknowledge this before saving.","Read the full draft on screen.","Preview excerpt:","The full context is on screen; review it before approving."),
        "te-IN":("ఎంపిక","ముఖ్యమైన వివరాలు లేకపోవచ్చు. సేవ్ చేయడానికి ముందు నిర్ధారించండి.","పూర్తి డ్రాఫ్ట్ స్క్రీన్‌పై చూడండి.","డ్రాఫ్ట్‌లోని భాగం:","పూర్తి వివరాలు స్క్రీన్‌పై ఉన్నాయి; ఆమోదానికి ముందు చూడండి."),
        "hi-IN":("विकल्प","ज़रूरी जानकारी छूटी हो सकती है। सहेजने से पहले स्वीकार करें।","पूरा मसौदा स्क्रीन पर पढ़ें।","मसौदे का अंश:","पूरी जानकारी स्क्रीन पर है; मंज़ूरी से पहले जाँचें।"),
    }[lang]
    prefix=f"{labels[0]} {number}: {title.strip()}."
    uncertain=bool(option.get("prism") and option["prism"].get("needs_context",0)>=.6)
    commands={
      "en-IN":(f"Say approve and save option {'one' if number==1 else 'two'}. Then confirm save option {'one' if number==1 else 'two'}.",
                f"Say acknowledge missing context and approve and save option {'one' if number==1 else 'two'}. Then confirm incomplete draft save option {'one' if number==1 else 'two'}."),
      "te-IN":(f"{'మొదటి' if number==1 else 'రెండో'} ఎంపిక ఆమోదించి సేవ్ చేయండి అని చెప్పండి. తర్వాత {'మొదటి' if number==1 else 'రెండో'} ఎంపిక సేవ్ చేయడం నిర్ధారించండి.",
                f"తెలియని వివరాలను అంగీకరించి {'మొదటి' if number==1 else 'రెండో'} ఎంపిక ఆమోదించి సేవ్ చేయండి. తర్వాత అసంపూర్ణ {'మొదటి' if number==1 else 'రెండో'} ఎంపిక సేవ్ చేయడం నిర్ధారించండి."),
      "hi-IN":(f"{'पहला' if number==1 else 'दूसरा'} विकल्प मंज़ूर करके सहेजें बोलें। फिर {'पहला' if number==1 else 'दूसरा'} विकल्प सहेजने की पुष्टि करें।",
                f"छूटी जानकारी स्वीकार करके {'पहला' if number==1 else 'दूसरा'} विकल्प मंज़ूर और सहेजें बोलें। फिर अधूरा {'पहला' if number==1 else 'दूसरा'} विकल्प सहेजने की पुष्टि करें।"),
    }[lang][int(uncertain)]
    required=" ".join(x for x in (prefix,caveat.strip(),warning.strip(),labels[1] if uncertain else "",labels[2],commands) if x)
    if len(required)>MAX_SPEECH:
        return (prefix+" "+labels[4] if len(prefix)+1+len(labels[4])<=MAX_SPEECH else labels[4]),False
    # Include only a literal contiguous excerpt of the selected stored content.
    # No paraphrase, invented facts, or implication of full audio review.
    content=str(option.get("content",""))
    excerpt=next((line.strip() for line in content.splitlines() if line.strip() and not line.strip().startswith("#")),"")
    room=MAX_SPEECH-len(required)-len(labels[3])-2
    if room>=20 and excerpt:
        part=excerpt[:room]
        if len(excerpt)>len(part) and " " in part:part=part.rsplit(" ",1)[0]
        if part:required+=" "+labels[3]+" "+part
    return required,True

GUIDE_ANSWERS={
 "voice_limit":{"en-IN":"Keep each voice turn under 12 seconds. A pause ends the turn. Type longer tasks to keep all the details.","te-IN":"ఒక్కసారి 12 సెకన్ల లోపు మాట్లాడండి. కాసేపు ఆగితే రికార్డింగ్ ఆగుతుంది. పెద్ద పని అయితే వివరాలు టైప్ చేయండి.","hi-IN":"हर बार 12 सेकंड से कम बोलें। थोड़ा रुकने पर रिकॉर्डिंग बंद होती है। लंबे काम के लिए विवरण टाइप करें।"},
    "work_detail_topic":{"en-IN":"What is the topic of your presentation or project? If you don't know, say skip detail.","te-IN":"మీ ప్రెజెంటేషన్ లేదా ప్రాజెక్ట్ ఏ విషయం గురించి? తెలియకపోతే, ఈ వివరాన్ని వదిలేయండి అని చెప్పండి।","hi-IN":"आपकी प्रस्तुति या प्रोजेक्ट का विषय क्या है? पता नहीं तो बोलें: यह जानकारी छोड़ें।"},
    "work_detail_date":{"en-IN":"When is it due? If you don't know, say skip detail.","te-IN":"మీ పని ఎప్పటిలోపు పూర్తి కావాలి? తెలియకపోతే, ఈ వివరాన్ని వదిలేయండి అని చెప్పండి।","hi-IN":"यह काम कब तक पूरा होना चाहिए? पता नहीं तो बोलें: यह जानकारी छोड़ें।"},
    "work_detail_format":{"en-IN":"What should the final result include? If you don't know, say skip detail.","te-IN":"చివరికి మీకు ఏ రూపంలో ఫలితం కావాలి? తెలియకపోతే, ఈ వివరాన్ని వదిలేయండి అని చెప్పండి।","hi-IN":"अंतिम नतीजे में क्या चाहिए? पता नहीं तो बोलें: यह जानकारी छोड़ें।"},
    "work_detail_group":{"en-IN":"Which course, year or group is it for? If you don't know, say skip detail.","te-IN":"ఇది ఏ కోర్సు, సంవత్సరం లేదా బృందం కోసం? తెలియకపోతే, ఈ వివరాన్ని వదిలేయండి అని చెప్పండి।","hi-IN":"यह किस कोर्स, वर्ष या समूह के लिए है? पता नहीं तो बोलें: यह जानकारी छोड़ें।"},
    "work_detail_place":{"en-IN":"Which place, and where are you starting from? If you don't know, say skip detail.","te-IN":"ఏ ప్రదేశానికి వెళ్తున్నారు? ఎక్కడి నుంచి బయలుదేరుతారు? తెలియకపోతే, ఈ వివరాన్ని వదిలేయండి అని చెప్పండి।","hi-IN":"किस जगह जाना है, और कहाँ से निकलेंगे? पता नहीं तो बोलें: यह जानकारी छोड़ें।"},
    "work_detail_budget":{"en-IN":"What budget or limit should I keep in mind? If you don't know, say skip detail.","te-IN":"మీ బడ్జెట్ లేదా పరిమితి ఎంత? తెలియకపోతే, ఈ వివరాన్ని వదిలేయండి అని చెప్పండి।","hi-IN":"आपका बजट या सीमा क्या है? पता नहीं तो बोलें: यह जानकारी छोड़ें।"},
    "work_detail_purpose":{"en-IN":"What is the purpose or main requirement? If you don't know, say skip detail.","te-IN":"ఇది ఎందుకు కావాలి? ముఖ్యమైన అవసరం ఏంటి? తెలియకపోతే, ఈ వివరాన్ని వదిలేయండి అని చెప్పండి।","hi-IN":"इसका उद्देश्य या मुख्य ज़रूरत क्या है? पता नहीं तो बोलें: यह जानकारी छोड़ें।"},
    "work_detail_recipient":{"en-IN":"Who should receive the draft? If you don't know, say skip detail.","te-IN":"ఈ డ్రాఫ్ట్ ఎవరికి పంపాలి? తెలియకపోతే, ఈ వివరాన్ని వదిలేయండి అని చెప్పండి।","hi-IN":"यह मसौदा किसके लिए है? पता नहीं तो बोलें: यह जानकारी छोड़ें।"},
    "work_detail_output":{"en-IN":"What result would help you: a draft, plan or checklist? If you don't know, say skip detail.","te-IN":"మీకు ఏది ఉపయోగపడుతుంది? డ్రాఫ్ట్, ప్లాన్ లేదా చెక్‌లిస్ట్? తెలియకపోతే, ఈ వివరాన్ని వదిలేయండి అని చెప్పండి।","hi-IN":"कौन-सा नतीजा मदद करेगा: मसौदा, योजना या चेकलिस्ट? पता नहीं तो बोलें: यह जानकारी छोड़ें।"},
    "work_language_offer":{"en-IN":"Hi, welcome to KARYA. I can speak Telugu, Hindi or English. Which language would you like?","te-IN":"నమస్తే! కార్యకు స్వాగతం. నేను తెలుగు, హిందీ, ఇంగ్లీషులో మాట్లాడగలను. మీకు ఏ భాష కావాలి?","hi-IN":"नमस्ते! कार्य में स्वागत है। मैं तेलुगु, हिंदी या अंग्रेज़ी में बात कर सकता हूँ। आप कौन-सी भाषा चाहेंगे?"},
    "work_confirm_language_switch":{"en-IN":"Do you want to change the conversation language? Repeat the language you requested to confirm, or say keep current language.","te-IN":"మీరు మాట్లాడే భాష మార్చాలనుకుంటున్నారా? నిర్ధారించడానికి మళ్లీ ఆ భాష పేరు చెప్పండి. లేదంటే ఇదే భాష అని చెప్పండి.","hi-IN":"क्या आप बातचीत की भाषा बदलना चाहते हैं? पुष्टि करने के लिए वही भाषा फिर बोलें, या कहें यही भाषा रखें।"},
    "work_recover_duration":{"en-IN":"Recording reached the time limit. Nothing was sent. Try a shorter phrase.","te-IN":"రికార్డింగ్ సమయం ముగిసింది. ఏదీ పంపలేదు. చిన్న వాక్యంతో మళ్లీ ప్రయత్నించండి.","hi-IN":"रिकॉर्डिंग की समय सीमा पूरी हुई। कुछ नहीं भेजा गया। छोटा वाक्य बोलकर फिर कोशिश करें।"},
    "work_scope_retry":{"en-IN":"I can help only with KARYA or your digital task. Nothing was changed. Ask another KARYA question or tell me your task.","te-IN":"నేను కార్య గురించి లేదా మీ డిజిటల్ పని గురించి మాత్రమే సహాయం చేయగలను. ఏదీ మార్చలేదు. కార్య గురించి మరో ప్రశ్న అడగండి లేదా మీ పని చెప్పండి.","hi-IN":"मैं केवल कार्य या आपके डिजिटल काम के बारे में मदद कर सकता हूँ। कुछ नहीं बदला है। कार्य के बारे में दूसरा सवाल पूछें या अपना काम बताएं।"},
    "work_recover_language":{"en-IN":"Please say Telugu, Hindi or English to choose. No task was changed.","te-IN":"తెలుగు, హిందీ లేదా ఇంగ్లీషు అని చెప్పండి. మీ పనిలో ఏ మార్పూ చేయలేదు.","hi-IN":"तेलुगु, हिंदी या अंग्रेज़ी बोलकर चुनें। आपके काम में कोई बदलाव नहीं हुआ।"},
    "work_recover_intake":{"en-IN":"I didn't recognize your reply. Nothing was changed. Please tell me your task again.","te-IN":"మీ మాట నాకు సరిగ్గా అర్థం కాలేదు. ఏదీ మార్చలేదు. దయచేసి మీ పని మళ్లీ చెప్పండి.","hi-IN":"आपकी बात ठीक से समझ नहीं आई। कुछ बदला नहीं गया। कृपया अपना काम फिर बताएं।"},
    "work_recover_confirm":{"en-IN":"Nothing has been applied. Repeat the confirmation shown on screen, or say stop if it is not correct.","te-IN":"ఇంకా ఏదీ అమలు చేయలేదు. స్క్రీన్‌పై ఉన్న నిర్ధారణ మాటలను మళ్లీ చెప్పండి. వివరాలు తప్పయితే ఆపండి.","hi-IN":"अभी कुछ लागू नहीं हुआ है। स्क्रीन पर दिखी पुष्टि दोहराएँ। जानकारी ठीक नहीं है तो रुकें।"},
    "work_recover_action":{"en-IN":"I didn't recognize the action. Nothing was applied. Please repeat the action for this step.","te-IN":"మీరు చెప్పిన చర్య అర్థం కాలేదు. ఏదీ అమలు చేయలేదు. ఈ దశలో చేయాల్సిన చర్యను మళ్లీ చెప్పండి.","hi-IN":"बताई गई कार्रवाई समझ नहीं आई। कुछ लागू नहीं हुआ। इस चरण की कार्रवाई फिर बताएं।"},
    "more_details":{"en-IN":"KARYA prepares digital drafts, plans and checklists in Telugu, Hindi or English. Tell us your task and details. Compare two drafts, review one, and approve it before saving. You can download a document or PDF. Nothing is sent or booked automatically.","te-IN":"కార్య డిజిటల్ పనికి డ్రాఫ్ట్‌లు, ప్లాన్‌లు, చెక్‌లిస్ట్‌లు సిద్ధం చేస్తుంది. మీ పని, వివరాలు చెప్పండి. రెండు డ్రాఫ్ట్‌లను పోల్చి చూడండి. ఒకటి ఆమోదించిన తర్వాతే ఫైల్ సేవ్ అవుతుంది. డాక్యుమెంట్ లేదా పిడిఎఫ్ డౌన్‌లోడ్ చేసుకోవచ్చు. ఏదీ ఆటోమేటిక్‌గా పంపదు, బుక్ చేయదు.","hi-IN":"कार्य डिजिटल काम के लिए मसौदे, योजनाएँ और चेकलिस्ट बनाता है। अपना काम और विवरण बताएं। दो मसौदे देखें, एक की मंज़ूरी दें, तभी फ़ाइल सहेजी जाएगी। दस्तावेज़ या पीडीएफ डाउनलोड कर सकते हैं। कुछ अपने आप भेजा या बुक नहीं होता।"},
    "welcome":{"en-IN":"KARYA helps you start postponed digital work. Tell us your task, deadline and requirements. Review two drafts, approve one, and save your file.","te-IN":"కార్య వాయిదా పడిన డిజిటల్ పనిని మొదలుపెట్టడంలో సహాయపడుతుంది. పని, గడువు, అవసరాలు చెప్పండి. డ్రాఫ్టులను చూసి ఒకటి ఆమోదించి ఫైల్ సేవ్ చేయండి.","hi-IN":"कार्य टाले हुए डिजिटल काम को शुरू करने में मदद करता है। काम, समयसीमा और ज़रूरतें बताएं। मसौदे जाँचकर एक मंज़ूर करें और फ़ाइल सहेजें।"},
    "details":{"en-IN":"Tell us what you need, the date and time, who it is for, your limits and the finished output you want. Say when a detail is unknown.","te-IN":"ఏం కావాలి, తేదీ, సమయం, ఎవరి కోసం, పరిమితులు, చివరి ఫలితం చెప్పండి. తెలియని వివరాన్ని తెలియదని చెప్పండి.","hi-IN":"क्या चाहिए, तारीख और समय, किसके लिए, सीमाएँ और अंतिम परिणाम बताएं। कोई जानकारी अज्ञात हो तो बताएं।"},
    "languages":{"en-IN":"Speak or type in Telugu, Hindi or English. Check your transcript before planning. Choose a result language separately if needed.","te-IN":"తెలుగు, హిందీ లేదా ఇంగ్లీషులో చెప్పండి లేదా టైప్ చేయండి. ప్లాన్ ముందు మాటలను చూసుకోండి. అవసరమైతే ఫలిత భాషను విడిగా ఎంచుకోండి.","hi-IN":"तेलुगु, हिंदी या अंग्रेज़ी में बोलें या लिखें। योजना से पहले लिखे शब्द जाँचें। ज़रूरत हो तो परिणाम की भाषा अलग चुनें।"},
    "approve":{"en-IN":"You choose and review a draft. Only your explicit approval saves a local file. You can download the document or PDF; nothing is sent or scheduled automatically.","te-IN":"డ్రాఫ్ట్ ఎంచుకుని చూసుకోండి. మీ స్పష్టమైన ఆమోదంతోనే స్థానిక ఫైల్ సేవ్ అవుతుంది. డాక్యుమెంట్ లేదా PDF డౌన్‌లోడ్ చేసుకోవచ్చు; ఏదీ ఆటోమేటిక్‌గా పంపదు లేదా షెడ్యూల్ చేయదు.","hi-IN":"मसौदा चुनकर जाँचें। केवल आपकी स्पष्ट मंज़ूरी से स्थानीय फ़ाइल सहेजी जाती है। दस्तावेज़ या PDF डाउनलोड करें; कुछ अपने आप भेजा या तय नहीं होता।"},
    "credits":{"en-IN":"Live speech and AI use the shared credit budget only when requested. Replaying a prepared voice guide answer uses no new call. The fixed workshop sample is free, not AI-generated.","te-IN":"లైవ్ మాటలు, AI మీరు కోరినప్పుడే షేర్డ్ క్రెడిట్లు వాడతాయి. సిద్ధమైన గైడ్ జవాబు మళ్లీ వినడానికి కొత్త కాల్ లేదు. స్థిర వర్క్‌షాప్ ఉదాహరణ ఉచితం, AI తయారు చేసింది కాదు.","hi-IN":"लाइव आवाज़ और AI अनुरोध पर साझा क्रेडिट इस्तेमाल करते हैं। तैयार गाइड जवाब दोबारा सुनने पर नई कॉल नहीं होती। तय वर्कशॉप उदाहरण मुफ़्त है, AI ने नहीं बनाया।"},
    "examples":{"en-IN":"For college, ask for a project outline and checklist; for a job, interview prep or an application draft; for work, a meeting agenda; for travel, an itinerary and packing list. KARYA does not book or send anything.","te-IN":"కాలేజీకి ప్రాజెక్ట్ రూపురేఖలు, చెక్‌లిస్ట్; ఉద్యోగానికి ఇంటర్వ్యూ సిద్ధత లేదా దరఖాస్తు డ్రాఫ్ట్; ఆఫీసుకు మీటింగ్ అజెండా; ప్రయాణానికి ప్రణాళిక, ప్యాకింగ్ జాబితా అడగండి. కార్య బుక్ చేయదు, ఏదీ పంపదు.","hi-IN":"कॉलेज के लिए प्रोजेक्ट रूपरेखा और चेकलिस्ट; नौकरी के लिए इंटरव्यू तैयारी या आवेदन मसौदा; काम के लिए मीटिंग एजेंडा; यात्रा के लिए योजना और पैकिंग सूची पूछें। कार्य बुक या भेजता नहीं है।"},
    "output":{"en-IN":"You get useful digital drafts, plans or checklists to compare and review. Approve one before saving a local file; then download PDF, formatted document, print PDF or copy text.","te-IN":"పోల్చి చూసుకోవడానికి డిజిటల్ డ్రాఫ్టులు, ప్రణాళికలు లేదా చెక్‌లిస్టులు వస్తాయి. ఒకటి ఆమోదించిన తర్వాత స్థానిక ఫైల్ సేవ్ అవుతుంది. PDF, డాక్యుమెంట్, ప్రింట్ PDF లేదా టెక్స్ట్ కాపీ ఎంచుకోండి.","hi-IN":"तुलना और समीक्षा के लिए डिजिटल मसौदे, योजनाएँ या चेकलिस्ट मिलती हैं। एक मंज़ूर करने के बाद स्थानीय फ़ाइल सहेजें। PDF, फ़ॉर्मेटेड दस्तावेज़, प्रिंट PDF या टेक्स्ट कॉपी चुनें।"},
    "work_welcome":{"en-IN":"Hi, welcome to KARYA. I help you start digital work you've been putting off, from presentations and interview prep to plans and checklists. Tell me your task, deadline and important details. We review and save only after your approval. What would you like to do today?","te-IN":"నమస్తే! నేను కార్య. మీరు వాయిదా వేసిన పనిని మొదలుపెట్టడానికి సహాయం చేస్తాను. ప్రెజెంటేషన్, ఇంటర్వ్యూ సిద్ధత, ప్లాన్ లేదా చెక్‌లిస్ట్ తయారు చేయవచ్చు. మీ పని ఏంటి? గడువు, ముఖ్య వివరాలు చెప్పండి. మీరు చూసి ఆమోదించిన తర్వాతే ఫైల్ సేవ్ అవుతుంది.","hi-IN":"नमस्ते, कार्य में स्वागत है। मैं टाले हुए डिजिटल काम, प्रेजेंटेशन, इंटरव्यू तैयारी, योजनाएँ और चेकलिस्ट शुरू करने में मदद करता हूँ। अपना काम, समयसीमा और ज़रूरी जानकारी बताएं। आपकी मंज़ूरी के बाद ही सहेजेंगे। आज आप क्या करना चाहेंगे?"},
    "work_confirm":{"en-IN":"Check all five task details on screen. If correct, say confirm task and create my result. Then say confirm reviewed details and create results.","te-IN":"స్క్రీన్‌పై ఐదు వివరాలు చూసుకోండి. సరైనప్పుడు, ఫలితం తయారు చేయండి అని చెప్పండి. తర్వాత, వివరాలు చూశాను ఫలితం తయారు చేయండి అని నిర్ధారించండి.","hi-IN":"स्क्रीन पर पाँचों जानकारी जाँचें। सही हो तो काम की पुष्टि करके नतीजा बनाएं बोलें। फिर पाँच जानकारी जाँचकर नतीजा बनाने की पुष्टि करता हूँ बोलें।"},
    "tell":{"en-IN":"Tell me the digital task you keep postponing. What is it about, when is it due, and what finished result do you need? Speak or type, then review the details.","te-IN":"మీరు వాయిదా వేస్తున్న డిజిటల్ పని ఏది? విషయం, గడువు, కావాల్సిన ఫలితం చెప్పండి లేదా టైప్ చేయండి. తర్వాత వివరాలు సమీక్షించండి.","hi-IN":"आप कौन सा डिजिटल काम टाल रहे हैं? विषय, समयसीमा और चाहिए वाला परिणाम बोलें या लिखें। फिर विवरण जाँचें।"},
    "choose":{"en-IN":"Drafts are ready to compare. Listen to the route summary, read the choices, or say choose first or choose second. Review the selected draft before approval.","te-IN":"డ్రాఫ్టులు పోల్చడానికి సిద్ధంగా ఉన్నాయి. సారాంశం వినండి, ఎంపికలు చదవండి, లేదా మొదటి లేదా రెండో డ్రాఫ్ట్ ఎంచుకోండి అని చెప్పండి. ఆమోదానికి ముందు చూసుకోండి.","hi-IN":"मसौदे तुलना के लिए तैयार हैं। सारांश सुनें, विकल्प पढ़ें, या पहला या दूसरा मसौदा चुनें। मंज़ूरी से पहले जाँचें।"},
    "review":{"en-IN":"Read the selected draft and check the dates, names and details. If ready, tap Approve and save result. Saying yes does not save anything.","te-IN":"ఎంచుకున్న డ్రాఫ్ట్‌లో తేదీలు, పేర్లు, వివరాలు చూసుకోండి. సిద్ధమైతే ఆమోదించి సేవ్ చేయండి బటన్ నొక్కండి. అవును అని చెప్పడం వల్ల సేవ్ కాదు.","hi-IN":"चुने मसौदे की तारीखें, नाम और विवरण जाँचें। तैयार हों तो मंज़ूर करके सहेजें बटन दबाएं। हाँ कहने से कुछ नहीं सहेजता।"},
    "result":{"en-IN":"Your approved local file is ready. Choose PDF, formatted document, print PDF or copy text. Review any translated draft before exporting. Take the first action from your approved file.","te-IN":"మీరు ఆమోదించిన ఫైల్ సిద్ధంగా ఉంది. PDF, డాక్యుమెంట్, ప్రింట్ PDF లేదా టెక్స్ట్ కాపీ ఎంచుకోండి. అనువాదాన్ని ఎగుమతి ముందు చూసుకోండి. మొదటి చర్య మొదలుపెట్టండి.","hi-IN":"मंज़ूर फ़ाइल तैयार है। PDF, दस्तावेज़, प्रिंट PDF या टेक्स्ट कॉपी चुनें। अनुवाद निर्यात से पहले जाँचें। पहला कदम शुरू करें।"},
    "simple":{"en-IN":"In simple terms: tell KARYA one postponed digital task. Check the two draft choices, approve the one you want, save it and take one small step.","te-IN":"సులభంగా చెప్పాలంటే: వాయిదా పడిన ఒక డిజిటల్ పని చెప్పండి. రెండు డ్రాఫ్టులను చూసి కావాల్సినది ఆమోదించండి, సేవ్ చేసి చిన్న అడుగు వేయండి.","hi-IN":"आसान शब्दों में: एक टाला हुआ डिजिटल काम बताएं। दो मसौदे देखें, पसंद वाला मंज़ूर करें, सहेजें और एक छोटा कदम लें।"},
}

def guide_text(answer,lang):
    if not isinstance(answer,str) or answer not in GUIDE_ANSWERS or not isinstance(lang,str) or lang not in SPOKEN_LANGUAGES:raise ValueError("Choose a supported KARYA guide answer and language")
    return string(GUIDE_ANSWERS[answer][lang],MAX_SPEECH)

def speak_guide(answer,lang,key,open_fn=urlopen):
    return synthesize(guide_text(answer,lang),lang,key,open_fn)

def speak(run,lang,key,open_fn=urlopen):
    return synthesize(summary(run,lang),lang,key,open_fn)

def synthesize(text,lang,key,open_fn=urlopen):
    if not isinstance(lang,str) or lang not in SPOKEN_LANGUAGES:raise ValueError("Choose a supported speech language")
    if not key:raise SarvamError("Missing SARVAM_API_KEY")
    text=string(text,MAX_SPEECH)
    payload={"text":text,"language_code":lang,"model":TTS_MODEL,"speaker":SPEAKER,
             "output_audio_codec":"mp3","speech_sample_rate":24000,"pace":TTS_PACE.get(lang,1.0)}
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
