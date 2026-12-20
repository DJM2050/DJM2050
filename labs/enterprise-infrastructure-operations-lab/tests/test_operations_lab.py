import json
import unittest
from pathlib import Path
from src.operations_lab import run_scenario

ROOT = Path(__file__).resolve().parents[1]
SCENARIO = json.loads((ROOT / "examples/scenario.json").read_text(encoding="utf-8"))

class OperationsLabTests(unittest.TestCase):
    def test_end_to_end_flags_degraded_service_for_review(self):
        result = run_scenario(SCENARIO)
        self.assertEqual(result["overall_status"], "REVIEW_REQUIRED")
        self.assertEqual(result["stages"]["cmdb"]["item_count"], 3)
        self.assertEqual(result["stages"]["telemetry"]["degraded_count"], 1)
        self.assertTrue(result["stages"]["itsm_ticket"]["accepted"])
        self.assertEqual(result["stages"]["itsm_ticket"]["final_state"], "Resolved")
        self.assertEqual(result["stages"]["investment_governance"]["ready_count"], 0)

    def test_event_service_must_exist_in_cmdb(self):
        scenario = json.loads(json.dumps(SCENARIO))
        scenario["events"]["events"][0]["service_id"] = "unknown-service"
        result = run_scenario(scenario)
        self.assertFalse(result["stages"]["cross_system_linkage"]["event_services_in_cmdb"])
        self.assertIn("unknown-service", result["stages"]["cross_system_linkage"]["unknown_event_services"])

    def test_telemetry_device_must_exist_in_cmdb(self):
        scenario = json.loads(json.dumps(SCENARIO))
        scenario["telemetry"]["samples"][0]["device_id"] = "unregistered-device"
        result = run_scenario(scenario)
        self.assertFalse(result["stages"]["cross_system_linkage"]["telemetry_devices_in_cmdb"])

    def test_cmdb_rejects_dangling_dependencies(self):
        scenario = json.loads(json.dumps(SCENARIO))
        scenario["cmdb"]["dependencies"].append({"from": "branch-wan", "to": "missing-ci"})
        result = run_scenario(scenario)
        self.assertFalse(result["stages"]["cmdb"]["valid"])
        self.assertEqual(result["overall_status"], "REVIEW_REQUIRED")

    def test_governance_hold_is_not_overridden_by_ticket_resolution(self):
        result = run_scenario(SCENARIO)
        self.assertEqual(result["stages"]["itsm_ticket"]["final_state"], "Resolved")
        self.assertEqual(result["stages"]["investment_governance"]["results"][0]["decision"], "HOLD")
        self.assertEqual(result["overall_status"], "REVIEW_REQUIRED")

    def test_lab_declares_synthetic_evidence_boundary(self):
        result = run_scenario(SCENARIO)
        self.assertEqual(result["evidence_class"], "synthetic_reference_lab")
        self.assertIn("does not connect", result["decision_boundary"])

if __name__ == "__main__":
    unittest.main()
