import copy
import json
from pathlib import Path

import pytest

from sec09_ti_fusion.engine import IntelligenceError, fuse, normalize_value
from sec09_ti_fusion.stix21 import StixError, export_stix_bundle, import_stix_bundle

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = json.loads((ROOT / "data" / "stix_bundle.json").read_text())


def test_import_stix_bundle_preserves_provenance_and_supported_indicators():
    result = import_stix_bundle(BUNDLE)
    assert result["objects_imported"] == 3
    assert len(result["objects_skipped"]) == 1
    assert result["identities_resolved"] == 1
    assert result["indicators"][0]["source"] == "BARI Synthetic Intelligence Feed"
    assert result["indicators"][0]["external_references"][0]["external_id"] == "SYN-IOC-001"
    assert result["indicators"][1]["type"] == "domain"


def test_stix_imported_indicators_flow_into_existing_fusion_engine():
    imported = import_stix_bundle(BUNDLE)
    payload = {
        "as_of": "2026-12-28T12:00:00Z",
        "indicators": imported["indicators"],
        "observables": [
            {"observable_id": "obs-1", "type": "ipv4", "value": "198.51.100.44"},
            {"observable_id": "obs-2", "type": "domain", "value": "updates.example.test"},
        ],
    }
    result = fuse(payload)
    assert result["active_indicator_count"] == 2
    assert result["match_count"] == 2


def test_export_import_round_trip_keeps_indicator_ids_and_patterns():
    imported = import_stix_bundle(BUNDLE)
    exported = export_stix_bundle(imported["indicators"])
    reimported = import_stix_bundle(exported)
    assert reimported["objects_imported"] == 3
    assert reimported["identities_resolved"] == 1
    assert reimported["indicators"][0]["source_identity_id"] == "identity--5e7b5c5a-21e1-4e70-8f72-0d10d49a3d11"
    assert {x["value"] for x in reimported["indicators"]} == {
        "198.51.100.44", "updates.example.test", "203.0.113.77"
    }


def test_rejects_unsupported_pattern_language_and_complex_expression():
    broken = copy.deepcopy(BUNDLE)
    broken["objects"][1]["pattern_type"] = "yara"
    with pytest.raises(StixError, match="pattern_type"):
        import_stix_bundle(broken)
    broken = copy.deepcopy(BUNDLE)
    broken["objects"][1]["pattern"] = "[ipv4-addr:value = '198.51.100.44' OR domain-name:value = 'x.test']"
    with pytest.raises(StixError, match="unsupported STIX pattern"):
        import_stix_bundle(broken)


def test_rejects_invalid_stix_id_and_time_window():
    broken = copy.deepcopy(BUNDLE)
    broken["id"] = "bundle-not-a-uuid"
    with pytest.raises(StixError, match="invalid STIX bundle id"):
        import_stix_bundle(broken)
    broken = copy.deepcopy(BUNDLE)
    broken["objects"][1]["valid_until"] = "2026-12-26T00:00:00Z"
    with pytest.raises(StixError, match="valid_until"):
        import_stix_bundle(broken)


def test_url_normalization_is_restricted_to_http_and_https():
    assert normalize_value("url", "HTTPS://Example.COM/path") == "https://example.com/path"
    with pytest.raises(IntelligenceError, match="URL"):
        normalize_value("url", "javascript:alert(1)")


def test_fusion_output_retains_stix_external_reference_provenance():
    imported = import_stix_bundle(BUNDLE)
    payload = {
        "as_of": "2026-12-28T12:00:00Z",
        "indicators": imported["indicators"],
        "observables": [{"type": "ipv4", "value": "198.51.100.44"}],
    }
    result = fuse(payload)
    assert result["matches"][0]["external_references"][0]["external_id"] == "SYN-IOC-001"


def test_rejects_invalid_identity_version_and_created_by_reference():
    broken = copy.deepcopy(BUNDLE)
    broken["objects"][0]["spec_version"] = "2.0"
    with pytest.raises(StixError, match="identity spec_version"):
        import_stix_bundle(broken)
    broken = copy.deepcopy(BUNDLE)
    broken["objects"][1]["created_by_ref"] = broken["objects"][1]["id"]
    with pytest.raises(StixError, match="invalid STIX identity id"):
        import_stix_bundle(broken)
