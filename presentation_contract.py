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
# An auto-language hint is permitted only for a clearly English instruction,
# never merely because the task uses Latin letters. Roman Telugu/Hindi,
# explicit language/script requests and mixed-language tasks remain auto.
_LANGUAGE_OR_SCRIPT_REQUEST=re.compile(r"\b(?:telugu|hindi|roman|tenglish|hinglish|bilingual|multilingual|transliterat\w*|native\s+script|mixed\s+language|code[- ]mix\w*)\b|తెలుగు|హిందీ|हिन्दी|हिंदी|देवनागरी",re.I)
_OUTPUT_LANGUAGE_DIRECTIVE=re.compile(r"\b(?:answer|respond|write|output|translate)\s+(?:only\s+)?in\s+(?!english\b)\w+",re.I)
_ROMAN_CUE=re.compile(r"\b(?:nenu|naaku|naku|maa|maaku|maku|kavali|kaavali|cheyandi|cheyyandi|cheyyi|cheyali|ivvandi|ivvu|undi|mujhe|mera|meri|mere|hamara|hame|humko|chahiye|chahie|banao|banaye|karo|kijiye|karna|dena|hai|hain)\b",re.I)
def presentation_language_hint(goal,selected):
    if selected in ("en-IN","te-IN","hi-IN"):return selected
    if selected!="auto":return selected
    normalized=_normal(goal)
    if re.search(r"[\u0900-\u097f\u0c00-\u0c7f]",normalized) or _LANGUAGE_OR_SCRIPT_REQUEST.search(normalized) or _OUTPUT_LANGUAGE_DIRECTIVE.search(normalized) or _ROMAN_CUE.search(normalized):
        return "auto"
    # Two independent English instruction clauses (not English loanwords
    # alone): a presentation request, then a concrete deliverable request.
    if (re.match(r"^(?:please\s+)?(?:prepare|create|draft|make|plan|design)\s+(?:an?|the|my|our)\s+[^.!?\n]{0,180}\bpresentation\b",normalized)
        and re.search(r"(?:^|[.!?;\n])\s*(?:please\s+)?(?:give|include|provide|add|prepare|create)\s+(?:me\s+)?(?:an?|the|my|our)\s+(?:slide\s+)?outline\b",normalized)):
        return "en-IN"
    return "auto"

def presentation_allow_mixed_language(goal):
    # Do not force a script-consistency decision over an explicit mixed/native/
    # Roman language preference written in the task itself.
    return bool(_LANGUAGE_OR_SCRIPT_REQUEST.search(goal) or _OUTPUT_LANGUAGE_DIRECTIVE.search(goal))

def student_presentation_prompt(spec,language):
    labels={
        "te-IN":("స్లైడ్ రూపురేఖలు","బృంద బాధ్యతలు","చివరి తనిఖీ జాబితా"),
        "hi-IN":("स्लाइड रूपरेखा","टीम की भूमिकाएँ","अंतिम जाँच सूची"),
        "en-IN":("Slide outline","Team roles","Final checklist"),
    }
    headings=labels.get(language)
    first_labels={"en-IN":"First action:","te-IN":"మొదటి చర్య:","hi-IN":"पहला कदम:"}
    if headings:
        heading_guidance="Use these Markdown section headings exactly: "+", ".join("## "+x for x in headings)+". End with "+first_labels[language]+" followed by the actual action in the same requested language and script. Do not mix another language into this label or action sentence. "
    else:
        # Auto means the user's chosen/task language, never a forced translation.
        # Give exact labels for each possible output script so native-format
        # consistency does not depend on guessing the source language.
        heading_guidance=("Keep the user's requested language and writing style. Use ONE matching set of labels within each complete artifact; never copy a label or first-action sentence from another language. For English or Roman-script artifacts use "+
                          ", ".join("## "+x for x in labels["en-IN"])+", then "+first_labels["en-IN"]+
                          "; for native Telugu artifacts use "+", ".join("## "+x for x in labels["te-IN"])+
                          ", then "+first_labels["te-IN"]+"; for native Hindi artifacts use "+
                          ", ".join("## "+x for x in labels["hi-IN"])+", then "+first_labels["hi-IN"]+". ")
    scope=f"Each independent candidate must include precisely {spec['slides']} numbered slide rows (1 through {spec['slides']}), each with a concrete distinct topic and intended content; precisely {spec['members']} numbered or individually labelled student role rows (one per person, with a concrete distinct responsibility); and at least three actual actionable final checklist items. "
    timing=("Presentation duration is unprovided/unknown: state that it is unconfirmed in context; do not invent an end time, presentation duration, or clock-based agenda. A confirmed start time is a deadline/start only. " if spec["duration_unprovided"] else "")
    return "\nEXPLICIT STUDENT PRESENTATION CONTRACT: "+heading_guidance+scope+timing+"Keep the exact task/topic as reviewed; if wording is unclear, mark the unclear detail rather than guessing a subject or correcting speech silently. Keep each artifact independently useful. Make the two complete alternatives substantively distinct in their slide-outline or team-responsibility rows, not just their title, context, checklist, or first-action wording. For example, use an explanation-first approach versus an example-first approach, or different concrete preparation emphases when appropriate. Keep all user-specified topics, facts, counts, dates, times, budget and assigned responsibilities unchanged; do not fabricate differences or add unconfirmed facts. Reasonable overlap is expected. Finish with one immediate first action the user can perform now using this artifact, e.g. open the slide outline and write slide 1, not a generic group instruction such as everyone should practice. Do not just repeat counts as tasks."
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
def _first_action_parts(s,sections):
    inline=re.search(r"(?m)^[ \t]*(?:#{1,6}[ \t]+)?("+_FIRST+r")[ \t]*:[ \t]*(?:\n[ \t]*)*(\S[^\n]*)",s,re.I)
    if inline and not inline.group(2).startswith('#'):return inline.group(1),inline.group(2),s[:inline.start()]+s[inline.end():]
    heading=re.search(r"(?m)^[ \t]*#{1,6}[ \t]+("+_FIRST+r")[ \t]*:?[ \t]*$",s,re.I)
    action_rows=_section(sections,r"^"+_FIRST+r"\s*:?\s*$")
    action=next((re.sub(r"^\s*(?:[-*+]\s+(?:\[[ xX]\]\s*)?)?","",line).strip() for line in action_rows if line.strip()),"")
    if heading and action:
        following=re.search(r"(?m)^[ \t]*#{1,6}[ \t]+",s[heading.end():])
        end=heading.end()+following.start() if following else len(s)
        return heading.group(1),action,s[:heading.start()]+s[end:]
    return "", "", s

def _script_counts(value):
    value=re.sub(r"https?://[^\s]+","",value)
    counts={"latin":0,"te-IN":0,"hi-IN":0,"other":0}
    for c in value:
        if not c.isalpha():continue
        if "\u0c00"<=c<="\u0c7f":counts["te-IN"]+=1
        elif "\u0900"<=c<="\u097f":counts["hi-IN"]+=1
        elif "LATIN" in unicodedata.name(c,""):counts["latin"]+=1
        else:counts["other"]+=1
    return counts

def _dominant_script(value):
    counts=_script_counts(value);total=sum(counts.values())
    for script in ("latin","te-IN","hi-IN"):
        if counts[script]>=4 and counts[script]*3>=total*2:return script
    return None

def _first_action_language_matches(label,action,body,language,allow_mixed):
    # Explicit locale or conservative English auto hint: the label and
    # substantive action must match, while Latin proper names, technical terms
    # and numerals may be carried inside otherwise native text (and vice versa).
    expected={"en-IN":"latin","te-IN":"te-IN","hi-IN":"hi-IN"}.get(language)
    first_label={"en-IN":r"first\s+action","te-IN":r"మొదటి\s+(?:చర్య|అడుగు)","hi-IN":r"पहला\s+कदम|पहली\s+कार्रवाई"}
    if expected:
        count=_script_counts(action);total=sum(count.values())
        if not re.fullmatch(first_label[language],label,re.I) or count[expected]<3:return False
        if expected=="latin":return count[expected]*2>=total
        # In native text, an English technical phrase or name can be longer
        # than its native verb. Reject an entirely foreign action or a
        # competing native script, not ordinary English loanwords.
        other_native="hi-IN" if expected=="te-IN" else "te-IN"
        return count[expected]>=count[other_native]
    if language!="auto" or allow_mixed:return True
    # Auto Roman/native code-mix is not inferred as English. Only reject an
    # unequivocal contradiction where BOTH label and dominant action script
    # differ from the dominant artifact script.
    base=_dominant_script(body);actual=_dominant_script(action);tag=_dominant_script(label)
    if base and actual and tag and actual==tag and base!=actual:
        counts=_script_counts(body)
        if base!="latin" or counts["te-IN"]==counts["hi-IN"]==counts["other"]==0:return False
    return True

def _presentation_row_key(value):
    # Normalize formatting/case/punctuation, without discarding Indic vowel
    # signs or other combining marks. This is a literal core comparison, not
    # a semantic similarity classifier or a mandate to change user facts.
    # Preserve meaningful math/technical symbols (e.g. C++ versus C).
    value=unicodedata.normalize("NFKC",value).casefold()
    return " ".join("".join(c if unicodedata.category(c)[0] in ("L","M","N") or c in "+#/%&₹$€£=<>^" else " " for c in value).split())

def student_presentation_pair_distinct(contents):
    # Called only after independent completeness validation. Ignore shared
    # context/title and checklist/first-action cosmetics. At least one
    # substantive indexed outline or responsibility row must differ.
    signatures=[]
    for content in contents:
        sections=_sections(_normal(content))
        outline=_indexed_rows(_section(sections,_OUTLINE),r"slide|స్లైడ్|स्लाइड")
        roles=_indexed_rows(_section(sections,_ROLES),r"student|member|person|స్టూడెంట్|విద్యార్థి|సభ్యుడు|छात्र|विद्यार्थी|सदस्य",True)
        signatures.append((tuple(sorted((i,_presentation_row_key(value)) for i,value in outline)),
                           tuple(sorted((i,_presentation_row_key(value)) for i,value in roles))))
    return len(signatures)==len(set(signatures))

def student_presentation_issues(content,spec,language=None,allow_mixed=False):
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
    label,action_text,body=_first_action_parts(s,sections)
    if not _meaningful(action_text) or not re.search(_ARTIFACT,action_text,re.I):
        issue.append("first_action")
    elif language is not None and not _first_action_language_matches(label,action_text,body,language,allow_mixed):
        issue.append("first_action_language")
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
