"""Safe, deterministic subset of Sigma-style rule validation and replay.

The engine evaluates only explicitly supported condition and field operators.
It never executes rule-provided code, regular expressions, shell commands, or
network requests. This is an educational offline workbench, not a full Sigma
backend or production SIEM.
"""
from __future__ import annotations

import re
import uuid
from dataclasses import dataclass
from typing import Any

import yaml


SUPPORTED_MODIFIERS = {"contains", "startswith", "endswith", "all"}
_TOKEN = re.compile(r"\s*(\(|\)|[A-Za-z_][A-Za-z0-9_]*)")


@dataclass(frozen=True)
class DetectionRule:
    rule_id: str
    title: str
    level: str
    status: str
    logsource: dict[str, Any]
    detection: dict[str, Any]
    tags: tuple[str, ...]


class RuleError(ValueError):
    """Raised when a rule is invalid or outside the supported safe subset."""


def _mapping(value: Any, label: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise RuleError(f"{label} must be a mapping")
    return value


def load_rule(text: str) -> DetectionRule:
    """Parse a YAML rule with safe_load and enforce the supported schema."""
    try:
        raw = yaml.safe_load(text)
    except yaml.YAMLError as exc:
        raise RuleError(f"Invalid YAML: {exc}") from exc
    doc = _mapping(raw, "Rule")
    required = ("id", "title", "status", "logsource", "detection", "level")
    missing = [key for key in required if key not in doc]
    if missing:
        raise RuleError("Missing required fields: " + ", ".join(missing))
    try:
        rule_id = str(uuid.UUID(str(doc["id"])))
    except (ValueError, TypeError, AttributeError) as exc:
        raise RuleError("Rule id must be a valid UUID") from exc

    level = str(doc["level"]).lower()
    if level not in {"informational", "low", "medium", "high", "critical"}:
        raise RuleError(f"Unsupported level: {level}")
    status = str(doc["status"]).lower()
    if status not in {"experimental", "test", "stable", "deprecated", "unsupported"}:
        raise RuleError(f"Unsupported status: {status}")

    logsource = _mapping(doc["logsource"], "logsource")
    detection = _mapping(doc["detection"], "detection")
    if "condition" not in detection or not isinstance(detection["condition"], str):
        raise RuleError("detection.condition must be a string")
    selections = {key: value for key, value in detection.items() if key != "condition"}
    if not selections:
        raise RuleError("At least one named selection is required")
    for name, selection in selections.items():
        _mapping(selection, f"detection.{name}")
        for field_expr in selection:
            if not isinstance(field_expr, str):
                raise RuleError("Selection field names must be strings")
            modifiers = field_expr.split("|")[1:]
            if any(modifier not in SUPPORTED_MODIFIERS for modifier in modifiers):
                raise RuleError(
                    f"Unsupported modifier in {field_expr!r}; supported: "
                    + ", ".join(sorted(SUPPORTED_MODIFIERS))
                )
    _parse_condition(detection["condition"], set(selections))
    tags = doc.get("tags", [])
    if not isinstance(tags, list) or any(not isinstance(tag, str) for tag in tags):
        raise RuleError("tags must be a list of strings")
    return DetectionRule(
        rule_id=rule_id,
        title=str(doc["title"]),
        level=level,
        status=status,
        logsource=logsource,
        detection=detection,
        tags=tuple(tags),
    )


def _parse_condition(expression: str, names: set[str]) -> Any:
    """Parse a restricted boolean expression; no eval or Python syntax."""
    tokens: list[str] = []
    position = 0
    while position < len(expression):
        match = _TOKEN.match(expression, position)
        if not match:
            if expression[position:].strip() == "":
                break
            raise RuleError("Condition contains unsupported syntax")
        tokens.append(match.group(1))
        position = match.end()
    if not tokens:
        raise RuleError("Condition cannot be empty")
    cursor = 0

    def peek() -> str | None:
        return tokens[cursor].lower() if cursor < len(tokens) else None

    def consume(expected: str | None = None) -> str:
        nonlocal cursor
        if cursor >= len(tokens):
            raise RuleError("Unexpected end of condition")
        token = tokens[cursor]
        if expected and token.lower() != expected:
            raise RuleError(f"Expected {expected} in condition")
        cursor += 1
        return token

    def atom() -> Any:
        if peek() == "(":
            consume("(")
            node = parse_or()
            consume(")")
            return node
        name = consume()
        if name.lower() in {"and", "or", "not"} or name not in names:
            raise RuleError(f"Unknown selection name: {name}")
        return ("selection", name)

    def parse_not() -> Any:
        if peek() == "not":
            consume("not")
            return ("not", parse_not())
        return atom()

    def parse_and() -> Any:
        node = parse_not()
        while peek() == "and":
            consume("and")
            node = ("and", node, parse_not())
        return node

    def parse_or() -> Any:
        node = parse_and()
        while peek() == "or":
            consume("or")
            node = ("or", node, parse_and())
        return node

    tree = parse_or()
    if cursor != len(tokens):
        raise RuleError("Unexpected token at end of condition")
    return tree


def _values(value: Any) -> list[Any]:
    return value if isinstance(value, list) else [value]


def _value_match(actual: Any, expected: Any, modifiers: list[str]) -> bool:
    mode = next((m for m in modifiers if m in {"contains", "startswith", "endswith"}), None)

    def one(a: Any, e: Any) -> bool:
        if mode:
            if not isinstance(a, str) or not isinstance(e, str):
                return False
            left, right = a.casefold(), e.casefold()
            if mode == "contains":
                return right in left
            if mode == "startswith":
                return left.startswith(right)
            return left.endswith(right)
        if isinstance(a, str) and isinstance(e, str):
            return a.casefold() == e.casefold()
        return a == e

    actual_values = _values(actual)
    expected_values = _values(expected)
    if "all" in modifiers:
        return all(any(one(a, e) for a in actual_values) for e in expected_values)
    return any(one(a, e) for a in actual_values for e in expected_values)


def _selection_matches(selection: dict[str, Any], event: dict[str, Any]) -> bool:
    normalized = {str(key).casefold(): value for key, value in event.items()}
    for expression, expected in selection.items():
        bits = expression.split("|")
        field = bits[0].casefold()
        modifiers = bits[1:]
        if field not in normalized or not _value_match(normalized[field], expected, modifiers):
            return False
    return True


def _evaluate(node: Any, results: dict[str, bool]) -> bool:
    kind = node[0]
    if kind == "selection":
        return results[node[1]]
    if kind == "not":
        return not _evaluate(node[1], results)
    if kind == "and":
        return _evaluate(node[1], results) and _evaluate(node[2], results)
    if kind == "or":
        return _evaluate(node[1], results) or _evaluate(node[2], results)
    raise RuleError("Internal condition node is invalid")


def match_event(rule: DetectionRule, event: dict[str, Any]) -> bool:
    """Evaluate one normalized event against one validated rule."""
    selections = {key: value for key, value in rule.detection.items() if key != "condition"}
    results = {name: _selection_matches(selection, event) for name, selection in selections.items()}
    condition = _parse_condition(rule.detection["condition"], set(selections))
    return _evaluate(condition, results)


def replay(rule: DetectionRule, events: list[dict[str, Any]]) -> dict[str, Any]:
    """Replay synthetic/authorized records and return explainable match references."""
    matches = []
    for index, event in enumerate(events):
        if not isinstance(event, dict):
            raise RuleError(f"Event at index {index} must be a mapping")
        if match_event(rule, event):
            matches.append({
                "event_index": index,
                "event_id": str(event.get("event_id", f"event-{index + 1}")),
                "matched_fields": sorted(str(key) for key in event),
            })
    return {
        "rule": {
            "id": rule.rule_id,
            "title": rule.title,
            "level": rule.level,
            "status": rule.status,
            "tags": list(rule.tags),
        },
        "events_examined": len(events),
        "match_count": len(matches),
        "matches": matches,
        "execution_policy": {
            "mode": "offline_replay",
            "actions_executed": False,
            "external_connections": False,
        },
    }
