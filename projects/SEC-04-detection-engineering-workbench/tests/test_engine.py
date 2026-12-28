from pathlib import Path
import json

import pytest

from sec04_workbench.engine import RuleError, load_rule, match_event, replay


ROOT = Path(__file__).resolve().parents[1]
RULE = (ROOT / "rules" / "failed-network-logon.yml").read_text(encoding="utf-8")


def test_sample_rule_matches_only_expected_records():
    rule = load_rule(RULE)
    events = json.loads((ROOT / "data" / "events.json").read_text())
    result = replay(rule, events)
    assert result["events_examined"] == 4
    assert result["match_count"] == 2
    assert [item["event_id"] for item in result["matches"]] == ["SYN-AUTH-001", "SYN-AUTH-002"]
    assert result["execution_policy"]["actions_executed"] is False


def test_case_insensitive_contains_modifier():
    rule_text = RULE.replace("EventID: 4625", "TargetUserName|contains: TEST")
    rule = load_rule(rule_text)
    assert match_event(rule, {"TargetUserName": "test.user", "EventID": 4625, "LogonType": 3,
                              "SourceIp": "198.51.100.8"})


def test_boolean_expression_supports_parentheses_and_not():
    rule_text = RULE.replace(
        "  condition: selection and source_host",
        "  allow:\n    EventID: 1\n  condition: (selection and source_host) and not allow",
    )
    rule = load_rule(rule_text)
    assert match_event(rule, {"EventID": 4625, "LogonType": 3, "SourceIp": "198.51.100.9"})


def test_unknown_condition_selection_is_rejected():
    with pytest.raises(RuleError, match="Unknown selection"):
        load_rule(RULE.replace("selection and source_host", "selection and missing"))


def test_unsupported_modifier_is_rejected():
    with pytest.raises(RuleError, match="Unsupported modifier"):
        load_rule(RULE.replace("SourceIp|startswith", "SourceIp|re"))


def test_invalid_uuid_is_rejected():
    with pytest.raises(RuleError, match="valid UUID"):
        load_rule(RULE.replace("3d5a8c27-7df1-48f3-b24f-5a3f2b8e72c1", "not-a-uuid"))
