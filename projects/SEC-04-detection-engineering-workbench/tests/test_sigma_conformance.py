from pathlib import Path

from sec04_workbench.sigma_conformance import validate_directory

ROOT = Path(__file__).resolve().parents[1]


def test_official_pysigma_parses_and_converts_all_starter_rules():
    result = validate_directory(ROOT / "rules")
    assert result["rule_count"] == 3
    assert result["conformance_boundary"]["official_pysigma_parser"] is True
    assert result["conformance_boundary"]["target_siem_backend_conversion"] is False
    assert all(item["query_count"] >= 1 for item in result["validated_rules"])
