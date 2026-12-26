import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "security-lab/v2.1/integration/audit_ledger.py"
spec = importlib.util.spec_from_file_location("audit_ledger", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class AuditLedgerTests(unittest.TestCase):
    def sample(self, event_id):
        return {
            "event_type": "analyst_decision",
            "case_id": "case-lab-001",
            "analyst_id": "analyst-007",
            "decision": "approved_for_case_promotion",
            "reason": "Synthetic evidence reviewed",
            "source_event_ids": [event_id],
            "workflow_version": "bari.shuffle.approval-gate/v1",
            "occurred_at": "2026-12-26T12:00:00Z",
        }

    def test_appends_and_verifies_chain(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "audit.jsonl"
            module.append_record(path, self.sample("wazuh:001"))
            module.append_record(path, self.sample("suricata:002"))
            result = module.verify_ledger(path)
            self.assertTrue(result["valid"])
            self.assertEqual(result["records"], 2)

    def test_detects_record_tampering(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "audit.jsonl"
            module.append_record(path, self.sample("wazuh:001"))
            record = json.loads(path.read_text(encoding="utf-8"))
            record["reason"] = "tampered"
            path.write_text(json.dumps(record) + "\n", encoding="utf-8")
            with self.assertRaises(module.AuditError):
                module.verify_ledger(path)

    def test_rejects_missing_approval_provenance(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(module.AuditError):
                module.append_record(Path(temp) / "audit.jsonl", {"case_id": "case-1"})


if __name__ == "__main__":
    unittest.main()
