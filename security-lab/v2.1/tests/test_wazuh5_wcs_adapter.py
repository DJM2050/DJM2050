import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MODULE_PATH = ROOT / "security-lab/v2.1/adapter/normalize_wazuh5_wcs.py"
SPEC = importlib.util.spec_from_file_location("wazuh5_wcs_adapter", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


class Wazuh5WCSAdapterTests(unittest.TestCase):
    def test_normalizes_wcs_document_and_preserves_source_provenance(self):
        import json
        hit = json.loads((ROOT / "security-lab/v2.1/fixtures/wazuh5_wcs_hit.json").read_text())
        event = MODULE.normalize(hit)
        self.assertEqual(event["event_id"], "wazuh5:bari-synthetic-event-0001")
        self.assertEqual(event["event_type"], "network.dns-query")
        self.assertEqual(event["severity"], "low")
        self.assertEqual(event["provenance"]["source_index"], hit["_index"])
        self.assertEqual(event["provenance"]["source_document_id"], hit["_id"])
        self.assertIn({"type": "domain", "value": "updates.example.test"}, event["entities"])
        self.assertNotIn("event.original", event["attributes"])

    def test_uses_document_id_when_wazuh_event_id_is_absent(self):
        hit = {"_id": "doc-1", "_index": "wazuh-events-v5-network-activity",
               "_source": {"@timestamp": "2026-12-27T04:00:00Z"}}
        self.assertEqual(MODULE.normalize(hit)["event_id"], "wazuh5:doc-1")

    def test_rejects_missing_index_or_document_id(self):
        base = {"_id": "doc-1", "_index": "wazuh-events-v5-test",
                "_source": {"@timestamp": "2026-12-27T04:00:00Z"}}
        for hit in ({**base, "_index": None}, {**base, "_id": None}):
            with self.subTest(hit=hit), self.assertRaises(MODULE.InputError):
                MODULE.normalize(hit)

    def test_rejects_naive_timestamp_and_out_of_range_severity(self):
        hit = {"_id": "doc-1", "_index": "wazuh-events-v5-test",
               "_source": {"@timestamp": "2026-12-27T04:00:00",
                           "event": {"severity": 101}}}
        with self.assertRaises(MODULE.InputError):
            MODULE.normalize(hit)
        hit["_source"]["@timestamp"] = "2026-12-27T04:00:00Z"
        with self.assertRaises(MODULE.InputError):
            MODULE.normalize(hit)

    def test_rejects_invalid_category_shape(self):
        hit = {"_id": "doc-1", "_index": "wazuh-events-v5-test",
               "_source": {"@timestamp": "2026-12-27T04:00:00Z",
                           "event": {"category": {"unexpected": "object"}}}}
        with self.assertRaises(MODULE.InputError):
            MODULE.normalize(hit)


if __name__ == "__main__":
    unittest.main()
