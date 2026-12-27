#!/usr/bin/env python3
"""Normalize a Wazuh 5.x WCS Elasticsearch hit into security-event/v1.

Input is one Elasticsearch hit containing _id, _index and _source. The adapter
uses documented Wazuh Common Schema fields and does not retain event.original.
It performs no network requests or response actions.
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
        raise InputError("Wazuh 5.x @timestamp is required")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise InputError("@timestamp must be ISO-8601") from exc
    if parsed.tzinfo is None:
        raise InputError("@timestamp must include a timezone")
    return parsed.isoformat().replace("+00:00", "Z")


def _severity(value: Any) -> str:
    if value is None:
        return "informational"
    if isinstance(value, bool):
        raise InputError("event.severity must be numeric")
    try:
        score = float(value)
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


def normalize(hit: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(hit, dict):
        raise InputError("Elasticsearch hit must be a JSON object")
    source = hit.get("_source")
    if not isinstance(source, dict):
        raise InputError("Elasticsearch hit must contain an _source object")
    timestamp = _timestamp(source.get("@timestamp"))
    source_event_id = _get(source, "wazuh", "event", "id") or hit.get("_id")
    if not isinstance(source_event_id, (str, int)) or not str(source_event_id):
        raise InputError("Wazuh event ID or Elasticsearch document _id is required")

    integration = _get(source, "wazuh", "integration", "name") or "unknown"
    cluster = _get(source, "wazuh", "cluster", "name") or "wazuh-indexer"
    categories = _get(source, "event", "category") or []
    event_types = _get(source, "event", "type") or []
    if isinstance(categories, str):
        categories = [categories]
    if isinstance(event_types, str):
        event_types = [event_types]
    if not isinstance(categories, list) or not isinstance(event_types, list):
        raise InputError("event.category and event.type must be strings or lists")
    action = _get(source, "event", "action")
    category = str(categories[0]) if categories else "unknown"
    event_type = category + ("." + str(action) if action else ".event")

    entities: list[dict[str, Any]] = []
    source_ip = _get(source, "source", "ip") or _get(source, "source", "address")
    if source_ip:
        item: dict[str, Any] = {"type": "ip", "value": str(source_ip), "role": "source"}
        port = _get(source, "source", "port")
        if port is not None:
            item["port"] = int(port)
        entities.append(item)
    destination_ip = _get(source, "destination", "ip") or _get(source, "destination", "address")
    if destination_ip:
        item = {"type": "ip", "value": str(destination_ip), "role": "destination"}
        port = _get(source, "destination", "port")
        if port is not None:
            item["port"] = int(port)
        entities.append(item)
    host = _get(source, "host", "name") or _get(source, "wazuh", "agent", "name")
    if host:
        entities.append({"type": "host", "name": str(host)})
    dns_name = _get(source, "dns", "question", "name")
    if dns_name:
        entities.append({"type": "domain", "value": str(dns_name)})

    index = hit.get("_index")
    document_id = hit.get("_id")
    if not isinstance(index, str) or not index:
        raise InputError("Elasticsearch hit _index is required for provenance")
    if not isinstance(document_id, (str, int)) or not str(document_id):
        raise InputError("Elasticsearch hit _id is required for provenance")

    attributes = {
        "integration": str(integration),
        "category": categories,
        "event_types": event_types,
        "action": action,
        "outcome": _get(source, "event", "outcome"),
        "network_protocol": _get(source, "network", "protocol"),
        "event_kind": _get(source, "event", "kind"),
    }
    return {
        "schema_version": "security-event/v1",
        "event_id": "wazuh5:" + str(source_event_id),
        "observed_at": timestamp,
        "source": {"product": "wazuh", "instance": str(cluster)},
        "event_type": event_type,
        "severity": _severity(_get(source, "event", "severity")),
        "entities": entities,
        "attributes": attributes,
        "provenance": {
            "source_event_id": str(source_event_id),
            "adapter": "bari-wazuh5-wcs-normalizer",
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
