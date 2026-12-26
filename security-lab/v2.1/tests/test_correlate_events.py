import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MODULE_PATH = ROOT / "security-lab/v2.1/integration/correlate_events.py"
spec = importlib.util.spec_from_file_location("correlate_events", MODULE_PATH)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class CorrelationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        base = ROOT / "security-lab/v2.1/fixtures"
        adapter_path = ROOT / "security-lab/v2.1/adapter/normalize_event.py"
        network_path = ROOT / "security-lab/v2.1/adapter/normalize_network_event.py"
        def load(name, path):
            spec = importlib.util.spec_from_file_location(name, path)
            loaded = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(loaded)
            return loaded
        cls.endpoint = load("wazuh_norm_for_corr", adapter_path).normalize(
            json.loads((base / "wazuh_alert.json").read_text(encoding="utf-8"))
        )
        network = load("network_norm_for_corr", network_path).normalize
        cls.zeek = network(json.loads((base / "zeek_conn.json").read_text(encoding="utf-8")))
        cls.suricata = network(json.loads((base / "suricata_eve_alert.json").read_text(encoding="utf-8")))

    def test_correlates_shared_source_ip_and_time(self):
        groups = module.correlate([self.endpoint, self.zeek, self.suricata], 300)
        self.assertEqual(sorted(len(group["events"]) for group in groups), [1, 2])
        network_group = next(group for group in groups if len(group["events"]) == 2)
        self.assertEqual(set(network_group["source_event_ids"]), {
            self.zeek["event_id"], self.suricata["event_id"]
        })
        self.assertEqual(network_group["shared_source_ips"], ["192.0.2.21"])

    def test_deterministic_group_ids_independent_of_input_order(self):
        left = module.correlate([self.endpoint, self.zeek, self.suricata], 300)
        right = module.correlate([self.suricata, self.endpoint, self.zeek], 300)
        self.assertEqual(
            [item["correlation_group_id"] for item in left],
            [item["correlation_group_id"] for item in right],
        )


    def test_transitive_chain_cannot_exceed_total_window(self):
        import copy
        first = copy.deepcopy(self.zeek)
        middle = copy.deepcopy(self.zeek)
        last = copy.deepcopy(self.zeek)
        first["event_id"] = "net-a"
        middle["event_id"] = "net-b"
        last["event_id"] = "net-c"
        first["observed_at"] = "2026-12-26T12:00:00Z"
        middle["observed_at"] = "2026-12-26T12:04:00Z"
        last["observed_at"] = "2026-12-26T12:08:00Z"
        groups = module.correlate([first, middle, last], 300)
        self.assertEqual(sorted(len(group["events"]) for group in groups), [1, 2])

    def test_rejects_naive_timestamp(self):
        event = dict(self.endpoint)
        event["observed_at"] = "2026-12-26T12:00:00"
        with self.assertRaises(module.CorrelationError):
            module.correlate([event])

    def test_rejects_negative_window(self):
        with self.assertRaises(module.CorrelationError):
            module.correlate([self.endpoint], -1)


if __name__ == "__main__":
    unittest.main()
