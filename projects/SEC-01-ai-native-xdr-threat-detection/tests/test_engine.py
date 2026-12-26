from __future__ import annotations

import json
import tempfile
from dataclasses import replace
from datetime import timedelta
import unittest
from pathlib import Path

from sec01_xdr.engine import SecurityEvent, correlate, detect, load_jsonl
from sec01_xdr.ledger import append_record, verify_ledger


SAMPLE = Path(__file__).parents[1] / "data" / "sample-events.jsonl"


class DetectionTests(unittest.TestCase):
    def test_sample_generates_three_explainable_findings(self) -> None:
        events = load_jsonl(SAMPLE.read_text(encoding="utf-8"))
        findings = detect(events)
        self.assertEqual(3, len(findings))
        self.assertEqual(
            {"SEC01-IAM-001", "SEC01-ENDPOINT-001", "SEC01-DATA-001"},
            {finding.rule_id for finding in findings},
        )
        self.assertTrue(all(finding.event_ids and finding.rationale for finding in findings))

    def test_correlation_groups_actor_findings(self) -> None:
        events = load_jsonl(SAMPLE.read_text(encoding="utf-8"))
        incidents = correlate(detect(events))
        self.assertEqual(1, len(incidents))
        self.assertEqual("svc-web-portal", incidents[0]["actor"])
        self.assertEqual(3, incidents[0]["finding_count"])

    def test_correlation_splits_findings_outside_time_window(self) -> None:
        events = load_jsonl(SAMPLE.read_text(encoding="utf-8"))
        findings = detect(events)
        distant = replace(
            findings[-1],
            event_timestamps=tuple(
                (events[-1].timestamp + timedelta(hours=2)).isoformat()
                for _ in findings[-1].event_timestamps
            ),
        )
        incidents = correlate([findings[0], distant], window_minutes=30)
        self.assertEqual(2, len(incidents))

    def test_timezone_is_required(self) -> None:
        raw = {
            "event_id": "x", "timestamp": "2026-12-26T08:00:00",
            "source": "test", "event_type": "process", "actor": "a",
            "asset": "h", "action": "start", "outcome": "success",
        }
        with self.assertRaises(ValueError):
            SecurityEvent.from_mapping(raw)

    def test_ledger_detects_tampering(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "ledger.jsonl"
            append_record(path, {"finding": "test"})
            self.assertTrue(verify_ledger(path)["valid"])
            record = json.loads(path.read_text(encoding="utf-8"))
            record["payload"]["finding"] = "altered"
            path.write_text(json.dumps(record) + "\n", encoding="utf-8")
            self.assertFalse(verify_ledger(path)["valid"])


if __name__ == "__main__":
    unittest.main()
