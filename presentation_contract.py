"""Narrow completeness checks for explicit student-presentation outline + roles + checklist.

No ASR correction or general semantic inference: activate only on clear counts
and all three deliverables; user review is still required.
"""
import re
import unicodedata

_NUMBERS={
    "two":2,"three":3,"four":4,"five":5,"six":6,"seven":7,"eight":8,"nine":9,"ten":10,
    "eleven":11,"twelve":12,
    "rendu":2,"moodu":3,"mugguru":3,"nalugu":4,"naluguru":4,"aidu":5,"aaru":6,"edu":7,"enimidi":8,"tommidi":9,"padi":10,
    "రెండు":2,"మూడు":3,"ముగ్గురు":3,"నాలుగు":4,"నలుగురు":4,"ఐదు":5,"ఆరు":6,"ఏడు":7,"ఎనిమిది":8,"తొమ్మిది":9,"పది":10,
    "do":2,"teen":3,"chaar":4,"char":4,"paanch":5,"panch":5,"chhe":6,"chhah":6,"saat":7,"aath":8,"nau":9,"das":10,
    "दो":2,"तीन":3,"चार":4,"पाँच":5,"पांच":5,"छह":6,"छः":6,"सात":7,"आठ":8,"नौ":9,"दस":10,
}
_N=r"(?:\d{1,2}|"+ "|".join(map(re.escape,sorted(_NUMBERS,key=len,reverse=True)))+r")"
_SLIDES=r"(?:slides?|స్లైడ్(?:లు|స్)?|स्लाइड(?:्स|ें)?)"
_MEMBERS=r"(?:students?|స్టూడెంట్(?:స్)?|team\s+members?|विद्यार्थी|विद्यार्थियों|छात्र(?:ों)?|सदस्य(?:ों)?|విద్యార్థులు|విద్యార్థి|సభ్యులు)"
_OUTLINE=r"(?:slide[- ]by[- ]slide|(?:slide\s+)?outline|slide\s+plan|స్లైడ్(?:‌?ల)?\s+ప్రణాళిక|అవుట్[‌-]?లైన్|రూపు?రేఖలు|రూపురేఖ|रूपरेखा|स्लाइड\s+योजना)"
_ROLES=r"(?:team\s+roles?|student\s+roles?|member\s+roles?|role\s+assignments?|team\s+assignments?|team\s+duties|బృంద\s+(?:పాత్రలు|బాధ్యతలు)|(?:విద్యార్థుల|సభ్యుల)\s+(?:పాత్రలు|బాధ్యతలు)|టీమ్\s+(?:రోల్(?:స్)?|పాత్రలు|బాధ్యతలు)|टीम\s+(?:की\s+)?(?:भूमिक(?:ाएँ|ााएं|ाएँ|ाएं|ा)|जिम्मेदारियाँ|ज़िम्मेदारियाँ|जिम्मेदारियां|ज़िम्मेदारियां)|(?:छात्रों|सदस्यों)\s+की\s+भूमिक(?:ाएँ|ााएं|ाएँ|ाएं|ा)|भूमिका\s+विभाजन)"
_CHECK=r"(?:check[ -]?list|చెక్[‌\s-]?లిస్ట్|తనిఖీ\s+జాబితా|जाँच\s+सूची|जांच\s+सूची|चेक[ -]?लिस्ट)"
_STUDENT=r"(?:\bstudent(?:s)?\b|\bcollege\b|\bcollege\s+project\b|\bBSc\b|\bclass\b|విద్యార్థి|విద్యార్థు|స్టూడెంట్|కాలేజీ|కళాశాల|छात्र|विद्यार्थी|कॉलेज)"
_PRESENTATION=r"(?:\bpresentation\b|\bpresent\b|\bproject\b|ప్రెజెంటేషన్|ప్రదర్శన|ప్రాజెక్ట్|प्रस्तुति|प्रोजेक्ट|"+_SLIDES+r")"
_DURATION=r"(?:duration|presentation\s+length|కాలవ్యవధి|వ్యవధి|अवधि|समयावधि)"
_TIME_UNIT=r"(?:minutes?|mins?|hours?|నిమిషాలు|నిమిషాల|గంటలు|గంటల|मिनट|घंटे|घंटों)"
_UNKNOWN=r"(?:unknown|unconfirmed|not\s+(?:known|confirmed|provided|specified)|TBD|తెలియదు|నిర్ధారించలేదు|पता\s+नहीं|अज्ञात|तय\s+नहीं|पुष्टि\s+नहीं)"
_FIRST=r"(?:first\s+action|మొదటి\s+(?:చర్య|అడుగు)|पहला\s+कदम|पहली\s+कार्रवाई|modati\s+adugu|pehla\s+kadam)"
_ARTIFACT=r"(?:slide|outline|role|draft|checklist|document|assignment|స్లైడ్|రూపురేఖ|అవుట్|బాధ్యత|పాత్ర|రోల్|ముసాయిదా|చెక్|పత్రం|स्लाइड|रूपरेखा|भूमिका|जिम्मेदारी|ज़िम्मेदारी|ड्राफ्ट|दस्तावेज़|सूची)"
_NEGATE=r"(?:\b(?:no|without|do\s+not|don't|skip|omit)\s+(?:an?\s+|the\s+)?(?:slide\s+)?(?:outline|roles?|checklist)|(?:outline|roles?|checklist)\s+(?:is\s+|are\s+)?(?:not\s+(?:needed|required)|optional)|అవసరం\s+లేదు|ज़रूरत\s+नहीं|जरूरत\s+नहीं)"
def _normal(text):
    return unicodedata.normalize("NFKC",text).casefold().replace("**","").replace("__","")
def _count(token):
    return int(token) if token.isdecimal() else _NUMBERS[token]
def _counts(text,noun):
    matches=re.findall(r"(?<!\w)("+_N+r")\s+"+noun+r"(?!\w)",text,re.I)
    return {_count(x) for x in matches}
def student_presentation_contract(goal):
    s=_normal(goal)
    if not all(re.search(p,s,re.I) for p in (_STUDENT,_PRESENTATION,_OUTLINE,_ROLES,_CHECK)) or re.search(_NEGATE,s,re.I):
        return None
    # Range, alternative or approximate counts are not exact constraints.
    qualifier=r"(?:at\s+least|at\s+most|up\s+to|around|approx(?:imately)?|about|minimum|maximum|more\s+than|fewer\s+than|not|కనీసం|సుమారు|कम\s+से\s+कम|लगभग|अधिकतम)"
    for noun in (_SLIDES,_MEMBERS):
        if re.search(qualifier+r"\s+"+_N+r"\s+"+noun,s,re.I) or re.search(_N+r"\s*(?:or|to|/|–|-|లేదా|నుంచి|या|से)\s*"+_N+r"\s+"+noun,s,re.I):
            return None
    slides=_counts(s,_SLIDES)
    members=_counts(s,_MEMBERS)
    members.update(_count(x) for x in re.findall(r"\bteam\s+of\s+("+_N+r")(?!\w)",s,re.I))
    if len(slides)!=1 or len(members)!=1:return None
    n=next(iter(slides));m=next(iter(members))
    if not (2<=n<=12 and 2<=m<=10):return None
    # A prep/rehearsal duration is not a presentation duration.
    time_amount=_N+r"\s*[- ]?\s*"+_TIME_UNIT
    duration_given=bool(re.search(_DURATION+r"\s*(?:is|will be|:|=)?\s*"+time_amount+r"|"+time_amount+r"\s+(?:long\s+)?(?:presentation|ప్రెజెంటేషన్|प्रस्तुति)|(?:presentation|ప్రెజెంటేషన్|प्रस्तुति)\s+(?:will be|is|lasts|for)\s+"+time_amount,s,re.I))
    duration_unknown=bool(re.search(_DURATION+r".{0,35}"+_UNKNOWN+r"|"+_UNKNOWN+r".{0,35}"+_DURATION,s,re.I))
    # Do not infer a duration from the scheduled starting time.
    return {"slides":n,"members":m,"duration_unprovided":duration_unknown or not duration_given}
def student_presentation_prompt(spec,language):
    labels={
        "te-IN":("స్లైడ్ రూపురేఖలు","బృంద బాధ్యతలు","చివరి తనిఖీ జాబితా"),
        "hi-IN":("स्लाइड रूपरेखा","टीम की भूमिकाएँ","अंतिम जाँच सूची"),
        "en-IN":("Slide outline","Team roles","Final checklist"),
    }
    headings=labels.get(language)
    first_labels={"en-IN":"First action:","te-IN":"మొదటి చర్య:","hi-IN":"पहला कदम:"}
    if headings:
        heading_guidance="Use these Markdown section headings exactly: "+", ".join("## "+x for x in headings)+". End with "+first_labels[language]+" followed by the actual action. "
    else:
        # Auto means the user's chosen/task language, never a forced translation.
        # Give exact labels for each possible output script so native-format
        # consistency does not depend on guessing the source language.
        heading_guidance=("Keep the user's requested language. For native Telugu artifacts use "+
                          ", ".join("## "+x for x in labels["te-IN"])+", then "+first_labels["te-IN"]+
                          "; for native Hindi artifacts use "+", ".join("## "+x for x in labels["hi-IN"])+
                          ", then "+first_labels["hi-IN"]+"; for English or Roman-script artifacts use "+
                          ", ".join("## "+x for x in labels["en-IN"])+", then "+first_labels["en-IN"]+". ")
    scope=f"Each independent candidate must include precisely {spec['slides']} numbered slide rows (1 through {spec['slides']}), each with a concrete distinct topic and intended content; precisely {spec['members']} numbered or individually labelled student role rows (one per person, with a concrete distinct responsibility); and at least three actual actionable final checklist items. "
    timing=("Presentation duration is unprovided/unknown: state that it is unconfirmed in context; do not invent an end time, presentation duration, or clock-based agenda. A confirmed start time is a deadline/start only. " if spec["duration_unprovided"] else "")
    return "\nEXPLICIT STUDENT PRESENTATION CONTRACT: "+heading_guidance+scope+timing+"Keep the exact task/topic as reviewed; if wording is unclear, mark the unclear detail rather than guessing a subject or correcting speech silently. Keep each artifact independently useful. Finish with one immediate first action the user can perform now using this artifact, e.g. open the slide outline and write slide 1, not a generic group instruction such as everyone should practice. Do not just repeat counts as tasks."
def _sections(s):
    sections=[]
    parent_level=0
    for line in s.splitlines():
        heading=re.fullmatch(r"\s*(#{1,6})\s+(.+?)\s*",line)
        if heading:
            level=len(heading.group(1));title=heading.group(2).strip()
            # A nested, explicitly numbered slide/member heading with actual
            # text is the same counted row, not a new independent section.
            # Do not infer a missing row or count unnumbered subheadings.
            if (sections and level>parent_level and
                _indexed_rows([title],r"slide|student|member|person|స్లైడ్|స్టూడెంట్|విద్యార్థి|సభ్యుడు|स्लाइड|छात्र|विद्यार्थी|सदस्य",True)):
                sections[-1][1].append(title)
            else:
                sections.append((title,[]));parent_level=level
        elif sections:sections[-1][1].append(line)
    return sections
def _section(sections,pattern):
    result=[rows for heading,rows in sections if re.search(pattern,heading,re.I)]
    return result[0] if len(result)==1 else []
def _meaningful(value):
    token="".join(c for c in value if c.isalnum())
    return len(token)>=4 and token not in {"todo","tbd","placeholder","none","unknown","fillin","example"}
def _key(value):
    return " ".join(value.casefold().strip().split())
def _indexed_rows(rows,tag,allow_letters=False):
    result=[]
    # Numbered Markdown rows are valid in any script. Also accept old captured
    # '- Slide 1:' and '- Student A:' rows, with their localized equivalents.
    tag_pattern=r"(?:"+tag+r")\s*"
    label=r"(?:\d{1,2}|[a-j])" if allow_letters else r"\d{1,2}"
    for line in rows:
        line=line.strip()
        if not line:continue
        match=re.match(r"^(?:[-*+]\s+)?(?:"+tag_pattern+r")("+label+r")\s*[:.)—–-]\s*(.+)$",line,re.I)
        if not match:match=re.match(r"^(?:[-*+]\s+)?(\d{1,2})[.):]\s+(.+)$",line)
        if match and _meaningful(match.group(2)):
            index=match.group(1)
            if index.isdecimal():index=int(index)
            elif allow_letters:index=ord(index.casefold())-96
            else:continue
            result.append((index,_key(match.group(2))))
    return result
def student_presentation_issues(content,spec):
    s=_normal(content)
    sections=_sections(s)
    issue=[]
    slides=_indexed_rows(_section(sections,_OUTLINE),r"slide|స్లైడ్|स्लाइड")
    roles=_indexed_rows(_section(sections,_ROLES),r"student|member|person|స్టూడెంట్|విద్యార్థి|సభ్యుడు|छात्र|विद्यार्थी|सदस्य",True)
    if sorted(i for i,_ in slides)!=list(range(1,spec["slides"]+1)) or len({x for _,x in slides})!=spec["slides"]:
        issue.append("slide_outline")
    if sorted(i for i,_ in roles)!=list(range(1,spec["members"]+1)) or len({x for _,x in roles})!=spec["members"]:
        issue.append("team_roles")
    check=[]
    for line in _section(sections,_CHECK):
        match=re.match(r"^\s*(?:[-*]\s+(?:\[[ xX]\]\s*)?|\d+[.)]\s+)(.+)$",line)
        if match and _meaningful(match.group(1)):check.append(_key(match.group(1)))
    if len(set(check))<3:issue.append("checklist_items")
    action=re.search(r"(?m)^\s*(?:#{1,6}\s+)?"+_FIRST+r"\s*:\s*(\S[^\n]*)",s,re.I)
    action_text=action.group(1) if action else ""
    if not action_text:
        # A standalone Markdown heading followed by a concrete action is
        # semantically equivalent to the label-colon form.
        action_rows=_section(sections,r"^"+_FIRST+r"\s*:?\s*$")
        action_text=next((re.sub(r"^\s*(?:[-*+]\s+(?:\[[ xX]\]\s*)?)?","",line).strip() for line in action_rows if line.strip()),"")
    if not _meaningful(action_text) or not re.search(_ARTIFACT,action_text,re.I):
        issue.append("first_action")
    if spec["duration_unprovided"]:
        # Only assert explicit unsupported presentation-duration claims, or
        # presentation agenda with clock-based entries. Practice/prep duration
        # is not the activity duration. No broad time-of-day policing.
        duration_claim=re.search(r"(?m)(?:^|[.;।]\s+)(?:#{1,6}\s+|[-*]\s+)?(?:presentation\s+)?"+_DURATION+r"\s*[:=]\s*"+_N+r"\s*"+_TIME_UNIT+r"|(?:presentation|ప్రెజెంటేషన్|प्रस्तुति)\s+(?:lasts|will\s+last|is)\s+"+_N+r"\s*"+_TIME_UNIT,s,re.I)
        agenda=[]
        for heading,rows in sections:
            if re.search(r"^(?:presentation\s+)?(?:agenda|schedule)(?:\s|$)|^(?:ప్రెజెంటేషన్\s+)?(?:అజెండా|షెడ్యూల్)(?:\s|$)|^(?:प्रस्तुति\s+)?(?:कार्यक्रम|समय-सारणी)(?:\s|$)",heading,re.I):
                agenda.extend(rows)
        timed=[line for line in agenda if re.match(r"^\s*(?:[-*]\s+|\d+[.)]\s+)?\d{1,2}:\d{2}\b",line)]
        if duration_claim or len(timed)>=2:issue.append("unconfirmed_duration")
    return issue
