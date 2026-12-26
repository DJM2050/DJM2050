#!/usr/bin/env python3
"""Normalize a Wazuh-shaped alert into BARI security-event/v1.

This adapter is deliberately offline and read-only: it performs no HTTP calls,
does not invoke response actions, and accepts a single JSON alert as input.
"""
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any


SEVERITY_MAP = (
    (0, "informational"),
    (4, "low"),
    (7, "medium"),
    (11, "high"),
    (15, "critical"),
)


class InputError(ValueError):
    """Raised when the source alert is incomplete or malformed."""


def _required(mapping: dict[str, Any], key: str, context: str) -> Any:
    value = mapping.get(key)
    if value is None or value == "":
        raise InputError(f"missing required field: {context}.{key}")
    return value


def _severity(level: Any) -> str:
    try:
        numeric = int(level)
    except (TypeError, ValueError) as exc:
        raise InputError("rule.level must be an integer from 0 to 15") from exc
    if not 0 <= numeric <= 15:
        raise InputError("rule.level must be between 0 and 15")
    for threshold, label in reversed(SEVERITY_MAP):
        if numeric >= threshold:
            return label
    return "informational"


def normalize(alert: dict[str, Any]) -> dict[str, Any]:
    """Return a stable canonical event while retaining source provenance."""
    if not isinstance(alert, dict):
        raise InputError("alert must be a JSON object")

    timestamp = str(_required(alert, "timestamp", "alert"))
    try:
        parsed = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
    except ValueError as exc:
        raise InputError("timestamp must be an ISO-8601 datetime") from exc
    if parsed.tzinfo is None:
        raise InputError("timestamp must include a timezone")

    source_event_id = str(_required(alert, "id", "alert"))
    manager = alert.get("manager") or {}
    agent = alert.get("agent") or {}
    rule = alert.get("rule") or {}
    if not all(isinstance(item, dict) for item in (manager, agent, rule)):
        raise InputError("manager, agent and rule must be JSON objects")

    manager_name = str(_required(manager, "name", "manager"))
    agent_id = str(_required(agent, "id", "agent"))
    agent_name = str(_required(agent, "name", "agent"))
    rule_id = str(_required(rule, "id", "rule"))
    description = str(_required(rule, "description", "rule"))
    level = _required(rule, "level", "rule")

    mitre = rule.get("mitre") or {}
    technique_ids = mitre.get("id", []) if isinstance(mitre, dict) else []
    if isinstance(technique_ids, str):
        technique_ids = [technique_ids]
    if not isinstance(technique_ids, list):
        raise InputError("rule.mitre.id must be a string or list")

    entities = [
        {"type": "host", "id": agent_id, "name": agent_name},
    ]
    if agent.get("ip"):
        entities.append({"type": "ip", "value": str(agent["ip"]), "role": "agent"})
    data = alert.get("data") or {}
    if isinstance(data, dict) and data.get("srcip"):
        entities.append({"type": "ip", "value": str(data["srcip"]), "role": "source"})

    attributes = {
        "source_rule_id": rule_id,
        "description": description,
        "rule_level": int(level),
        "groups": rule.get("groups", []),
        "technique_ids": technique_ids,
        "location": alert.get("location", "unknown"),
        "decoder": (alert.get("decoder") or {}).get("name", "unknown"),
        "source_data": data if isinstance(data, dict) else {},
    }
    return {
        "schema_version": "security-event/v1",
        "event_id": f"wazuh:{source_event_id}",
        "observed_at": parsed.isoformat().replace("+00:00", "Z"),
        "source": {"product": "wazuh", "instance": manager_name},
        "event_type": "endpoint.security_alert",
        "severity": _severity(level),
        "entities": entities,
        "attributes": attributes,
        "provenance": {
            "source_event_id": source_event_id,
            "adapter": "bari-wazuh-normalizer",
            "mapping_version": "2.1.0",
        },
    }


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(f"usage: {Path(argv[0]).name} ALERT.json", file=sys.stderr)
        return 2
    try:
        with Path(argv[1]).open(encoding="utf-8") as handle:
            alert = json.load(handle)
        event = normalize(alert)
    except (OSError, json.JSONDecodeError, InputError) as exc:
        print(f"normalization failed: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(event, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
