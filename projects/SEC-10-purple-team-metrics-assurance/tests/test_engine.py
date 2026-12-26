import json
from pathlib import Path

import pytest

from sec10_assurance.engine import AssuranceError, build_report


ROOT = Path(__file__).resolve().parents[1]
PAYLOAD = json.loads((ROOT / "data" / "assurance-input.json").read_text())


def test_metrics_are_calculated_from_declared_synthetic_evidence():
    result = build_report(PAYLOAD)
    metrics = result["metrics"]
    assert metrics["validation_tests"] == 5
    assert metrics["validation_pass_rate"] == 0.6
    assert metrics["false_positives"] == 1
    assert metrics["false_negatives"] == 1
    assert metrics["technique_coverage"] == 0.8
    assert metrics["mean_time_to_remediate_hours"] == 5.0
    assert metrics["sla_breach_count"] == 1
    assert result["evidence_policy"]["production_assurance_claim"] is False


def test_technique_not_in_catalog_is_rejected():
    payload = json.loads(json.dumps(PAYLOAD))
    payload["evaluations"][0]["technique_id"] = "T9999"
    with pytest.raises(AssuranceError, match="not in technique_catalog"):
        build_report(payload)


def test_non_boolean_detection_values_are_rejected():
    payload = json.loads(json.dumps(PAYLOAD))
    payload["evaluations"][0]["observed_detection"] = "true"
    with pytest.raises(AssuranceError, match="must be boolean"):
        build_report(payload)


def test_duplicate_finding_ids_are_rejected():
    payload = json.loads(json.dumps(PAYLOAD))
    payload["findings"].append(payload["findings"][0])
    with pytest.raises(AssuranceError, match="unique"):
        build_report(payload)


def test_naive_as_of_time_is_rejected():
    payload = {**PAYLOAD, "as_of":"2026-12-26T14:00:00"}
    with pytest.raises(AssuranceError, match="timezone"):
        build_report(payload)
