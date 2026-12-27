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


    def test_wazuh5_and_security_onion_events_correlate_cross_source(self):
        wazuh_path = ROOT / "security-lab/v2.1/adapter/normalize_wazuh5_wcs.py"
        wazuh_spec = importlib.util.spec_from_file_location("wazuh5_cross_source", wazuh_path)
        wazuh_module = importlib.util.module_from_spec(wazuh_spec)
        sys.modules[wazuh_spec.name] = wazuh_module
        wazuh_spec.loader.exec_module(wazuh_module)
        correlate_path = ROOT / "security-lab/v2.1/integration/correlate_events.py"
        correlate_spec = importlib.util.spec_from_file_location("cross_source_correlator", correlate_path)
        correlate_module = importlib.util.module_from_spec(correlate_spec)
        sys.modules[correlate_spec.name] = correlate_module
        correlate_spec.loader.exec_module(correlate_module)
        events = [
            wazuh_module.normalize(self.load("wazuh5_wcs_hit.json")),
            MODULE.normalize(self.load("security_onion3_zeek_hit.json")),
            MODULE.normalize(self.load("security_onion3_suricata_alert_hit.json")),
        ]
        groups = correlate_module.correlate(events, window_seconds=300)
        self.assertEqual(len(groups), 1)
        self.assertEqual(len(groups[0]["events"]), 3)
        self.assertEqual(groups[0]["shared_source_ips"], ["203.0.113.20"])

    def test_rejects_missing_document_provenance(self):
        hit = self.load("security_onion3_zeek_hit.json")
        del hit["_id"]
        with self.assertRaises(MODULE.InputError):
            MODULE.normalize(hit)


if __name__ == "__main__":
    unittest.main()
