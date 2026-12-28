"""Offline regressions for the exact, unedited multilingual welcome examples."""
import json
import unittest
from unittest.mock import patch
from pathlib import Path
from sarvam import (
    _WELCOME_GOALS, _WELCOME_GUIDANCE, welcome_example_kind, travel_example_issues,
    parse_with_format_contract, travel_example_pair_distinct, welcome_procurement_issues,
    plan_shape_issues, SarvamError, plan, PLAN_FORMAT,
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

def response(a,b,titles=("Option A","Option B")):
    def candidate(title,content):
        return {"title":title,"tool":"markdown","content":content,"p":.8,"benefit":.7,"minutes":5,"risk":.2,"caveat":"Verify live facts"}
    return {"choices":[{"finish_reason":"stop","message":{"content":json.dumps({"candidates":[candidate(titles[0],a),candidate(titles[1],b)]})}}]}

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

    def test_second_live_round_travel_chronological_same_day_return(self):
        fixture=json.loads((Path(__file__).parent/"fixtures/welcome_five_live_dec28.json").read_text())
        a,b=[row["content"] for row in fixture["outputs"]["2"]]
        self.assertEqual(travel_example_issues(a),[])
        self.assertEqual(travel_example_issues(b),[])
        self.assertEqual(len(parse_with_format_contract(response(a,b),CONTRACT)),2)
        self.assertEqual(travel_example_issues(b.replace("7 PM: Reach Hyderabad","19:00: Reach Hyderabad")),[])
        for bad in (
            b.replace("7 PM: Reach Hyderabad","6 AM: Reach Hyderabad"),
            b.replace("7 PM: Reach Hyderabad","7 PM: Reach Hyderabad the next day"),
            b.replace("7 PM: Reach Hyderabad","7 PM: Begin return journey to Hyderabad"),
            b.replace("7 PM: Reach Hyderabad","9 AM: Reach Hyderabad"),
            b.replace("3:30 PM: Begin return journey to Hyderabad","3:30 PM: Visit temple again"),
        ):
            self.assertIn("itinerary",travel_example_issues(bad))

    def test_observed_interview_overlength_and_new_compact_prompt(self):
        fixture=json.loads((Path(__file__).parent/"fixtures/welcome_five_live_dec28.json").read_text())
        a,b=[row["content"] for row in fixture["outputs"]["1"]]
        self.assertGreater(len(a),2400)
        raw=json.loads(response(a,b)["choices"][0]["message"]["content"])
        self.assertIn({"path":"candidates[0].content","code":"text_too_long"},plan_shape_issues(raw))
        with patch("sarvam.structured_request") as req:
            plan(_WELCOME_GOALS[0][1],"dummy",output_language="en-IN")
            prompt=req.call_args.args[2]
            for term in ("UNDER 2000 CHARACTERS","exactly ten short realistic numbered questions","minutes summing to 60","portfolio storytelling","4–6 examples"):
                self.assertIn(term,prompt)

    def test_observed_procurement_date_and_column_failures(self):
        fixture=json.loads((Path(__file__).parent/"fixtures/welcome_five_live_dec28.json").read_text())
        a,b=[row["content"] for row in fixture["outputs"]["3"]]
        self.assertTrue(welcome_procurement_issues(a))
        self.assertTrue(welcome_procurement_issues(b))
        self.assertTrue(welcome_procurement_issues("Confirm delivery schedule relative to 29 December"))
        self.assertTrue(welcome_procurement_issues("First action: Call both suppliers today"))
        self.assertFalse(welcome_procurement_issues("Decision by 29 December; delivery date unknown. Ask suppliers separately."))
        with patch("sarvam.structured_request") as req:
            plan(_WELCOME_GOALS[0][3],"dummy",output_language="en-IN")
            prompt=req.call_args.args[2]
            self.assertIn("NOT a delivery deadline",prompt)
            self.assertIn("Supplier A and Supplier B",prompt)
            parser=req.call_args.args[4]
            with self.assertRaises(SarvamError):
                parser(response(a,b))
            a=a.replace("Confirm ability to meet 29 December target date","Record quote by 29 December; ask delivery separately")
            b=b.replace("Route 1: Local supplier","Supplier A").replace("Route 2: Online / catalog supplier","Supplier B").replace("Confirm delivery schedule relative to 29 December","Ask for the unknown delivery schedule separately").replace("First action: Call both suppliers today","First action: Find one actual supplier contact").replace("Decide and place order before decision deadline","Compare quotes by 29 December")
            self.assertFalse(welcome_procurement_issues(a))
            self.assertFalse(welcome_procurement_issues(b))
            self.assertEqual(len(parser(response(a,b))),2)

    def test_student_and_research_guidance_is_distinct_and_relevant(self):
        for idx,markers in ((0,("biography-to-mathematics","mathematical-contribution-first")),(4,("engineering/system-design","local-environment","do not invent citations, budget, venue or class-year requirements"))):
            with patch("sarvam.structured_request") as req:
                plan(_WELCOME_GOALS[0][idx],"dummy",output_language="en-IN")
                prompt=req.call_args.args[2]
                for marker in markers:self.assertIn(marker,prompt)

    def test_targeted_live_round_accepts_title_duration_and_approach_headings(self):
        fixture=json.loads((Path(__file__).parent/"fixtures/welcome_targeted_live_dec28.json").read_text())
        a,b=fixture["outputs"]["2"]
        for row in (a,b):
            self.assertEqual(travel_example_issues(row["content"],row["title"]),[])
            self.assertIn("duration",travel_example_issues(row["content"]))
        titles=(a["title"],b["title"])
        parsed=parse_with_format_contract(response(a["content"],b["content"],titles),CONTRACT)
        self.assertEqual([item.content for item in parsed],[a["content"],b["content"]])
        self.assertTrue(travel_example_pair_distinct(parsed))
        for bad in (
            b["content"].replace("6:30 PM (tentative): Arrive back in Hyderabad.","6:30 PM: Arrive back in Hyderabad the next day."),
            b["content"].replace("6:30 PM (tentative): Arrive back in Hyderabad.","6:30 AM: Arrive back in Hyderabad."),
            b["content"].replace("6:30 PM (tentative): Arrive back in Hyderabad.","6:30 PM: Begin return journey to Hyderabad."),
        ):
            self.assertIn("itinerary",travel_example_issues(bad,b["title"]))
            with self.assertRaises(SarvamError):
                parse_with_format_contract(response(a["content"],bad,titles),CONTRACT)
        # The actual interview and procurement responses from the same targeted run
        # must still pass their scoped format/contract checks.
        for kind in (1,3):
            rows=fixture["outputs"][str(kind)]
            with patch("sarvam.structured_request") as req:
                plan(_WELCOME_GOALS[0][kind],"dummy",output_language="en-IN")
                parser=req.call_args.args[4]
                self.assertEqual(len(parser(response(rows[0]["content"],rows[1]["content"],tuple(r["title"] for r in rows)))),2)
