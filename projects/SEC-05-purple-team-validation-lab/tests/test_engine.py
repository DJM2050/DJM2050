import json
from pathlib import Path

import pytest

from sec05_purple_lab.engine import ScenarioError, run_validation, validate_scenario


ROOT = Path(__file__).resolve().parents[1]
SCENARIO = json.loads((ROOT / "data" / "scenario.json").read_text())
RULES = json.loads((ROOT / "data" / "detection-rules.json").read_text())


def test_expected_detection_assertions_pass():
    result = run_validation(SCENARIO, RULES)
    assert result["validation_passed"] is True
    assert result["assertions_passed"] == 2
    assert result["detection_results"][0]["event_ids"] == [
        "SYN-PT-001", "SYN-PT-002", "SYN-PT-003", "SYN-PT-004"
    ]
    assert result["safety_policy"]["commands_executed"] is False


def test_non_synthetic_scope_fails_closed():
    scenario = {**SCENARIO, "scope": "production"}
    with pytest.raises(ScenarioError, match="disposable_synthetic_lab"):
        validate_scenario(scenario)


def test_executable_payload_fields_are_rejected():
    scenario = {**SCENARIO, "steps": [{**SCENARIO["steps"][0], "command": "do-not-run"}]}
    with pytest.raises(ScenarioError, match="not allowed"):
        validate_scenario(scenario)


def test_unknown_event_type_is_rejected():
    scenario = {**SCENARIO, "steps": [{**SCENARIO["steps"][0], "event_type": "shell_exec"}]}
    with pytest.raises(ScenarioError, match="unsupported event_type"):
        validate_scenario(scenario)


def test_duplicate_event_ids_are_rejected():
    duplicate = {**SCENARIO, "steps": [SCENARIO["steps"][0], SCENARIO["steps"][0]]}
    with pytest.raises(ScenarioError, match="unique"):
        validate_scenario(duplicate)
