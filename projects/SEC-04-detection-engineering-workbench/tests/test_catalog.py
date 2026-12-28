import json
from pathlib import Path

import pytest
import yaml

from sec04_workbench.catalog import CatalogError, build_catalog
from sec04_workbench.engine import load_rule, replay

ROOT = Path(__file__).resolve().parents[1]
RULES = ROOT / "rules"


def test_catalogue_validates_all_rules_and_reports_attack_coverage():
    result = build_catalog(RULES)
    assert result["rule_count"] == 3
    assert result["technique_count"] == 3
    assert {item["technique_id"] for item in result["technique_coverage"]} == {
        "T1110", "T1059.001", "T1543.003"
    }
    assert result["quality_policy"]["full_sigma_specification_conformance"] is False


def test_each_catalogued_rule_has_positive_and_negative_replay_evidence():
    events = json.loads((ROOT / "data" / "events.json").read_text())
    expected = {
        "failed-network-logon.yml": (2, {"SYN-AUTH-001", "SYN-AUTH-002"}),
        "powershell_encoded_command.yml": (1, {"SYN-PROC-001"}),
        "windows_service_from_temp.yml": (1, {"SYN-SVC-001"}),
    }
    for filename, (count, expected_ids) in expected.items():
        rule = load_rule((RULES / filename).read_text())
        result = replay(rule, events)
        assert result["match_count"] == count
        assert {item["event_id"] for item in result["matches"]} == expected_ids
        assert result["execution_policy"]["actions_executed"] is False


def test_catalogue_rejects_missing_attack_mapping(tmp_path):
    source = yaml.safe_load((RULES / "failed-network-logon.yml").read_text())
    source["tags"] = ["product.windows"]
    (tmp_path / "missing-attack.yml").write_text(yaml.safe_dump(source))
    with pytest.raises(CatalogError, match="attack.t"):
        build_catalog(tmp_path)


def test_catalogue_rejects_duplicate_rule_ids(tmp_path):
    source = (RULES / "failed-network-logon.yml").read_text()
    (tmp_path / "a.yml").write_text(source)
    (tmp_path / "b.yml").write_text(source.replace("Failed Network Logon from a Test Source", "Duplicate"))
    with pytest.raises(CatalogError, match="Duplicate rule UUID"):
        build_catalog(tmp_path)


def test_catalogue_rejects_missing_false_positive_notes(tmp_path):
    source = yaml.safe_load((RULES / "failed-network-logon.yml").read_text())
    source["falsepositives"] = []
    (tmp_path / "bad.yml").write_text(yaml.safe_dump(source))
    with pytest.raises(CatalogError, match="falsepositives"):
        build_catalog(tmp_path)
