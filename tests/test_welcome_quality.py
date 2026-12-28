"""Offline regressions for the exact, unedited multilingual welcome examples."""
import json
import unittest
from unittest.mock import patch
from pathlib import Path
from sarvam import (
    _WELCOME_GOALS, _WELCOME_GUIDANCE, welcome_example_kind, travel_example_issues,
    parse_with_format_contract, travel_example_pair_distinct, SarvamError, plan, PLAN_FORMAT,
)

TRAVEL = """One-day Hyderabad to Yadadri trip for 4 people next Sunday. Leave 7 AM. INR 2,000 each; INR 8,000 total maximum.
Live fares and temple timings are unverified.
Approach: Public transit
## Itinerary
- 7 AM: Depart Hyderabad (requested).
- 10 AM estimate: arrive and check actual temple timing before entry.
- 4 PM tentative: return to Hyderabad same day.
## Estimated budget
- Transport: INR 4000
- Meals: INR 2000
- Contingency: INR 1500
## Packing checklist
- Water bottle
- Identification
- Charger
## First action
Check actual temple hours and fares before booking."""
OTHER = TRAVEL.replace("Approach: Public transit","Approach: Hired/shared vehicle").replace("INR 4000","INR 3500").replace("10 AM estimate","11 AM estimate").replace("Water bottle","Refillable water bottle")
CONTRACT={"markdown":True,"table":False,"travel_example_en":True}

def response(a,b):
    def candidate(title,content):
        return {"title":title,"tool":"markdown","content":content,"p":.8,"benefit":.7,"minutes":5,"risk":.2,"caveat":"Verify live facts"}
    return {"choices":[{"finish_reason":"stop","message":{"content":json.dumps({"candidates":[candidate("Option A",a),candidate("Option B",b)]})}}]}

class WelcomeQuality(unittest.TestCase):
    def test_exact_cards_and_edited_request_scope(self):
        for locale in _WELCOME_GOALS:
            for kind,goal in enumerate(locale):
                self.assertEqual(welcome_example_kind(goal),kind)
                with patch("sarvam.structured_request") as req:
                    plan(goal,"mock")
                    prompt=req.call_args.args[2]
                    self.assertIn(_WELCOME_GUIDANCE[kind],prompt)
                    self.assertEqual(req.call_args.args[3]["json_schema"]["schema"]["properties"]["candidates"]["items"]["properties"]["tool"]["enum"],["markdown"])
        self.assertIsNone(welcome_example_kind(_WELCOME_GOALS[0][2].replace("four","five")))
        with patch("sarvam.structured_request") as req:
            plan("My unrelated checklist","mock")
            self.assertNotIn("EXACT WELCOME EXAMPLE",req.call_args.args[2])
            self.assertEqual(req.call_args.args[3],PLAN_FORMAT)

    def test_valid_alternatives_unchanged(self):
        self.assertEqual(travel_example_issues(TRAVEL),[])
        self.assertEqual(travel_example_issues(OTHER),[])
        parsed=parse_with_format_contract(response(TRAVEL,OTHER),CONTRACT)
        self.assertEqual([v.content for v in parsed],[TRAVEL,OTHER])
        self.assertTrue(travel_example_pair_distinct(parsed))

    def test_narrow_failures_each_alternative(self):
        for bad,issue in (
            (TRAVEL.replace("4 people","5 people"),"group"),
            (TRAVEL.replace("next Sunday","Saturday"),"day"),
            (TRAVEL.replace("INR 2,000 each","INR 3,000 each"),"individual_budget"),
            (TRAVEL.replace("INR 8,000 total","INR 9,000 total"),"group_budget"),
            (TRAVEL.replace("Live fares and temple timings are unverified.","Current fares confirmed."),"uncertainty"),
            (TRAVEL.replace("## Itinerary","## Plan"),"itinerary"),
            (TRAVEL.replace("return to Hyderabad same day","return to Hyderabad tomorrow"),"itinerary"),
            (TRAVEL.replace("INR 4000","INR 7000"),"budget_allocations"),
            (TRAVEL.replace("INR 4000","INR 4000 confirmed fare"),"budget_format"),
            (TRAVEL.replace("- Water bottle\n- Identification\n- Charger","- Water bottle"),"packing_items"),
        ):
            with self.subTest(issue=issue):
                self.assertIn(issue,travel_example_issues(bad))
                for a,b in ((TRAVEL,bad.replace("Approach: Public transit","Approach: Hired/shared vehicle")),(bad,OTHER)):
                    with self.assertRaises(SarvamError) as err:
                        parse_with_format_contract(response(a,b),CONTRACT)
                    self.assertEqual(err.exception.diagnostics["category"],"format_contract")

    def test_real_entry_path_mock_parser_is_scoped(self):
        with patch("sarvam.structured_request") as req:
            plan(_WELCOME_GOALS[0][2],"mock",output_language="en-IN")
            self.assertIn("## Packing checklist",req.call_args.args[2])
            parser=req.call_args.args[4]
            self.assertEqual(len(parser(response(TRAVEL,OTHER))),2)
            with self.assertRaises(SarvamError):
                parser(response(TRAVEL,OTHER.replace("INR 3500","INR 9000")))
        with patch("sarvam.structured_request") as req:
            plan(_WELCOME_GOALS[0][2],"mock",output_language="te-IN")
            self.assertNotIn("## Packing checklist",req.call_args.args[2])
            self.assertIn("Telugu",req.call_args.args[2])

    def test_observed_model_round_accepts_format_but_rejects_duplicate_approaches(self):
        fixture=json.loads((Path(__file__).parent/"fixtures/travel_live_dec28.json").read_text())
        a,b=[row["content"] for row in fixture["outputs"]]
        # Exact sanitized live outputs - former parser incorrectly rejected punctuation and "arrive back".
        self.assertEqual(travel_example_issues(a),[])
        self.assertEqual(travel_example_issues(b),[])
        self.assertIn("budget_allocations",travel_example_issues(a.replace("INR 3000.","INR 9000.")))
        self.assertIn("itinerary",travel_example_issues(b.replace("Arrive back in Hyderabad the same day.","Arrive back in Hyderabad the next day.")))
        self.assertEqual(travel_example_issues(b.replace("Arrive back in Hyderabad","Reach back in Hyderabad")),[])
        with self.assertRaises(SarvamError) as err:
            parse_with_format_contract(response(a,b),CONTRACT)
        self.assertIn("distinct",str(err.exception))
        # A label alone is not enough: copying identical allocation numbers still fails.
        a=a.replace("## Itinerary","Approach: Public transit\n## Itinerary")
        b=b.replace("## Itinerary","Approach: Hired/shared vehicle\n## Itinerary")
        with self.assertRaises(SarvamError):
            parse_with_format_contract(response(a,b),CONTRACT)
        b=b.replace("INR 3000.","INR 4000.").replace("INR 2500.","INR 2000.")
        self.assertEqual(len(parse_with_format_contract(response(a,b),CONTRACT)),2)
