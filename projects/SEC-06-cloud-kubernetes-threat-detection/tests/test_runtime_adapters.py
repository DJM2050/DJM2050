import json
from pathlib import Path

import pytest

from sec06_cloud_scan.engine import EventError, analyze
from sec06_cloud_scan.runtime_adapters import (
    RuntimeAdapterError,
    normalize_falco_event,
    normalize_tetragon_event,
)

ROOT = Path(__file__).resolve().parents[1]


def test_falco_json_maps_priority_and_container_process_fields():
    raw = json.loads((ROOT / "data" / "falco_alert.json").read_text())
    event = normalize_falco_event(raw)
    assert event["source"] == "falco_runtime"
    assert event["attributes"]["severity"] == "warning" or event["attributes"]["severity"] == "medium"
    assert event["attributes"]["process_name"] == "sh"
    assert event["attributes"]["parent_process"] == "runc"
    result = analyze([event])
    assert result["detection_count"] == 1
    assert result["detections"][0]["rule_id"] == "RUNTIME-001"


def test_tetragon_process_exec_maps_identity_and_kubernetes_context():
    raw = json.loads((ROOT / "data" / "tetragon_process_exec.json").read_text())
    event = normalize_tetragon_event(raw)
    assert event["event_id"] == "tetragon:synthetic-exec-001"
    assert event["identity"] == "uid:0"
    assert event["resource"] == "apps/demo-web"
    result = analyze([event])
    assert result["detection_count"] == 1
    assert result["detections"][0]["rule_id"] == "RUNTIME-002"


def test_rejects_missing_falco_output_fields_and_unknown_priority():
    raw = json.loads((ROOT / "data" / "falco_alert.json").read_text())
    broken = {**raw, "output_fields": None}
    with pytest.raises(RuntimeAdapterError, match="output_fields"):
        normalize_falco_event(broken)
    broken = {**raw, "priority": "UNKNOWN"}
    with pytest.raises(RuntimeAdapterError, match="priority"):
        normalize_falco_event(broken)


def test_rejects_tetragon_non_exec_and_invalid_pid():
    raw = json.loads((ROOT / "data" / "tetragon_process_exec.json").read_text())
    with pytest.raises(RuntimeAdapterError, match="process_exec"):
        normalize_tetragon_event({"process_exit": raw["process_exec"]})
    broken = json.loads(json.dumps(raw))
    broken["process_exec"]["process"]["pid"] = 0
    with pytest.raises(RuntimeAdapterError, match="pid"):
        normalize_tetragon_event(broken)


def test_runtime_normalized_events_are_accepted_by_common_event_validator():
    falco = json.loads((ROOT / "data" / "falco_alert.json").read_text())
    tetragon = json.loads((ROOT / "data" / "tetragon_process_exec.json").read_text())
    result = analyze([normalize_falco_event(falco), normalize_tetragon_event(tetragon)])
    assert result["events_examined"] == 2
    assert result["policy"]["response_actions_executed"] is False
