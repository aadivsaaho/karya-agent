"""Offline descriptive pilot summary. Input consented rows only, no names/contacts."""
import csv,json,statistics,sys
from collections import defaultdict
RUBRIC=("rubric_day","rubric_headcount","rubric_duration","rubric_budget_and_venue","rubric_next_action")
CONDITIONS=("baseline","karya")

def bit(value):
    if value not in ("0","1"):raise ValueError("Expected 0 or 1")
    return int(value)

def summarize(rows):
    by_person=defaultdict(dict);excluded=0
    for row in rows:
        # Do not aggregate nonconsented or withdrawn data; don't return identifiers.
        if row.get("consent_to_share")!="yes" or row.get("withdrawn_or_missing_reason"):
            excluded+=1;continue
        condition=row.get("condition");person=row.get("participant_code")
        if condition not in CONDITIONS or not person or condition in by_person[person]:raise ValueError("Invalid or duplicate participant condition")
        censored=bit(row.get("censored_at_300s"));started=bit(row.get("started_by_300s"));completed=bit(row.get("completed_by_600s"))
        if censored==started:raise ValueError("Inconsistent start and censor flags")
        raw=row.get("first_meaningful_action_seconds")
        if censored and raw:raise ValueError("Censored latency must be blank")
        if not censored:
            latency=float(raw)
            if not 0<=latency<=300 or row.get("latency_observed_or_self_reported") not in ("observed","self_reported"):raise ValueError("Invalid latency")
        else:latency=None
        rubric=sum(bit(row.get(k)) for k in RUBRIC)
        if completed and not started:
            # Completion later than 5 minutes is possible. Retain both observations.
            pass
        by_person[person][condition]=(latency,started,completed,rubric)
    def stats(xs):
        return {"n":len(xs),"median":statistics.median(xs) if xs else None,"range":[min(xs),max(xs)] if xs else None}
    result={"participants_with_any_eligible_row":len(by_person),"excluded_rows":excluded,
            "note":"Descriptive convenience-sample summary; censored starts omitted from paired latency, not counted as 300 seconds. No causal claim.","conditions":{}}
    for condition in CONDITIONS:
        data=[arms[condition] for arms in by_person.values() if condition in arms]
        result["conditions"][condition]={"n":len(data),"started_by_300s":sum(d[1] for d in data),"completed_by_600s":sum(d[2] for d in data),"rubric_score":stats([d[3] for d in data]),"uncensored_latency_seconds":stats([d[0] for d in data if d[0] is not None])}
    pairs=[(arms["baseline"],arms["karya"]) for arms in by_person.values() if all(c in arms for c in CONDITIONS)]
    result["complete_pairs"]=len(pairs)
    result["paired_latency_baseline_minus_karya_seconds"]=stats([a[0]-b[0] for a,b in pairs if a[0] is not None and b[0] is not None])
    result["paired_rubric_karya_minus_baseline"]=stats([b[3]-a[3] for a,b in pairs])
    return result

if __name__=="__main__":
    if len(sys.argv)!=2:raise SystemExit("Usage: python scripts/summarize_pilot.py path/to/consented.csv")
    with open(sys.argv[1],newline="",encoding="utf-8") as f:print(json.dumps(summarize(csv.DictReader(f)),indent=2))
