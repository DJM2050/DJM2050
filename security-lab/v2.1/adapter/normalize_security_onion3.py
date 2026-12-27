#!/usr/bin/env python3
"""Normalize Security Onion 3.x Elasticsearch documents into security-event/v1.

Mappings follow the Security Onion 3 Zeek and NIDS/Suricata field references.
The adapter accepts one Elasticsearch hit and never contacts the sensor.
"""
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any


class InputError(ValueError):
    pass


def _get(value: dict[str, Any], *path: str) -> Any:
    current: Any = value
    for key in path:
        if not isinstance(current, dict):
            return None
        current = current.get(key)
    return current


def _timestamp(value: Any) -> str:
    if not isinstance(value, str) or not value:
        raise InputError("@timestamp is required")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise InputError("@timestamp must be ISO-8601") from exc
    if parsed.tzinfo is None:
        raise InputError("@timestamp must include a timezone")
    return parsed.isoformat().replace("+00:00", "Z")


def _severity(source: dict[str, Any], module: str) -> str:
    score = _get(source, "event", "severity")
    if score is not None:
        if isinstance(score, bool):
            raise InputError("event.severity must be numeric")
        try:
            score = float(score)
        except (TypeError, ValueError) as exc:
            raise InputError("event.severity must be numeric") from exc
        if not 0 <= score <= 100:
            raise InputError("event.severity must be between 0 and 100")
        if score >= 90:
            return "critical"
        if score >= 70:
            return "high"
        if score >= 40:
            return "medium"
        if score > 0:
            return "low"
        return "informational"
    if module.lower() == "suricata":
        rule_severity = _get(source, "rule", "severity")
        if rule_severity is not None:
            try:
                value = int(rule_severity)
            except (TypeError, ValueError) as exc:
                raise InputError("Suricata rule.severity must be an integer") from exc
            return {1: "high", 2: "medium", 3: "low"}.get(value, "informational")
    return "informational"


def normalize(hit: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(hit, dict):
        raise InputError("Elasticsearch hit must be a JSON object")
    source = hit.get("_source")
    if not isinstance(source, dict):
        raise InputError("Elasticsearch hit must contain an _source object")
    timestamp = _timestamp(source.get("@timestamp"))
    index, document_id = hit.get("_index"), hit.get("_id")
    if not isinstance(index, str) or not index:
        raise InputError("_index is required for provenance")
    if not isinstance(document_id, (str, int)) or not str(document_id):
        raise InputError("_id is required for provenance")

    module = str(_get(source, "event", "module") or "")
    dataset = str(_get(source, "event", "dataset") or "")
    if module.lower() == "zeek":
        source_event_id = _get(source, "log", "id", "uid") or document_id
        event_type = "network.zeek-" + (dataset or "event")
        description = "Security Onion Zeek " + (dataset or "event")
    elif module.lower() == "suricata" and dataset.lower() == "alert":
        source_event_id = _get(source, "event", "id") or document_id
        event_type = "network.suricata-alert"
        description = str(_get(source, "rule", "name") or "Security Onion Suricata alert")
    else:
        raise InputError("only Security Onion Zeek and Suricata alert documents are supported")

    entities: list[dict[str, Any]] = []
    for field, role in (("source", "source"), ("destination", "destination")):
        ip = _get(source, field, "ip")
        port = _get(source, field, "port")
        if ip:
            item: dict[str, Any] = {"type": "ip", "value": str(ip), "role": role}
            if port is not None:
                item["port"] = int(port)
            entities.append(item)
    host = _get(source, "host", "name") or _get(source, "observer", "name")
    if host:
        entities.append({"type": "host", "name": str(host)})
    if not entities:
        raise InputError("Security Onion event must contain source/destination IP or host identity")

    attributes = {
        "description": description,
        "event_module": module,
        "event_dataset": dataset,
        "network_transport": _get(source, "network", "transport"),
        "network_protocol": _get(source, "network", "protocol"),
        "zeek_uid": _get(source, "log", "id", "uid") if module.lower() == "zeek" else None,
        "rule_gid": _get(source, "rule", "gid"),
        "rule_name": _get(source, "rule", "name"),
        "rule_id": _get(source, "rule", "rule"),
        "rule_revision": _get(source, "rule", "rev"),
        "rule_severity": _get(source, "rule", "severity"),
    }
    return {
        "schema_version": "security-event/v1",
        "event_id": "security-onion:" + str(source_event_id),
        "observed_at": timestamp,
        "source": {"product": "security-onion", "instance": str(_get(source, "observer", "name") or "security-onion")},
        "event_type": event_type,
        "severity": _severity(source, module),
        "entities": entities,
        "attributes": attributes,
        "provenance": {
            "source_event_id": str(source_event_id),
            "adapter": "bari-security-onion3-elastic-normalizer",
            "mapping_version": "2.2.0",
            "source_index": index,
            "source_document_id": str(document_id),
        },
    }


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(f"usage: {Path(argv[0]).name} ELASTICSEARCH_HIT.json", file=sys.stderr)
        return 2
    try:
        with Path(argv[1]).open(encoding="utf-8") as handle:
            event = normalize(json.load(handle))
    except (OSError, json.JSONDecodeError, InputError, TypeError, OverflowError) as exc:
        print(f"normalization failed: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(event, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
