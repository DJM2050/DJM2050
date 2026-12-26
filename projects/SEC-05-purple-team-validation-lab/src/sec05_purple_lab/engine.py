"""Synthetic-only security validation. No commands, payloads or network actions."""
from __future__ import annotations

from datetime import datetime
from typing import Any
import re


ALLOWED_EVENTS = {
    "auth_failure", "auth_success", "process_start",
    "network_connection", "privilege_change", "cloud_api_call",
    "container_alert",
}
FORBIDDEN_KEYS = {"command", "shell", "script", "payload", "executable", "url"}
TECHNIQUE_RE = re.compile(r"^T\d{4}(?:\.\d{3})?$")


class ScenarioError(ValueError):
    """Raised when a scenario violates the synthetic lab contract."""


def _reject_execution_fields(value: Any, path: str = "root") -> None:
    if isinstance(value, dict):
        for key, child in value.items():
            if str(key).casefold() in FORBIDDEN_KEYS:
                raise ScenarioError(f"Executable or payload field is not allowed: {path}.{key}")
            _reject_execution_fields(child, f"{path}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            _reject_execution_fields(child, f"{path}[{index}]")


def validate_scenario(scenario: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(scenario, dict):
        raise ScenarioError("Scenario must be a JSON object")
    _reject_execution_fields(scenario)
    if scenario.get("execution_mode") != "synthetic_event_generation":
        raise ScenarioError("Only synthetic_event_generation mode is permitted")
    if scenario.get("scope") != "disposable_synthetic_lab":
        raise ScenarioError("Scenario scope must be disposable_synthetic_lab")
    for key in ("scenario_id", "name"):
        if not isinstance(scenario.get(key), str) or not scenario[key].strip():
            raise ScenarioError(f"{key} must be a non-empty string")
    steps = scenario.get("steps")
    if not isinstance(steps, list) or not steps:
        raise ScenarioError("Scenario must include at least one step")
    seen: set[str] = set()
    for index, step in enumerate(steps):
        if not isinstance(step, dict):
            raise ScenarioError(f"Step {index} must be an object")
        event_id = step.get("event_id")
        if not isinstance(event_id, str) or not event_id or event_id in seen:
            raise ScenarioError("Synthetic event IDs must be non-empty and unique")
        seen.add(event_id)
        technique = step.get("technique_id")
        if not isinstance(technique, str) or not TECHNIQUE_RE.fullmatch(technique):
            raise ScenarioError(f"Step {index} has an invalid technique_id")
        if step.get("event_type") not in ALLOWED_EVENTS:
            raise ScenarioError(f"Step {index} has an unsupported event_type")
        timestamp = step.get("timestamp")
        try:
            parsed = datetime.fromisoformat(str(timestamp).replace("Z", "+00:00"))
        except ValueError as exc:
            raise ScenarioError(f"Step {index} has an invalid timestamp") from exc
        if parsed.tzinfo is None:
            raise ScenarioError(f"Step {index} timestamp must include a timezone")
        attributes = step.get("attributes", {})
        if not isinstance(attributes, dict):
            raise ScenarioError(f"Step {index} attributes must be an object")
        if any(not isinstance(v, (str, int, float, bool, type(None))) for v in attributes.values()):
            raise ScenarioError(f"Step {index} attributes must contain scalar values only")
    assertions = scenario.get("assertions", [])
    if not isinstance(assertions, list):
        raise ScenarioError("assertions must be an array")
    for assertion in assertions:
        if not isinstance(assertion, dict) or not isinstance(assertion.get("rule_id"), str):
            raise ScenarioError("Each assertion must include a rule_id")
        if not isinstance(assertion.get("expected_detection"), bool):
            raise ScenarioError("expected_detection must be boolean")
    return scenario


def validate_rules(rules: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if not isinstance(rules, list) or not rules:
        raise ScenarioError("At least one detection rule is required")
    seen: set[str] = set()
    for rule in rules:
        if not isinstance(rule, dict):
            raise ScenarioError("Detection rules must be objects")
        for key in ("rule_id", "name", "technique_id", "event_type", "minimum_events"):
            if key not in rule:
                raise ScenarioError(f"Detection rule missing {key}")
        if rule["rule_id"] in seen:
            raise ScenarioError("Detection rule IDs must be unique")
        seen.add(rule["rule_id"])
        if not TECHNIQUE_RE.fullmatch(str(rule["technique_id"])):
            raise ScenarioError("Detection rule technique_id is invalid")
        if rule["event_type"] not in ALLOWED_EVENTS:
            raise ScenarioError("Detection rule event_type is unsupported")
        if not isinstance(rule["minimum_events"], int) or rule["minimum_events"] < 1:
            raise ScenarioError("minimum_events must be a positive integer")
    return rules


def run_validation(scenario: dict[str, Any], rules: list[dict[str, Any]]) -> dict[str, Any]:
    scenario = validate_scenario(scenario)
    rules = validate_rules(rules)
    events = scenario["steps"]
    results = []
    for rule in rules:
        matched = [
            event for event in events
            if event["technique_id"] == rule["technique_id"]
            and event["event_type"] == rule["event_type"]
        ]
        detected = len(matched) >= rule["minimum_events"]
        results.append({
            "rule_id": rule["rule_id"],
            "rule_name": rule["name"],
            "technique_id": rule["technique_id"],
            "observed_event_count": len(matched),
            "minimum_events": rule["minimum_events"],
            "detected": detected,
            "event_ids": [event["event_id"] for event in matched],
        })
    by_id = {item["rule_id"]: item for item in results}
    assertions = []
    for assertion in scenario.get("assertions", []):
        actual = by_id.get(assertion["rule_id"])
        passed = actual is not None and actual["detected"] is assertion["expected_detection"]
        assertions.append({
            "rule_id": assertion["rule_id"],
            "expected_detection": assertion["expected_detection"],
            "actual_detection": actual["detected"] if actual else None,
            "passed": passed,
        })
    return {
        "scenario_id": scenario["scenario_id"],
        "scenario_name": scenario["name"],
        "event_count": len(events),
        "detection_results": results,
        "assertions": assertions,
        "assertions_passed": sum(item["passed"] for item in assertions),
        "assertions_total": len(assertions),
        "validation_passed": bool(assertions) and all(item["passed"] for item in assertions),
        "safety_policy": {
            "execution_mode": "synthetic_event_generation",
            "commands_executed": False,
            "network_actions": False,
            "external_targets_contacted": False,
        },
    }
