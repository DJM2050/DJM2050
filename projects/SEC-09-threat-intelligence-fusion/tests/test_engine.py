import json
from pathlib import Path

import pytest

from sec09_ti_fusion.engine import IntelligenceError, fuse, normalize_value


ROOT = Path(__file__).resolve().parents[1]
PAYLOAD = json.loads((ROOT / "data" / "intelligence.json").read_text())


def test_sample_fuses_active_indicators_and_matches_observables():
    result = fuse(PAYLOAD)
    assert result["active_indicator_count"] == 3
    assert result["fused_indicator_count"] == 3
    assert result["match_count"] == 3
    assert result["policy"]["automated_blocking"] is False


def test_expired_and_revoked_indicators_are_not_active():
    result = fuse(PAYLOAD)
    ids = {i for match in result["matches"] for i in match["indicator_ids"]}
    assert "TI-SYN-004" not in ids
    assert "TI-SYN-005" not in ids


def test_duplicate_observable_normalization_matches_same_ip():
    assert normalize_value("ip", "198.51.100.88") == normalize_value("ipv4", "198.51.100.88")


def test_invalid_domain_is_rejected():
    with pytest.raises(IntelligenceError, match="Invalid domain"):
        normalize_value("domain", "not a domain!")


def test_invalid_confidence_is_rejected():
    payload = json.loads(json.dumps(PAYLOAD))
    payload["indicators"][0]["confidence"] = 101
    with pytest.raises(IntelligenceError, match="confidence"):
        fuse(payload)


def test_naive_as_of_is_rejected():
    payload = {**PAYLOAD, "as_of":"2026-12-26T13:00:00"}
    with pytest.raises(IntelligenceError, match="timezone"):
        fuse(payload)
