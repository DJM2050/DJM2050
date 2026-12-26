import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MODULE_PATH = ROOT / "security-lab/v2.1/integration/case_bridge.py"
spec = importlib.util.spec_from_file_location("case_bridge", MODULE_PATH)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class CaseBridgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixtures = ROOT / "security-lab/v2.1/fixtures"
        cls.wazuh = module.validate_event(
            __import__("runpy").run_path(str(ROOT / "security-lab/v2.1/adapter/normalize_event.py"))["normalize"](
                json.loads((fixtures / "wazuh_alert.json").read_text(encoding="utf-8"))
            )
        )

    def test_case_payload_has_provenance_and_approval_gate(self):
        group = {
            "correlation_group_id": "corr-0123456789abcdef",
            "correlation_key": "singleton:" + self.wazuh["event_id"],
            "window_seconds": 300,
            "shared_source_ips": [],
            "events": [self.wazuh],
        }
        draft = module.build_group_case(group)
        payload = draft["thehive_case_payload"]
        alert = draft["thehive_alert_payload"]
        self.assertEqual(alert["type"], "bari-correlated-detection")
        self.assertEqual(alert["sourceRef"], draft["correlation_group_id"])
        self.assertEqual(alert["severity"], 3)
        self.assertTrue(alert["observables"])
        self.assertIn("Analyst review is required", alert["description"])
        self.assertEqual(payload["severity"], 3)
        self.assertNotIn("customFields", payload)
        self.assertNotIn("status", payload)
        self.assertTrue(all(item["tlp"] == 2 for item in draft["observables"]))
        self.assertIn(self.wazuh["event_id"], payload["description"])
        self.assertTrue(draft["approval_required"])
        self.assertFalse(draft["response_actions_enabled"])
        self.assertTrue(draft["case_key"].startswith("bari-"))

    def test_observables_are_deduplicated(self):
        entities = [
            {"type": "ip", "value": "198.51.100.10"},
            {"type": "ip", "value": "198.51.100.10"},
            {"type": "host", "name": "lab-host"},
        ]
        observables = module.observable_list(entities)
        self.assertEqual(len(observables), 2)
        self.assertTrue(any(item["dataType"] == "other" and item["data"] == "lab-host" for item in observables))

    def test_replay_is_idempotent(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            state = root / "state.sqlite3"
            output = root / "cases.jsonl"
            first = module.process([self.wazuh], state, output)
            second = module.process([self.wazuh], state, output)
            self.assertEqual(first, (1, 0))
            self.assertEqual(second, (0, 1))
            self.assertEqual(len(output.read_text(encoding="utf-8").splitlines()), 1)


    def test_group_case_preserves_all_events_and_highest_severity(self):
        second = json.loads(json.dumps(self.wazuh))
        second["event_id"] = "suricata:synthetic-9001"
        second["severity"] = "critical"
        second["source"] = {"product": "suricata", "instance": "lab-sensor"}
        second["provenance"]["source_event_id"] = "synthetic-9001"
        group = {
            "correlation_group_id": "corr-0123456789abcdef",
            "correlation_key": "source-ip:198.51.100.25",
            "window_seconds": 300,
            "shared_source_ips": ["198.51.100.25"],
            "events": [self.wazuh, second],
        }
        draft = module.build_group_case(group)
        self.assertEqual(draft["thehive_case_payload"]["severity"], 4)
        self.assertEqual(len(draft["source_event_ids"]), 2)
        self.assertIn("suricata:synthetic-9001", draft["thehive_case_payload"]["description"])
        self.assertTrue(draft["approval_required"])
        self.assertFalse(draft["response_actions_enabled"])

    def test_group_processing_is_idempotent_and_detects_reassignment(self):
        second = json.loads(json.dumps(self.wazuh))
        second["event_id"] = "suricata:synthetic-9002"
        second["source"] = {"product": "suricata", "instance": "lab-sensor"}
        second["provenance"]["source_event_id"] = "synthetic-9002"
        group = {
            "correlation_group_id": "corr-1123456789abcdef",
            "correlation_key": "source-ip:198.51.100.25",
            "window_seconds": 300,
            "shared_source_ips": ["198.51.100.25"],
            "events": [self.wazuh, second],
        }
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            state, output = root / "state.sqlite3", root / "cases.jsonl"
            self.assertEqual(module.process_groups([group], state, output), (1, 0))
            self.assertEqual(module.process_groups([group], state, output), (0, 1))
            changed_group = dict(group)
            changed_group["correlation_group_id"] = "corr-2123456789abcdef"
            with self.assertRaises(module.ContractError):
                module.process_groups([changed_group], state, output)

    def test_rejects_wrong_schema(self):
        event = dict(self.wazuh)
        event["schema_version"] = "security-event/v9"
        with self.assertRaises(module.ContractError):
            module.build_case(event)

    def test_rejects_same_id_with_changed_content(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            state = root / "state.sqlite3"
            output = root / "cases.jsonl"
            module.process([self.wazuh], state, output)
            changed = json.loads(json.dumps(self.wazuh))
            changed["attributes"]["description"] = "altered content under same source ID"
            with self.assertRaises(module.ContractError):
                module.process([changed], state, output)


if __name__ == "__main__":
    unittest.main()
