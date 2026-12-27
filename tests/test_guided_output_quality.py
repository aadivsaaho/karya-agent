"""Regression for the Dec 27 hosted student and teacher quality checks."""
import json
import unittest
from sarvam import SCHEMA, plan_shape_issues

class GuidedOutputQuality(unittest.TestCase):
    def test_multicomponent_prompt_covers_all_requested_outputs(self):
        self.assertIn("ALL explicitly requested deliverables", SCHEMA)
        self.assertIn("never split an email, agenda, checklist", SCHEMA)
        self.assertIn("not in completeness", SCHEMA)

    def test_native_script_project_has_space_but_remains_bounded(self):
        example=json.loads(SCHEMA.split("not content to copy:\n",1)[1].split("\nUse the same STRUCTURE",1)[0])
        example["candidates"][0]["content"]="రామానుజన్ ప్రాజెక్ట్ ప్రణాళిక. " * 50
        self.assertGreater(len(example["candidates"][0]["content"]),1000)
        self.assertLessEqual(len(example["candidates"][0]["content"]),2400)
        self.assertEqual(plan_shape_issues(example),[])
        example["candidates"][0]["content"]="అ"*2401
        self.assertIn({"path":"candidates[0].content","code":"text_too_long"},plan_shape_issues(example))

    def test_specialist_prompt_requires_two_complete_standalone_artifacts(self):
        from unittest.mock import patch
        from sarvam import plan
        for language,label in (("en-IN","First action:"),("te-IN","మొదటి చర్య:"),("hi-IN","पहला कदम:")):
            with patch("sarvam.structured_request") as request:
                plan("Synthetic composite task","not-a-real-key",output_language=language)
                prompt=request.call_args.args[2]
                self.assertIn("BOTH options MUST use tool markdown",prompt)
                self.assertIn("ALL user-supplied material facts",prompt)
                self.assertIn("independently draft option 2",prompt)
                self.assertIn(label,prompt)
                self.assertNotIn("(Telugu: మొదటి చర్య:; Hindi:",prompt)
