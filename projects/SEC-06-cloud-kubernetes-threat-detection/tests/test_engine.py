import json
from pathlib import Path

import pytest

from sec06_cloud_scan.engine import EventError, analyze


ROOT = Path(__file__).resolve().parents[1]
EVENTS = json.loads((ROOT / "data" / "events.json").read_text())


def test_sample_detects_expected_cloud_and_kubernetes_conditions():
    result = analyze(EVENTS)
    assert result["events_examined"] == 5
    assert result["detection_count"] == 4
    assert result["severity_summary"]["critical"] == 2
    assert result["severity_summary"]["high"] == 2
    assert result["policy"]["response_actions_executed"] is False


def test_private_storage_bucket_is_not_flagged():
    result = analyze([EVENTS[-1]])
    assert result["detection_count"] == 0


def test_duplicate_event_ids_are_rejected():
    with pytest.raises(EventError, match="unique"):
        analyze([EVENTS[0], EVENTS[0]])


def test_naive_timestamps_are_rejected():
    event = {**EVENTS[0], "timestamp": "2026-12-26T11:00:00"}
    with pytest.raises(EventError, match="timezone"):
        analyze([event])


def test_unknown_telemetry_source_is_rejected():
    event = {**EVENTS[0], "source": "unknown"}
    with pytest.raises(EventError, match="unsupported source"):
        analyze([event])
