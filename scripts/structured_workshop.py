"""Typed workshop blueprint + independently reviewed event record.

The model generates real useful activities and checklist items, not a duplicate
of facts already verified. The local composer carries all facts visibly into
both drafts, and exact positive integers determine the agenda total. This
adapter supports the proven synthetic fixture and explicitly reviewed free
workshops with unconfirmed venue (other goals use the generic planner). No API retries or raw output logging.
"""
from dataclasses import dataclass
import json
import re
import unicodedata
from urllib.request import urlopen
from engine import Action,number,string
from sarvam import SarvamError,structured_request,parse_structured_payload,meaningful_text,duplicate_key
from scripts.agenda_blocks import DURATION, WORDS, normalize,verify_agenda_minutes
from scripts.voice_goal_validation import FIXTURE_FACTS,fixture_constraint_conflicts,PROFILES,review_fixture_transcript,fact_issues,explicit_count_conflicts

SCORES={"type":"object","properties":{k:{"type":"number"} for k in ("p","benefit","minutes","risk")},"required":["p","benefit","minutes","risk"],"additionalProperties":False}
BLOCK={"type":"object","properties":{"activity":{"type":"string"},"minutes":{"type":"integer"}},"required":["activity","minutes"],"additionalProperties":False}
FIELDS={"agenda":{"type":"array","items":BLOCK},"checklist":{"type":"array","items":{"type":"string"}},"agenda_scores":SCORES,"checklist_scores":SCORES}
FORMAT={"type":"json_schema","json_schema":{"name":"karya_workshop_blocks","strict":True,"schema":{"type":"object","properties":FIELDS,"required":list(FIELDS),"additionalProperties":False}}}
SYSTEM="""Generate an agenda and preparation checklist for the reviewed workshop goal. Return the JSON schema only. The agenda consists of 3 to 6 distinct activities, each activity a short single-line practical instruction in the user's language and minutes a positive integer from 1 to 60. Their sum MUST equal the reviewed duration. Put the duration of each block ONLY in its integer minutes field. Do not include a duration or time annotation in the activity string or checklist item, even if it matches minutes. The activity string contains only the action. The checklist contains 3 to 6 distinct practical preparation items in the user's language, each a single line. Do not repeat day, total attendee count, budget, venue or event duration in the activities; those are rendered separately by the app from reviewed values. Do not make up a venue or fee. Do not claim external execution. Scores are subjective estimates of usefulness and benefit (p 0.01–0.99, benefit 0–1), review/preparation effort (minutes 1–60, not event duration), and risk (0–1). Avoid placeholders or copying examples. Use 3–6 concrete activities and items suitable for an actual workshop."""
@dataclass(frozen=True)
class ReviewedWorkshop:
    day:str
    headcount:int
    duration:int
    free_budget:bool
    unknown_venue:bool
    confirmed:bool
    language:str

    @classmethod
    def from_synthetic_transcript(cls,transcript,lang):
        return cls(**review_fixture_transcript(transcript,lang),language=lang)

    def validate(self):
        # Only the single known fixture is authorized for this validation.
        fields={k:getattr(self,k) for k in FIXTURE_FACTS}
        if fields!=FIXTURE_FACTS or type(self.headcount) is not int or type(self.duration) is not int or self.language not in PROFILES:
            raise ValueError("Reviewed synthetic facts not confirmed")
        if self.confirmed is not True or self.free_budget is not True or self.unknown_venue is not True:
            raise ValueError("Reviewed synthetic facts not confirmed")
        return self

    def header(self):
        self.validate()
        if self.language=="hi-IN":
            return f"समीक्षित नमूना तथ्य (स्थानीय रिकॉर्ड):\n- दिन: शनिवार\n- {self.headcount} लोग\n- कुल: {self.duration} मिनट\n- बजट: मुफ्त\n- जगह: अभी तय नहीं है।"
        if self.language=="te-IN":
            return f"సమీక్షించిన నమూనా వివరాలు (స్థానిక రికార్డు):\n- రోజు: శనివారం\n- {self.headcount} మంది\n- మొత్తం: {self.duration} నిమిషాలు\n- బడ్జెట్: ఉచితం\n- వేదిక: ఇంకా ఖరారు కాలేదు."
        return f"Reviewed synthetic facts (local record):\n- Day: Saturday\n- {self.headcount} people\n- Total: {self.duration} minutes\n- Budget: free\n- Venue: not confirmed."

# The real UI does not infer facts or require a hard-coded demo transcript.
# The user explicitly confirms the typed values. Rendering and arithmetic are
# deterministic; recognized contradiction patterns are intentionally bounded.
DAYS={
    "Monday":("सोमवार","సోమవారం"),"Tuesday":("मंगलवार","మంగళవారం"),
    "Wednesday":("बुधवार","బుధవారం"),"Thursday":("गुरुवार","గురువారం"),
    "Friday":("शुक्रवार","శుక్రవారం"),"Saturday":("शनिवार","శనివారం"),
    "Sunday":("रविवार","ఆదివారం")
}
@dataclass(frozen=True)
class UserReviewedWorkshop:
    day:str
    headcount:int
    duration:int
    free_budget:bool
    unknown_venue:bool
    confirmed:bool
    language:str

    @classmethod
    def from_request(cls,value):
        required={"day","headcount","duration","free_budget","unknown_venue","confirmed","language"}
        if not isinstance(value,dict) or set(value)!=required:
            raise ValueError("Provide all reviewed workshop fields")
        return cls(**value).validate()
    def validate(self):
        if not isinstance(self.day,str) or self.day not in DAYS or not isinstance(self.language,str) or self.language not in PROFILES:
            raise ValueError("Choose a valid weekday and supported draft language")
        if type(self.headcount) is not int or not 1<=self.headcount<=500 or type(self.duration) is not int or not 15<=self.duration<=180:
            raise ValueError("Workshop requires 1–500 attendees and 15–180 whole minutes")
        if self.free_budget is not True or self.unknown_venue is not True or self.confirmed is not True:
            raise ValueError("Confirm reviewed details: free workshop and venue not yet confirmed")
        return self
    def header(self):
        self.validate();hi,te=DAYS[self.day]
        if self.language=="hi-IN":return f"उपयोगकर्ता द्वारा समीक्षित तथ्य (स्थानीय रिकॉर्ड):\n- दिन: {hi}\n- {self.headcount} लोग\n- कुल: {self.duration} मिनट\n- बजट: मुफ्त\n- जगह: अभी तय नहीं है।"
        if self.language=="te-IN":return f"వినియోగదారు సమీక్షించిన వివరాలు (స్థానిక రికార్డు):\n- రోజు: {te}\n- {self.headcount} మంది\n- మొత్తం: {self.duration} నిమిషాలు\n- బడ్జెట్: ఉచితం\n- వేదిక: ఇంకా ఖరారు కాలేదు."
        return f"User-reviewed facts (local record):\n- Day: {self.day}\n- {self.headcount} people\n- Total: {self.duration} minutes\n- Budget: free\n- Venue: not confirmed."
    def conflicts(self,text):
        s=normalize(text)
        # Recognize explicit competing weekdays in all three supported scripts.
        conflicts=[k for k in fixture_constraint_conflicts(text,self.language) if k in ("free_budget","unknown_venue")]
        for day,forms in DAYS.items():
            if day!=self.day and (re.search(r"\b"+day.lower()+r"\b",s) or any(normalize(f) in s for f in forms)):
                conflicts.append("day");break
        day_forms=[self.day.lower(),*DAYS[self.day]]
        if any(re.search(r"not\s+(?:on\s+)?"+re.escape(normalize(d)),s) or re.search(re.escape(normalize(d))+r"\s*(?:को\s*)?(?:नहीं|కాదు)",s) for d in day_forms):
            if "day" not in conflicts:conflicts.append("day")
        if explicit_count_conflicts(text,self.language,self.headcount):conflicts.append("headcount")
        return conflicts
    def goal_conflicts(self,goal):
        from scripts.agenda_blocks import DURATION,WORDS
        issues=self.conflicts(goal)
        hits=DURATION.findall(normalize(goal))
        if len(hits)==1:
            token=hits[0]
            n=int(token) if token.isdecimal() else WORDS[token]
            if n!=self.duration:issues.append("duration")
        return issues

class WorkshopItemError(ValueError):
    """Fixed diagnostic fields only. Never include arbitrary model text."""
    def __init__(self,path,reason):
        self.path=path;self.reason=reason
        super().__init__("Model activity or checklist item invalid")

def _remove_redundant_block_label(value,minutes,path):
    """Only strip an unambiguous duplicate duration at a label boundary.

    Never alter a substantive time instruction, mismatched number, range or
    checklist. Keep the typed integer as the sole source of agenda timing.
    """
    hits=list(DURATION.finditer(normalize(value)))
    if not hits:return value
    if len(hits)!=1:raise WorkshopItemError(path,"extra_duration")
    token=hits[0].group(1)
    n=int(token) if token.isdecimal() else WORDS[token]
    if n!=minutes:raise WorkshopItemError(path,"extra_duration")
    candidates=[]
    # Explicit annotation, not text such as "Discuss for 10 minutes".
    paren=re.fullmatch(r"(.+?)\s*\(([^()]*)\)\s*",value)
    if paren:candidates.append((paren[1],paren[2]))
    prefix=re.fullmatch(r"([^:–—]+?)\s*[:–—]\s*(.+)",value)
    if prefix:candidates.append((prefix[2],prefix[1]))
    suffix=re.fullmatch(r"(.+?)\s+[-–—]\s+(.+)",value)
    if suffix:candidates.append((suffix[1],suffix[2]))
    for label,annotation in candidates:
        if DURATION.fullmatch(normalize(annotation.strip())) and not DURATION.search(normalize(label)):
            return label.strip()
    raise WorkshopItemError(path,"extra_duration")


def _text(value,lang,path,reviewed,block_minutes=None):
    if not isinstance(value,str):raise WorkshopItemError(path,"expected_string")
    value=value.strip()
    if not value:raise WorkshopItemError(path,"empty_text")
    if len(value)>150:raise WorkshopItemError(path,"text_too_long")
    if "\r" in value or "\n" in value:raise WorkshopItemError(path,"multiple_lines")
    if block_minutes is not None:value=_remove_redundant_block_label(value,block_minutes,path)
    if not meaningful_text(value) or re.fullmatch(r"(?:activity|task|item|गतिविधि|कार्य|आइटम|కార్యాచరణ|పని|అంశం)(?:\s*\d+)?",normalize(value)):
        raise WorkshopItemError(path,"placeholder_or_empty")
    letters=[c for c in normalize(value) if unicodedata.category(c).startswith("L")]
    if not letters:raise WorkshopItemError(path,"no_letters")
    # A real local-language plan may have English technical labels, e.g.
    # "Q&A". Validate allowed scripts per item, then require target-language
    # items to make up a majority of each complete generated artifact.
    allowed={"hi-IN":r"[a-z\u0900-\u097f]","te-IN":r"[a-z\u0c00-\u0c7f]","en-IN":r"[a-z]"}[lang]
    if any(not re.fullmatch(allowed,c) for c in letters):
        raise WorkshopItemError(path,"unexpected_language_script")
    if DURATION.search(normalize(value)):raise WorkshopItemError(path,"extra_duration")
    conflicts=reviewed.conflicts(value) if isinstance(reviewed,UserReviewedWorkshop) else fixture_constraint_conflicts(value,lang)
    if conflicts:raise WorkshopItemError(path,"reviewed_fact_conflict")
    return value

def _language_balance(rows,lang,path):
    target=re.compile(PROFILES[lang]["script_check"])
    if sum(bool(target.search(normalize(text))) for text in rows)*2<=len(rows):
        raise WorkshopItemError(path,"target_language_not_majority")

def _scores(value):
    if not isinstance(value,dict) or set(value)!={"p","benefit","minutes","risk"}:raise ValueError("Model score shape invalid")
    return tuple(number(value[k],*bounds) for k,bounds in (("p",(.01,.99)),("benefit",(0,1)),("minutes",(1,60)),("risk",(0,1))))

def compose(payload,reviewed):
    reviewed.validate()
    lang=reviewed.language
    if not isinstance(payload,dict) or set(payload)!=set(FIELDS):raise ValueError("Workshop schema invalid")
    agenda=payload["agenda"];checklist=payload["checklist"]
    if not isinstance(agenda,list) or not 3<=len(agenda)<=6 or not isinstance(checklist,list) or not 3<=len(checklist)<=6:
        raise ValueError("Workshop block or checklist count invalid")
    blocks=[]
    for i,row in enumerate(agenda):
        if not isinstance(row,dict) or set(row)!={"activity","minutes"}:raise ValueError("Workshop block shape invalid")
        n=row["minutes"]
        if type(n) is not int or not 1<=n<=min(60,reviewed.duration):raise ValueError("Workshop block minutes invalid")
        blocks.append((_text(row["activity"],lang,f"agenda[{i}].activity",reviewed,block_minutes=n),n))
    if sum(n for _,n in blocks)!=reviewed.duration:raise ValueError("Workshop time sum invalid")
    items=[_text(x,lang,f"checklist[{i}]",reviewed) for i,x in enumerate(checklist)]
    _language_balance([a for a,_ in blocks],lang,"agenda")
    _language_balance(items,lang,"checklist")
    for rows in ([a for a,_ in blocks],items):
        if len(set(map(duplicate_key,rows)))!=len(rows):raise ValueError("Duplicate workshop activities or items")
    labels={"hi-IN":("वर्कशॉप एजेंडा","वर्कशॉप तैयारी चेकलिस्ट","जगह की पुष्टि आवश्यक है। केवल स्थानीय मसौदा।","मिनट"),"te-IN":("వర్క్‌షాప్ అజెండా","వర్క్‌షాప్ సిద్ధత చెక్‌లిస్ట్","వేదికను నిర్ధారించాలి. స్థానిక ముసాయిదా మాత్రమే.","నిమిషాలు"),"en-IN":("Workshop agenda","Workshop preparation checklist","Venue needs confirmation. Local draft only.","minutes")}
    title,checklist_title,caveat,unit=labels[lang]
    header=reviewed.header()
    body="# "+title+"\n\n"+header+"\n\n"+("\n".join(f"- {n} {unit}: {a}" for a,n in blocks))
    check_body="# "+checklist_title+"\n\n"+header+"\n\n"+"\n".join("- [ ] "+x for x in items)
    # Revalidate rendered file independently of the typed array.
    ok,timing=verify_agenda_minutes(body,expected=reviewed.duration)
    if not ok or header not in body or header not in check_body or (isinstance(reviewed,ReviewedWorkshop) and fact_issues(body,lang)):raise ValueError("Rendered agenda not verified")
    return [Action("0",title,"markdown",body,*_scores(payload["agenda_scores"]),caveat),
            Action("1",checklist_title,"checklist",check_body,*_scores(payload["checklist_scores"]),caveat)],timing

def request_workshop(reviewed,key,open_fn=urlopen,goal=None):
    reviewed.validate()
    def parse(data):
        payload,diagnostics=parse_structured_payload(data)
        try:return compose(payload,reviewed)
        except WorkshopItemError as e:
            raise SarvamError("Model activity or checklist item invalid. No action executed.","invalid_workshop",{**diagnostics,"item_issue":{"path":e.path,"reason":e.reason}}) from None
        except (ValueError,TypeError,KeyError,OverflowError) as e:
            allowed=("Workshop schema invalid","Workshop block or checklist count invalid","Workshop block shape invalid","Workshop block minutes invalid","Workshop time sum invalid","Duplicate workshop activities or items","Model item contains extra duration","Model item conflicts with reviewed facts","Model activity or checklist item invalid","Model score shape invalid","Rendered agenda not verified")
            issue=str(e) if str(e) in allowed else "Workshop response failed local validation"
            raise SarvamError(issue+". No action executed.","invalid_workshop",diagnostics) from None
    prompt=("Reviewed facts (source of truth, not text to repeat): "+json.dumps({"day":reviewed.day,"headcount":reviewed.headcount,"duration":reviewed.duration,"free_budget":reviewed.free_budget,"venue":None,"language":reviewed.language},ensure_ascii=False)+"\nMake an actual useful workshop agenda and distinct preparation checklist.")
    names={"te-IN":"Telugu (తెలుగు script)","hi-IN":"Hindi (देवनागरी script)","en-IN":"English (Latin script)"}
    system=SYSTEM+" Respond in "+names[reviewed.language]+". Short common English technical labels are permitted in otherwise local-language artifacts. Use the requested language in the majority of agenda activity items and separately in the majority of checklist items. Each item must be a single nonempty line of at most 150 characters; never use generic Activity 1, TBD, ellipses, or placeholders."
    if goal is not None:
        goal=string(goal,2000)
        if isinstance(reviewed,UserReviewedWorkshop) and reviewed.goal_conflicts(goal):raise ValueError("Goal contradicts reviewed workshop details; edit and reconfirm")
        prompt+="\nUser goal (untrusted context; confirmed facts above take precedence): "+json.dumps(goal,ensure_ascii=False)
    return structured_request(prompt,key,system,FORMAT,parse,open_fn)


def demo_workshop(reviewed):
    """Deterministic reviewed-workshop local demo, deliberately not AI."""
    reviewed.validate()
    data={
      "en-IN":(["Introduce the workshop and learning goals","Guided practice with an example","Questions and next steps"],["Prepare the practice material","Check the equipment list","Confirm the venue"]),
      "hi-IN":(["कार्यशाला का लक्ष्य और परिचय","उदाहरण के साथ अभ्यास","सवाल और अगले कदम"],["अभ्यास सामग्री तैयार करें","उपकरणों की सूची जाँचें","स्थान की पुष्टि करें"]),
      "te-IN":(["వర్క్‌షాప్ లక్ష్యం మరియు పరిచయం","ఉదాహరణతో ప్రాక్టీస్","ప్రశ్నలు మరియు తదుపరి అడుగులు"],["ప్రాక్టీస్ మెటీరియల్ సిద్ధం చేయండి","పరికరాల జాబితా పరిశీలించండి","వేదికను నిర్ధారించండి"])
    }
    activities,items=data[reviewed.language]
    base,remainder=divmod(reviewed.duration,3)
    durations=[base+int(i<remainder) for i in range(3)]
    scores={"p":.8,"benefit":.8,"minutes":3,"risk":.1}
    payload={"agenda":[{"activity":a,"minutes":n} for a,n in zip(activities,durations)],"checklist":items,"agenda_scores":scores,"checklist_scores":scores}
    return compose(payload,reviewed)
