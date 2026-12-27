import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MODULE_PATH = ROOT / "security-lab/v2.1/adapter/normalize_security_onion3.py"
SPEC = importlib.util.spec_from_file_location("security_onion3_adapter", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


class SecurityOnion3AdapterTests(unittest.TestCase):
    def load(self, name):
        return json.loads((ROOT / "security-lab/v2.1/fixtures" / name).read_text())

    def test_normalizes_zeek_conn_using_security_onion_fields(self):
        event = MODULE.normalize(self.load("security_onion3_zeek_hit.json"))
        self.assertEqual(event["event_id"], "security-onion:Csynthetic123")
        self.assertEqual(event["event_type"], "network.zeek-conn")
        self.assertEqual(event["severity"], "informational")
        self.assertEqual(event["provenance"]["source_document_id"], "bari-so-zeek-0001")
        self.assertIn({"type": "ip", "value": "203.0.113.20", "role": "source", "port": 49152}, event["entities"])

    def test_normalizes_suricata_nids_alert_and_rule_severity(self):
        event = MODULE.normalize(self.load("security_onion3_suricata_alert_hit.json"))
        self.assertEqual(event["event_type"], "network.suricata-alert")
        self.assertEqual(event["severity"], "medium")
        self.assertEqual(event["attributes"]["rule_name"], "Synthetic test signature")

    def test_rejects_unsupported_event_dataset(self):
        hit = self.load("security_onion3_zeek_hit.json")
        hit["_source"]["event"]["module"] = "unknown"
        with self.assertRaises(MODULE.InputError):
            MODULE.normalize(hit)

    def test_rejects_missing_timestamp_and_missing_entities(self):
        hit = self.load("security_onion3_zeek_hit.json")
        del hit["_source"]["@timestamp"]
        with self.assertRaises(MODULE.InputError):
            MODULE.normalize(hit)
        hit = self.load("security_onion3_zeek_hit.json")
        del hit["_source"]["source"]
        del hit["_source"]["destination"]
        del hit["_source"]["observer"]
        with self.assertRaises(MODULE.InputError):
            MODULE.normalize(hit)

    def test_rejects_missing_document_provenance(self):
        hit = self.load("security_onion3_zeek_hit.json")
        del hit["_id"]
        with self.assertRaises(MODULE.InputError):
            MODULE.normalize(hit)


if __name__ == "__main__":
    unittest.main()
