"""Typed workshop blueprint + independently reviewed event record.

The model generates real useful activities and checklist items, not a duplicate
of facts already verified. The local composer carries all facts visibly into
both drafts, and exact positive integers determine the agenda total. This
adapter is currently used only in the bounded synthetic validation, not by
arbitrary production voice goals. No API retries or raw output logging.
"""
from dataclasses import dataclass
import json
import re
from urllib.request import urlopen
from engine import Action,number,string
from sarvam import SarvamError,structured_request,parse_structured_payload,meaningful_text,duplicate_key
from scripts.agenda_blocks import normalize,verify_agenda_minutes
from scripts.voice_goal_validation import FIXTURE_FACTS,fixture_constraint_conflicts,PROFILES,review_fixture_transcript,fact_issues

SCORES={"type":"object","properties":{k:{"type":"number"} for k in ("p","benefit","minutes","risk")},"required":["p","benefit","minutes","risk"],"additionalProperties":False}
BLOCK={"type":"object","properties":{"activity":{"type":"string"},"minutes":{"type":"integer"}},"required":["activity","minutes"],"additionalProperties":False}
FIELDS={"agenda":{"type":"array","items":BLOCK},"checklist":{"type":"array","items":{"type":"string"}},"agenda_scores":SCORES,"checklist_scores":SCORES}
FORMAT={"type":"json_schema","json_schema":{"name":"karya_workshop_blocks","strict":True,"schema":{"type":"object","properties":FIELDS,"required":list(FIELDS),"additionalProperties":False}}}
SYSTEM="""Generate an agenda and preparation checklist for the reviewed workshop goal. Return the JSON schema only. The agenda consists of 3 to 6 distinct activities, each activity a short single-line practical instruction in the user's language and minutes a positive integer. Their sum MUST equal the reviewed duration. The checklist contains 3 to 6 distinct practical preparation items in the user's language, each a single line. Do not repeat day, total attendee count, budget, venue or event duration in the activities; those are rendered separately by the app from reviewed values. Do not make up a venue or fee. Do not claim external execution. Scores are subjective estimates of usefulness and benefit (p 0.01–0.99, benefit 0–1), review/preparation effort (minutes 1–60, not event duration), and risk (0–1). Avoid placeholders or copying examples. Use 3–6 concrete activities and items suitable for an actual workshop."""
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

def _text(value,lang):
    value=string(value,150)
    if not meaningful_text(value) or re.fullmatch(r"(?:activity|task|item|गतिविधि|कार्य|आइटम|కార్యాచరణ|పని|అంశం)(?:\s*\d+)?",normalize(value)) or "\n" in value or "\r" in value or not re.search(PROFILES[lang]["script_check"],normalize(value)):
        raise ValueError("Model activity or checklist item invalid")
    # Structured minutes are authoritative. A second textual minute claim
    # inside an activity can conflict or make arithmetic ambiguous.
    from scripts.agenda_blocks import DURATION
    if DURATION.search(normalize(value)):raise ValueError("Model item contains extra duration")
    if fixture_constraint_conflicts(value,lang):raise ValueError("Model item conflicts with reviewed facts")
    return value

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
    for row in agenda:
        if not isinstance(row,dict) or set(row)!={"activity","minutes"}:raise ValueError("Workshop block shape invalid")
        n=row["minutes"]
        if type(n) is not int or not 1<=n<=reviewed.duration:raise ValueError("Workshop block minutes invalid")
        blocks.append((_text(row["activity"],lang),n))
    if sum(n for _,n in blocks)!=reviewed.duration:raise ValueError("Workshop time sum invalid")
    items=[_text(x,lang) for x in checklist]
    for rows in ([a for a,_ in blocks],items):
        if len(set(map(duplicate_key,rows)))!=len(rows):raise ValueError("Duplicate workshop activities or items")
    labels={"hi-IN":("वर्कशॉप एजेंडा","वर्कशॉप तैयारी चेकलिस्ट","जगह की पुष्टि आवश्यक है। केवल स्थानीय मसौदा।","मिनट"),"te-IN":("వర్క్‌షాప్ అజెండా","వర్క్‌షాప్ సిద్ధత చెక్‌లిస్ట్","వేదికను నిర్ధారించాలి. స్థానిక ముసాయిదా మాత్రమే.","నిమిషాలు"),"en-IN":("Workshop agenda","Workshop preparation checklist","Venue needs confirmation. Local draft only.","minutes")}
    title,checklist_title,caveat,unit=labels[lang]
    header=reviewed.header()
    body="# "+title+"\n\n"+header+"\n\n"+("\n".join(f"- {n} {unit}: {a}" for a,n in blocks))
    check_body="# "+checklist_title+"\n\n"+header+"\n\n"+"\n".join("- [ ] "+x for x in items)
    # Revalidate rendered file independently of the typed array.
    ok,timing=verify_agenda_minutes(body)
    if not ok or fact_issues(body,lang):raise ValueError("Rendered agenda not verified")
    return [Action("0",title,"markdown",body,*_scores(payload["agenda_scores"]),caveat),
            Action("1",checklist_title,"checklist",check_body,*_scores(payload["checklist_scores"]),caveat)],timing

def request_workshop(reviewed,key,open_fn=urlopen):
    reviewed.validate()
    def parse(data):
        payload,diagnostics=parse_structured_payload(data)
        try:return compose(payload,reviewed)
        except (ValueError,TypeError,KeyError,OverflowError) as e:
            allowed=("Workshop schema invalid","Workshop block or checklist count invalid","Workshop block shape invalid","Workshop block minutes invalid","Workshop time sum invalid","Duplicate workshop activities or items","Model item contains extra duration","Model item conflicts with reviewed facts","Model activity or checklist item invalid","Model score shape invalid","Rendered agenda not verified")
            issue=str(e) if str(e) in allowed else "Workshop response failed local validation"
            raise SarvamError(issue+". No action executed.","invalid_workshop",diagnostics) from None
    prompt=("Reviewed facts (source of truth, not text to repeat): "+json.dumps({"day":reviewed.day,"headcount":reviewed.headcount,"duration":reviewed.duration,"free_budget":reviewed.free_budget,"venue":None,"language":reviewed.language},ensure_ascii=False)+"\nMake an actual useful workshop agenda and distinct preparation checklist.")
    return structured_request(prompt,key,SYSTEM,FORMAT,parse,open_fn)
