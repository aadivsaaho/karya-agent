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

    def test_composite_format_contract_and_real_table(self):
        from unittest.mock import patch
        from sarvam import plan, requested_format_contract, has_markdown_table, parse_with_format_contract, PLAN_FORMAT, SarvamError
        self.assertEqual(requested_format_contract("Make a comparison table and checklist"),{"markdown":True,"table":True})
        self.assertTrue(requested_format_contract("6 స్లైడ్ల ప్రెజెంటేషన్ మరియు చెక్‌లిస్ట్")["markdown"])
        self.assertTrue(requested_format_contract("यात्रा-तैयारी योजना और सामान की चेकलिस्ट")["markdown"])
        self.assertFalse(requested_format_contract("Make a checklist")["markdown"])
        self.assertFalse(requested_format_contract("Draft email for my teacher")["markdown"])
        self.assertFalse(has_markdown_table("- comparison item\n- second item"))
        table="| Item | Quote |\n| --- | --- |\n| Chair | Unknown |"
        self.assertTrue(has_markdown_table(table))
        self.assertTrue(has_markdown_table("Item | Quote\n--- | ---\nChair | Unknown"))
        self.assertTrue(has_markdown_table(r"| A | B |"+ "\n| --- | --- |\n"+r"| A\|B | Unknown |"))
        self.assertFalse(has_markdown_table("| Item | Quote |\n| --- | --- | --- |\n| Chair | Unknown |"))
        self.assertFalse(has_markdown_table("| Item | Quote |\n| --- | --- |\n| Chair | Unknown | Extra |"))
        self.assertFalse(has_markdown_table("| Item | Quote |\n| --- | --- |\n| Chair | Unknown |\n| Desk | Unknown | Extra |"))
        self.assertEqual(requested_format_contract("Naku polika pattika mariyu check list kavali"),{"markdown":True,"table":True})
        self.assertEqual(requested_format_contract("Mujhe tulna talika aur check-list chahiye"),{"markdown":True,"table":True})
        with patch("sarvam.structured_request") as request:
            plan("Make a comparison table and checklist","dummy",output_language="en-IN")
            fmt=request.call_args.args[3]
            self.assertEqual(fmt["json_schema"]["schema"]["properties"]["candidates"]["items"]["properties"]["tool"]["enum"],["markdown"])
            self.assertEqual(len(PLAN_FORMAT["json_schema"]["schema"]["properties"]["candidates"]["items"]["properties"]["tool"]["enum"]),3)
        row={"title":"Option","tool":"markdown","content":table,"p":.8,"benefit":.7,"minutes":5,"risk":.2,"caveat":"Verify actual figures"}
        second={**row,"title":"Other","content":"- Checklist only"}
        def envelope(a,b):
            return {"choices":[{"finish_reason":"stop","message":{"content":json.dumps({"candidates":[a,b]})}}]}
        with self.assertRaises(SarvamError) as error:
            parse_with_format_contract(envelope(row,second),{"markdown":True,"table":True})
        self.assertEqual(error.exception.diagnostics["category"],"format_contract")
        good= {**second,"content":table+"\n- Request a quote"}
        self.assertEqual(len(parse_with_format_contract(envelope(row,good),{"markdown":True,"table":True})),2)

    def test_decision_deadline_does_not_imply_delivery_deadline(self):
        from sarvam import decision_without_delivery_deadline, unsupported_delivery_deadline, parse_with_format_contract, SarvamError
        self.assertTrue(decision_without_delivery_deadline("Decision by 29 December; delivery cost unknown."))
        self.assertFalse(decision_without_delivery_deadline("Decision by 29 December, deliver by 30 December."))
        self.assertTrue(unsupported_delivery_deadline("Confirm delivery can be completed before or by the 29 December decision deadline."))
        self.assertTrue(unsupported_delivery_deadline("| Lead time | Confirm delivery schedule | Must align with decision date |"))
        self.assertFalse(unsupported_delivery_deadline("Decision deadline: 29 December. Confirm delivery separately; no delivery deadline specified."))
        self.assertFalse(unsupported_delivery_deadline("Confirm delivery lead time with each supplier."))
        row={"title":"Option","tool":"markdown","content":"Confirm delivery can be completed before the decision deadline.","p":.8,"benefit":.7,"minutes":5,"risk":.2,"caveat":"Verify facts"}
        second={**row,"title":"Other","content":"Ask for delivery lead time separately."}
        envelope={"choices":[{"finish_reason":"stop","message":{"content":json.dumps({"candidates":[row,second]})}}]}
        with self.assertRaises(SarvamError) as e:
            parse_with_format_contract(envelope,{"markdown":False,"table":False,"decision_only":True})
        self.assertEqual(e.exception.diagnostics["category"],"deadline_contract")

    def test_replay_actual_live_english_artifact_preserves_content_and_corrects_caveat(self):
        from pathlib import Path
        from sarvam import parse_with_format_contract, decision_without_delivery_deadline
        fixture=json.loads((Path(__file__).parent/"fixtures/specialist_en_dec27.json").read_text())
        self.assertTrue(decision_without_delivery_deadline(fixture["goal"]))
        outputs=[{**row,"p":.8,"benefit":.7,"minutes":5,"risk":.2} for row in fixture["outputs"]]
        envelope={"choices":[{"finish_reason":"stop","message":{"content":json.dumps({"candidates":outputs})}}]}
        actions=parse_with_format_contract(envelope,{"markdown":True,"table":True,"decision_only":True,"decision_date":"29 December"})
        self.assertEqual([a.content for a in actions],[row["content"] for row in outputs])
        self.assertIn("Delivery lead time and exact unit costs are unconfirmed",actions[0].caveat)
        self.assertIn("decide by 29 December",actions[0].caveat)
        self.assertNotIn("do not commit before",actions[0].caveat)
        self.assertEqual(actions[1].caveat,outputs[1]["caveat"])


    def test_observed_roman_table_dec27_unknown_feasibility(self):
        from pathlib import Path
        from sarvam import requested_format_contract, unknown_supplier_inputs, unsupported_decision_feasibility, parse_with_format_contract, SarvamError
        fixture=json.loads((Path(__file__).parent/"fixtures/roman_table_dec27.json").read_text())
        goal=fixture["goal"]
        self.assertEqual(requested_format_contract(goal),{"markdown":True,"table":True})
        self.assertTrue(unknown_supplier_inputs(goal))
        self.assertFalse(unsupported_decision_feasibility(fixture["outputs"][0]["content"]))
        self.assertTrue(unsupported_decision_feasibility(fixture["outputs"][1]["content"]))
        self.assertTrue(unsupported_decision_feasibility("| Decision feasible by deadline | Yes | Unknown |"))
        self.assertTrue(unsupported_decision_feasibility("| निर्णय संभव? | हाँ | अपुष्ट |"))
        self.assertFalse(unsupported_decision_feasibility("| Decision feasibility | Unconfirmed | Pending verification |"))
        rows=[{**r,"p":.8-i*.1,"benefit":.7,"minutes":5,"risk":.2} for i,r in enumerate(fixture["outputs"])]
        def envelope(rs):return {"choices":[{"finish_reason":"stop","message":{"content":json.dumps({"candidates":rs},ensure_ascii=False)}}]}
        contract={"markdown":True,"table":True,"decision_only":True,"unknown_decision_inputs":True,"decision_date":"29 December"}
        with self.assertRaises(SarvamError) as caught:
            parse_with_format_contract(envelope(rows),contract)
        self.assertEqual(caught.exception.diagnostics["category"],"feasibility_contract")
        corrected=[rows[0],{**rows[1],"content":rows[1]["content"].replace("| 29 డిసెంబర్ నిర్ణయం సాధ్యమా | అవును | అవును |","| 29 డిసెంబర్ నిర్ణయం సాధ్యమా | నిర్ధారించాలి | నిర్ధారించాలి |")}]
        actions=parse_with_format_contract(envelope(corrected),contract)
        self.assertEqual([a.content for a in actions],[r["content"] for r in corrected])

    def test_observed_roman_retest_requires_actual_supplier_columns(self):
        from pathlib import Path
        from sarvam import supplier_comparison_requested, has_supplier_comparison_table, parse_with_format_contract, SarvamError
        fixture=json.loads((Path(__file__).parent/"fixtures/roman_table_retest_dec27.json").read_text())
        self.assertTrue(supplier_comparison_requested(fixture["goal"]))
        self.assertFalse(supplier_comparison_requested("Make a comparison table for two study plans"))
        rows=[{**r,"p":.8-i*.1,"benefit":.7,"minutes":5,"risk":.2} for i,r in enumerate(fixture["outputs"])]
        self.assertTrue(has_supplier_comparison_table(rows[0]["content"]))
        self.assertFalse(has_supplier_comparison_table(rows[1]["content"]))
        self.assertTrue(has_supplier_comparison_table("Factor | Supplier A | Supplier B\n--- | --- | ---\nQuote | Unknown | Unknown"))
        envelope={"choices":[{"finish_reason":"stop","message":{"content":json.dumps({"candidates":rows},ensure_ascii=False)}}]}
        with self.assertRaises(SarvamError) as caught:
            parse_with_format_contract(envelope,{"markdown":True,"table":True,"supplier_comparison":True,"decision_only":True,"unknown_decision_inputs":True})
        self.assertEqual(caught.exception.diagnostics["category"],"format_contract")

    def test_observed_final_supplier_retest_is_complete_and_unchanged(self):
        from pathlib import Path
        from sarvam import parse_with_format_contract, has_supplier_comparison_table, unsupported_decision_feasibility
        fixture=json.loads((Path(__file__).parent/"fixtures/roman_table_final_dec27.json").read_text())
        rows=[{**r,"p":.8-i*.1,"benefit":.7,"minutes":5,"risk":.2} for i,r in enumerate(fixture["outputs"])]
        for r in rows:
            self.assertTrue(has_supplier_comparison_table(r["content"]))
            self.assertFalse(unsupported_decision_feasibility(r["content"]))
        envelope={"choices":[{"finish_reason":"stop","message":{"content":json.dumps({"candidates":rows},ensure_ascii=False)}}]}
        actions=parse_with_format_contract(envelope,{"markdown":True,"table":True,"supplier_comparison":True,"decision_only":True,"unknown_decision_inputs":True})
        self.assertEqual([a.content for a in actions],[r["content"] for r in rows])
