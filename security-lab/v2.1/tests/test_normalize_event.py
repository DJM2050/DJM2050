import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ADAPTER = ROOT / "security-lab/v2.1/adapter/normalize_event.py"
FIXTURE = ROOT / "security-lab/v2.1/fixtures/wazuh_alert.json"

spec = importlib.util.spec_from_file_location("normalize_event", ADAPTER)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class NormalizeEventTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.alert = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def test_maps_required_contract_fields(self):
        event = module.normalize(self.alert)
        self.assertEqual(event["schema_version"], "security-event/v1")
        self.assertEqual(event["event_id"], "wazuh:1766750400.12345")
        self.assertEqual(event["source"]["product"], "wazuh")
        self.assertEqual(event["severity"], "high")
        self.assertEqual(event["provenance"]["mapping_version"], "2.1.0")

    def test_preserves_attack_technique_and_source_ip(self):
        event = module.normalize(self.alert)
        self.assertIn("T1110", event["attributes"]["technique_ids"])
        self.assertTrue(any(entity.get("value") == "198.51.100.25" for entity in event["entities"]))

    def test_rejects_missing_source_event_id(self):
        alert = dict(self.alert)
        alert.pop("id")
        with self.assertRaises(module.InputError):
            module.normalize(alert)

    def test_rejects_timestamp_without_timezone(self):
        alert = dict(self.alert)
        alert["timestamp"] = "2026-12-26T12:00:00"
        with self.assertRaises(module.InputError):
            module.normalize(alert)

    def test_rejects_out_of_range_rule_level(self):
        alert = json.loads(json.dumps(self.alert))
        alert["rule"]["level"] = 99
        with self.assertRaises(module.InputError):
            module.normalize(alert)


if __name__ == "__main__":
    unittest.main()
