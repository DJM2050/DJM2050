import json
from pathlib import Path

import pytest

from sec08_ndr.engine import NetworkEventError, analyze


ROOT = Path(__file__).resolve().parents[1]
EVENTS = json.loads((ROOT / "data" / "events.json").read_text())


def test_sample_normalizes_zeek_and_suricata_and_correlates():
    result = analyze(EVENTS)
    assert result["events_examined"] == 5
    assert result["detection_count"] == 2
    assert {item["rule_id"] for item in result["detections"]} == {"NDR-001", "NDR-002"}
    assert result["policy"]["response_actions_executed"] is False


def test_invalid_ip_is_rejected():
    event = {**EVENTS[0], "id.orig_h": "999.999.999.999"}
    with pytest.raises(NetworkEventError, match="valid IP"):
        analyze([event])


def test_naive_timestamp_is_rejected():
    event = {**EVENTS[0], "timestamp": "2026-12-26T12:00:00"}
    with pytest.raises(NetworkEventError, match="timezone"):
        analyze([event])


def test_duplicate_event_ids_are_rejected():
    with pytest.raises(NetworkEventError, match="unique"):
        analyze([EVENTS[0], EVENTS[0]])


def test_invalid_suricata_severity_is_rejected():
    event = {**EVENTS[3], "alert": {"signature":"bad","severity":9}}
    with pytest.raises(NetworkEventError, match="severity"):
        analyze([event])
