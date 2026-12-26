import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
WORKFLOW = ROOT / "security-lab/v2.1/workflows/shuffle_approval_gate.json"


class ShuffleWorkflowContractTests(unittest.TestCase):
    def test_workflow_requires_approval_and_denies_actions(self):
        spec = json.loads(WORKFLOW.read_text(encoding="utf-8"))
        self.assertEqual(spec["workflow_contract"], "bari.shuffle.approval-gate/v1")
        self.assertEqual(spec["trigger"]["type"], "webhook")
        self.assertEqual(spec["trigger"]["authentication"], "required_header_secret_reference")
        approval = next(step for step in spec["steps"] if step["id"] == "analyst_approval")
        response = next(step for step in spec["steps"] if step["id"] == "response_action_boundary")
        self.assertTrue(approval["required"])
        self.assertIn("User Input", approval["platform_binding"])
        self.assertEqual(approval["timeout_behavior"], "deny")
        self.assertEqual(response["allowed_actions"], [])
        self.assertFalse(response["automatic_execution"])

    def test_audit_failure_fails_workflow(self):
        spec = json.loads(WORKFLOW.read_text(encoding="utf-8"))
        audit = next(step for step in spec["steps"] if step["id"] == "audit_result")
        self.assertEqual(audit["on_failure"], "mark_workflow_failed")


if __name__ == "__main__":
    unittest.main()
