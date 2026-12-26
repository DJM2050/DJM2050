import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ADAPTER = ROOT / "security-lab/v2.1/adapter/normalize_network_event.py"
spec = importlib.util.spec_from_file_location("normalize_network_event", ADAPTER)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class NetworkNormalizerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        base = ROOT / "security-lab/v2.1/fixtures"
        cls.zeek = json.loads((base / "zeek_conn.json").read_text(encoding="utf-8"))
        cls.suricata = json.loads((base / "suricata_eve_alert.json").read_text(encoding="utf-8"))

    def test_zeek_connection_maps_as_informational(self):
        event = module.normalize(self.zeek)
        self.assertEqual(event["source"]["product"], "zeek")
        self.assertEqual(event["event_type"], "network.connection")
        self.assertEqual(event["severity"], "informational")
        self.assertEqual(event["provenance"]["source_event_id"], "C-labZeek001")
        self.assertEqual(len(event["entities"]), 2)

    def test_suricata_alert_maps_signature_and_severity(self):
        event = module.normalize(self.suricata)
        self.assertEqual(event["source"]["product"], "suricata")
        self.assertEqual(event["event_type"], "network.security_alert")
        self.assertEqual(event["severity"], "high")
        self.assertEqual(event["attributes"]["signature_id"], "9001001")

    def test_rejects_unsupported_suricata_event_type(self):
        record = dict(self.suricata)
        record["event_type"] = "dns"
        with self.assertRaises(module.InputError):
            module.normalize(record)

    def test_rejects_naive_timestamp(self):
        record = dict(self.suricata)
        record["timestamp"] = "2026-12-26T12:00:00"
        with self.assertRaises(module.InputError):
            module.normalize(record)


if __name__ == "__main__":
    unittest.main()
