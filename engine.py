"""KARYA's inspectable, bounded, stochastic decision engine."""
from __future__ import annotations
from dataclasses import dataclass, asdict
from hashlib import sha256
import json
import math
from typing import Any

ALLOWED_TOOLS = {"markdown", "draft_email", "checklist"}
GENESIS = "0" * 64
MAX_CANDIDATES = 4
DISCOUNT = .85
COST_WEIGHT = .025
RISK_WEIGHT = .45

def canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()

def digest(data: bytes) -> str:
    return sha256(data).hexdigest()

def number(value, low, high):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or not low <= value <= high:
        raise ValueError("Number outside allowed bounds")
    return float(value)

def string(value, maximum):
    if not isinstance(value, str) or not value.strip() or len(value) > maximum:
        raise ValueError("Missing or oversized text")
    return value.strip()

@dataclass(frozen=True)
class Action:
    id: str
    title: str
    tool: str
    content: str
    p: float
    benefit: float
    minutes: float
    risk: float
    caveat: str

    @staticmethod
    def parse(row, i):
        if not isinstance(row, dict) or row.get("tool") not in ALLOWED_TOOLS:
            raise ValueError("Unrecognized action")
        return Action(str(i), string(row.get("title"), 100), row["tool"],
                      string(row.get("content"), 6000), number(row.get("p"), .01, .99),
                      number(row.get("benefit"), 0, 1), number(row.get("minutes"), 1, 60),
                      number(row.get("risk"), 0, 1), string(row.get("caveat"), 240))

def validate_candidates(value):
    if not isinstance(value, dict) or not isinstance(value.get("candidates"), list):
        raise ValueError("Expected candidates list")
    rows = value["candidates"]
    if not 2 <= len(rows) <= MAX_CANDIDATES:
        raise ValueError("Require two to four options")
    return [Action.parse(row, i) for i, row in enumerate(rows)]

def probability(a, observed=None):
    # This is the planner's estimate of usefulness, conditional on making
    # the artifact. File readback does not establish usefulness or goal success.
    return number(a.p,.01,.99)

def local_write_history(a, observed):
    """Independent storage reliability evidence, not semantic calibration."""
    stat=observed.get(a.tool,{"success":0,"failure":0})
    s,f=stat["success"],stat["failure"]
    n=s+f
    return {"verified_writes":s,"failed_writes":f,
            "smoothed_write_rate":round((1+s)/(2+n),4) if n else None}

def immediate(a, p):
    return p*a.benefit-COST_WEIGHT*a.minutes-RISK_WEIGHT*a.risk

def rank(actions, observed=None, horizon=2):
    """Bounded MAX/chance tree with sensitivity stress tests.
    Success ends the current task, failure may enable fallback (new approval).
    Model probabilities are estimates, not calibrated guarantees.
    """
    observed = observed or {}
    if not 1 <= horizon <= 3:
        raise ValueError("Unsupported horizon")
    probs = {a.id: probability(a, observed) for a in actions}
    def val(a, others, depth, ps):
        immediate_value = immediate(a, ps[a.id])
        if depth == 1 or not others:
            return immediate_value, None
        scored = [(val(b, [x for x in others if x!=b], depth-1, ps)[0], b) for b in others]
        next_value, next_action = max(scored, key=lambda x:x[0])
        return immediate_value + (1-ps[a.id])*DISCOUNT*max(0,next_value), next_action.id if next_value>0 else None

    # Stress each route's estimated probability, one at a time, and all together.
    # These are deterministic hypothetical perturbations, not statistical confidence bounds.
    scenarios=[probs, {k:max(.01,v-.15) for k,v in probs.items()},
               {k:min(.99,v+.15) for k,v in probs.items()}]
    for aid in probs:
        for change in (-.15,.15):
            scenarios.append({**probs,aid:max(.01,min(.99,probs[aid]+change))})
    # Avoid counting clipped boundary cases as extra evidence.
    scenarios=list({tuple(ps.items()):ps for ps in scenarios}.values())
    values=[{a.id:val(a,[b for b in actions if b!=a],horizon,ps)[0] for a in actions} for ps in scenarios]
    result=[]
    for a in actions:
        score, fallback = val(a, [b for b in actions if b!=a], horizon,probs)
        worst=min(v[a.id] for v in values)
        regret=max(max(v.values())-v[a.id] for v in values)
        wins=sum(v[a.id]>=max(v.values())-1e-9 for v in values)
        # Keep nominal utility primary and expose potential regret separately.
        result.append((score,regret,{**asdict(a), "probability":round(probs[a.id],4),
                       "local_write_history":local_write_history(a,observed),
                       "immediate_utility":round(immediate(a,probs[a.id]),4),
                       "lookahead_utility":round(score,4), "fallback_id":fallback,
                       "worst_stress_utility":round(worst,4),"max_stress_regret":round(regret,4),
                       "stress_wins":wins,"stress_scenarios":len(scenarios)}))
    # Rank using full precision; display rounding must never change a recommendation.
    return [row for _,_,row in sorted(result,key=lambda x:(-x[0],x[1],x[2]["id"]))]

def apply_critique(actions, judgments):
    """Conservative blend: use independent goal-fit opinion to refine estimated benefit.
    Keep p untouched: goal alignment is not the probability of execution success.
    """
    from dataclasses import replace
    return [replace(a,benefit=round(.65*a.benefit+.35*judgments[a.id]["goal_fit"],4)) for a in actions]

def append_event(events, event):
    core = {"seq":len(events)+1,"previous":events[-1]["hash"] if events else GENESIS, **event}
    row = {**core, "hash":digest(canonical(core))}
    events.append(row)
    return row

def verify_chain(events, trusted_head=None):
    prev=GENESIS
    for i,event in enumerate(events,1):
        core={k:v for k,v in event.items() if k!="hash"}
        if core.get("seq")!=i or core.get("previous")!=prev or digest(canonical(core))!=event.get("hash"):
            return False
        prev=event["hash"]
    return trusted_head is None or prev==trusted_head

TELUGU_WORKSHOP_GOAL = "మా కాలేజీ కోడింగ్ క్లబ్ కోసం శనివారం 15 మంది కొత్తవాళ్లకు 45 నిమిషాల ఉచిత వర్క్‌షాప్ అజెండా కావాలి. వేదిక ఇంకా ఖరారు కాలేదు."

def telugu_workshop_candidates():
    # Fixed fictional walkthrough: this is deterministic sample content, not a model answer.
    return validate_candidates({"candidates":[
        {"title":"45 నిమిషాల వర్క్‌షాప్ అజెండా","tool":"markdown","content":"# కోడింగ్ క్లబ్: తొలి వర్క్‌షాప్ అజెండా\n\nశనివారం · 15 మంది కొత్తవాళ్లు · ఉచితం\n\n- 5 నిమిషాలు: పరిచయం, లక్ష్యం\n- 10 నిమిషాలు: చిన్న కోడ్ డెమో\n- 20 నిమిషాలు: జంటలుగా లేదా చిన్న బృందాలుగా ప్రాక్టీస్\n- 10 నిమిషాలు: ప్రశ్నలు, తదుపరి అడుగు\n\nమొత్తం: 45 నిమిషాలు.\nవేదిక: ఇంకా ఖరారు కాలేదు.\nతదుపరి అడుగు: వేదిక, అవసరమైన పరికరాలు నిర్ధారించాలి.\n","p":.88,"benefit":.96,"minutes":3,"risk":.06,"caveat":"స్థిరమైన తెలుగు నమూనా (AI కాదు); వేదికను నిర్ధారించాలి."},
        {"title":"వర్క్‌షాప్ సిద్ధత చెక్‌లిస్ట్","tool":"checklist","content":"# సిద్ధత చెక్‌లిస్ట్\n\n- [ ] శనివారం 15 మందికి సరిపోయే వేదిక నిర్ధారించాలి\n- [ ] ఉచితంగా అందుబాటులో ఉన్న పరికరాలు చూసుకోవాలి\n- [ ] 45 నిమిషాల అజెండాను సమీక్షించాలి\n- [ ] కొత్తవాళ్లకు సరిపడే కోడ్ ఉదాహరణ ఎంచుకోవాలి\n","p":.92,"benefit":.68,"minutes":2,"risk":.05,"caveat":"స్థిరమైన నమూనా మాత్రమే; బయటకు ఏ సందేశం పంపదు."},
        {"title":"క్లబ్ సభ్యులకు సందేశ ముసాయిదా","tool":"draft_email","content":"విషయం: శనివారం ఉచిత కోడింగ్ వర్క్‌షాప్\n\nనమస్కారం! 15 మంది కొత్తవాళ్ల కోసం 45 నిమిషాల వర్క్‌షాప్ ప్లాన్ చేస్తున్నాం. వేదిక ఇంకా ఖరారు కాలేదు. సమయం, వేదిక నిర్ధారించిన తరువాత వివరాలను పంచుకుందాం.\n","p":.75,"benefit":.6,"minutes":4,"risk":.1,"caveat":"స్థిరమైన ముసాయిదా మాత్రమే; సందేశం పంపబడదు."}
    ]})

ENGLISH_WORKSHOP_GOAL = "Create a 45-minute free workshop agenda for my college coding club on Saturday for 15 beginners. The venue is not confirmed."
def english_workshop_candidates():
    # A separate deterministic, labeled English presentation fixture.
    return validate_candidates({
      "candidates": [
        {
          "title": "45-minute workshop agenda",
          "tool": "markdown",
          "content": "# Coding club: beginner workshop agenda\n\nSaturday | 15 beginners | Free\n\n- 5 minutes: introductions and goals\n- 10 minutes: short code demonstration\n- 20 minutes: practice in pairs or small groups\n- 10 minutes: questions and next steps\n\nTotal: 45 minutes.\nVenue: not confirmed.\nNext step: confirm the venue and available equipment.\n",
          "p": 0.88,
          "benefit": 0.96,
          "minutes": 3,
          "risk": 0.06,
          "caveat": "Fixed English sample (not AI); confirm the venue."
        },
        {
          "title": "Workshop readiness checklist",
          "tool": "checklist",
          "content": "# Workshop readiness checklist\n\n- [ ] Confirm a Saturday venue for 15 beginners\n- [ ] Confirm free access and equipment\n- [ ] Review the 45-minute agenda\n- [ ] Prepare a beginner-friendly coding exercise\n",
          "p": 0.92,
          "benefit": 0.68,
          "minutes": 2,
          "risk": 0.05,
          "caveat": "Fixed sample only; no external action will be taken."
        },
        {
          "title": "Draft a club announcement",
          "tool": "draft_email",
          "content": "Subject: Saturday beginner coding workshop\n\nHello! We are planning a free 45-minute coding workshop for 15 beginners on Saturday. The venue is not confirmed. Please wait for confirmed details before sharing the invitation.\n",
          "p": 0.75,
          "benefit": 0.6,
          "minutes": 4,
          "risk": 0.1,
          "caveat": "Fixed draft only; nothing is sent."
        }
      ]
    })

def demo_candidates(goal):
    # Explicitly not AI output; useful editable artifact with user-provided intent only.
    safe=goal.strip()
    if safe == TELUGU_WORKSHOP_GOAL:
        return telugu_workshop_candidates()
    if safe == ENGLISH_WORKSHOP_GOAL:
        return english_workshop_candidates()
    return validate_candidates({"candidates":[
      {"title":"Start with a concrete deliverable","tool":"markdown","content":f"# Working brief\n\n## Goal\n{safe}\n\n## First draft\nWrite the key facts and desired outcome here.\n\n## Next step\nReview and complete the missing facts before publishing.\n","p":.78,"benefit":.88,"minutes":5,"risk":.1,"caveat":"Template only; add and verify your actual facts."},
      {"title":"Make an immediate action checklist","tool":"checklist","content":f"# Action checklist\n\nGoal: {safe}\n\n- [ ] Gather essential facts\n- [ ] Complete one two-minute action\n- [ ] Review the result\n","p":.93,"benefit":.64,"minutes":2,"risk":.05,"caveat":"No external action will be taken."},
      {"title":"Prepare an editable message draft","tool":"draft_email","content":f"Subject: Next steps\n\nHello,\n\nI'm working on the following goal: {safe}\n\n[Add specific facts and recipient details.]\n\nThanks","p":.65,"benefit":.76,"minutes":4,"risk":.18,"caveat":"Draft only. Never sent; review details first."}
    ]})
