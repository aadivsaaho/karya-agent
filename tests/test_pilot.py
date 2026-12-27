"""Synthetic-only calculation tests; not real user evidence."""
import unittest
from scripts.summarize_pilot import summarize,RUBRIC

def fixture(person="TEST",condition="baseline",latency="120",**params):
    return {"participant_code":person,"condition":condition,"consent_to_share":"yes","censored_at_300s":"0","started_by_300s":"1","completed_by_600s":"0","first_meaningful_action_seconds":latency,"latency_observed_or_self_reported":"observed",**{k:"1" for k in RUBRIC},**params}

class PilotTests(unittest.TestCase):
    def test_empty_study_reports_no_measurement(self):
        r=summarize([]);self.assertEqual(r["complete_pairs"],0);self.assertIsNone(r["paired_latency_baseline_minus_karya_seconds"]["median"])
    def test_paired_descriptive_and_censoring(self):
        rows=[fixture(),fixture(condition="karya",latency="50"),fixture(person="TEST2",latency="",censored_at_300s="1",started_by_300s="0"),fixture(person="TEST2",condition="karya",latency="80")]
        r=summarize(rows);self.assertEqual(r["complete_pairs"],2);self.assertEqual(r["paired_latency_baseline_minus_karya_seconds"],{"n":1,"median":70.0,"range":[70.0,70.0]})
        self.assertEqual(r["conditions"]["baseline"]["started_by_300s"],1)
        self.assertNotIn("TEST",str(r))
    def test_withdrawn_or_unconsented_excluded_and_duplicate_rejected(self):
        r=summarize([fixture(consent_to_share="no"),fixture(withdrawn_or_missing_reason="withdrew")]);self.assertEqual(r["participants_with_any_eligible_row"],0);self.assertEqual(r["excluded_rows"],2)
        with self.assertRaises(ValueError):summarize([fixture(),fixture()])
        with self.assertRaises(ValueError):summarize([fixture(latency="300",censored_at_300s="1",started_by_300s="0")])
