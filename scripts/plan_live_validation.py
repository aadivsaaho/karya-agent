"""Opt-in, ONE-CALL 105B quality check; never run from no-credit CI.

An artifact hash alone cannot prove usefulness. Check one synthetic workshop
agenda against specific, machine-readable constraints. This is intentionally
a narrow oracle; human assessment and representative multilingual tests remain.
"""
import json
import os
import re
import sys
import tempfile
from pathlib import Path
from engine import ENGLISH_WORKSHOP_GOAL, digest, verify_chain
from sarvam import plan, SarvamError
from server import Store


def check_agenda(actions):
    candidates=[a for a in actions if a.tool=="markdown" and "agenda" in a.title.casefold()]
    if len(candidates)!=1:
        raise ValueError("Expected one explicit agenda candidate")
    a=candidates[0]
    text=a.content.casefold()
    time_slots=re.findall(r"^\s*[-*]\s*(\d+)\s*(?:minutes?|mins?)\s*[:–-]\s*(\S.+)$",text,re.M)
    if len(time_slots)<3 or sum(int(x[0]) for x in time_slots)!=45 or any(int(x[0])<1 for x in time_slots):
        raise ValueError("Agenda must contain at least three labeled time blocks totaling 45 minutes")
    if not re.search(r"\bsaturday\b",text):
        raise ValueError("Agenda day not verified: Saturday")
    # Accept ordinary paraphrases with the exact count; never accept a number
    # merely because it is present as a time-block duration.
    count=r"(?:15|fifteen)"
    group=r"(?:(?:beginner|beginning|college|novice|first-year)\s+){0,3}(?:beginners|students|participants|learners|attendees|people)"
    if not re.search(rf"\b{count}\s+{group}\b",text):
        raise ValueError("Agenda headcount not verified: 15 people")
    if not re.search(r"\b(?:free|no cost|zero cost)\b",text):
        raise ValueError("Agenda lacks the free-budget constraint")
    if not re.search(r"\bvenue\s*:\s*(?:not (?:yet )?confirmed|unconfirmed|to be confirmed|pending(?: confirmation)?|tbd)\b",text):
        raise ValueError("Agenda must explicitly preserve the unknown venue")
    return a


def main():
    # An explicit runtime flag and credentials are required; no retries/fallback calls.
    if os.getenv("KARYA_ALLOW_SINGLE_LIVE_VALIDATION")!="yes" or not os.getenv("SARVAM_API_KEY"):
        print("NOT RUN: requires explicit live-call authorization and configured server key.")
        return 2
    goal=ENGLISH_WORKSHOP_GOAL+" For the agenda option, include a clear facts header in the artifact content itself: Day: Saturday; Participants: 15 beginners; Cost: Free; Venue: not confirmed. Use bullet lines '- N minutes: activity' totaling 45 minutes. Return one agenda and one distinct checklist or draft."
    try:
        actions=plan(goal,os.environ["SARVAM_API_KEY"])
        a=check_agenda(actions)
        with tempfile.TemporaryDirectory() as path:
            store=Store(path)
            run=store.create(goal,"live",actions)
            result=store.execute(run["id"],a.id,True)
            if not result["receipt"] or not verify_chain(result["events"],result["head"]):
                raise ValueError("Synthetic approved artifact or audit verification failed")
            data=store.artifact(result["id"],a.id)
            if digest(data)!=result["receipt"]["sha256"] or data!=a.content.encode():
                raise ValueError("Artifact does not match approved agenda")
        print("PASS: one live 105B request; required agenda constraints, approved bytes and audit verified.")
        return 0
    except SarvamError as e:
        print("FAIL: "+str(e),json.dumps(e.diagnostics,sort_keys=True))
    except ValueError as e:
        print("FAIL: "+str(e))
    return 1

if __name__=="__main__":
    sys.exit(main())
