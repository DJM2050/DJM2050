import copy
import json
from pathlib import Path

import pytest

from sec11_endpoint.triage import SnapshotError, triage, validate_snapshot

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = json.loads((ROOT / "data" / "endpoint_snapshot.json").read_text())


def test_synthetic_snapshot_generates_expected_findings_and_hash_manifest():
    result = triage(SNAPSHOT)
    assert result["finding_count"] == 4
    assert {item["rule_id"] for item in result["findings"]} == {
        "EP-PROC-001", "EP-PROC-002", "EP-SVC-001", "EP-AUTORUN-001"
    }
    assert len(result["snapshot_sha256"]) == 64
    assert len(result["evidence_manifest"]) == 8
    assert all(len(item["sha256"]) == 64 for item in result["evidence_manifest"])
    assert result["execution_policy"]["remote_collection"] is False
    assert result["execution_policy"]["commands_executed"] is False


def test_snapshot_hash_and_finding_ids_are_deterministic():
    first = triage(SNAPSHOT)
    second = triage(copy.deepcopy(SNAPSHOT))
    assert first["snapshot_sha256"] == second["snapshot_sha256"]
    assert [x["finding_id"] for x in first["findings"]] == [x["finding_id"] for x in second["findings"]]


def test_rejects_timezone_naive_collection_time():
    broken = copy.deepcopy(SNAPSHOT)
    broken["collected_at"] = "2026-12-28T10:00:00"
    with pytest.raises(SnapshotError, match="timezone"):
        validate_snapshot(broken)


def test_rejects_duplicate_evidence_record_ids():
    broken = copy.deepcopy(SNAPSHOT)
    broken["processes"][1]["record_id"] = broken["processes"][0]["record_id"]
    with pytest.raises(SnapshotError, match="duplicate record_id"):
        validate_snapshot(broken)


def test_record_ids_must_be_unique_across_evidence_categories():
    broken = copy.deepcopy(SNAPSHOT)
    broken["services"][0]["record_id"] = broken["processes"][0]["record_id"]
    with pytest.raises(SnapshotError, match="unique across all evidence"):
        validate_snapshot(broken)


def test_rejects_invalid_network_address_and_port():
    broken = copy.deepcopy(SNAPSHOT)
    broken["network_connections"][0]["remote_ip"] = "not-an-ip"
    with pytest.raises(SnapshotError, match="remote IP"):
        validate_snapshot(broken)
    broken = copy.deepcopy(SNAPSHOT)
    broken["network_connections"][0]["remote_port"] = 70000
    with pytest.raises(SnapshotError, match="remote_port"):
        validate_snapshot(broken)


def test_rejects_invalid_hash_and_signer_status():
    broken = copy.deepcopy(SNAPSHOT)
    broken["processes"][0]["sha256"] = "not-a-hash"
    with pytest.raises(SnapshotError, match="SHA-256"):
        validate_snapshot(broken)
    broken = copy.deepcopy(SNAPSHOT)
    broken["autoruns"][0]["signer_status"] = "maybe"
    with pytest.raises(SnapshotError, match="signer_status"):
        validate_snapshot(broken)
