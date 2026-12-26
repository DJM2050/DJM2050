#!/usr/bin/env python3
"""Normalize Zeek conn.log or Suricata EVE alert JSON into security-event/v1.

Offline-only adapter. It does not read packet captures, contact sensors, or
perform response actions.
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class InputError(ValueError):
    pass


def _timestamp(value: Any) -> str:
    if isinstance(value, (int, float)):
        parsed = datetime.fromtimestamp(value, tz=timezone.utc)
    elif isinstance(value, str):
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError as exc:
            raise InputError("timestamp must be ISO-8601 or Unix epoch") from exc
        if parsed.tzinfo is None:
            raise InputError("timestamp must include a timezone")
        parsed = parsed.astimezone(timezone.utc)
    else:
        raise InputError("timestamp must be ISO-8601 or Unix epoch")
    return parsed.isoformat().replace("+00:00", "Z")


def _entity(ip: Any, port: Any, role: str) -> dict[str, Any] | None:
    if not ip:
        return None
    item: dict[str, Any] = {"type": "ip", "value": str(ip), "role": role}
    if port is not None:
        item["port"] = int(port)
    return item


def normalize(record: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(record, dict):
        raise InputError("record must be a JSON object")

    if "event_type" in record:
        if record.get("event_type") != "alert":
            raise InputError("only Suricata EVE alert records are supported")
        alert = record.get("alert") or {}
        if not isinstance(alert, dict):
            raise InputError("alert must be a JSON object")
        timestamp = _timestamp(record.get("timestamp"))
        flow_id = record.get("flow_id")
        signature_id = alert.get("signature_id")
        if flow_id is None or signature_id is None:
            raise InputError("Suricata alert requires flow_id and alert.signature_id")
        source_event_id = f"{flow_id}:{signature_id}:{timestamp}"
        try:
            severity_value = int(alert.get("severity", 3))
        except (TypeError, ValueError) as exc:
            raise InputError("Suricata alert.severity must be an integer") from exc
        severity = {1: "high", 2: "medium", 3: "low"}.get(severity_value, "informational")
        source = {"product": "suricata", "instance": "security-onion-suricata"}
        event_type = "network.security_alert"
        description = str(alert.get("signature", "Suricata alert"))
        attrs = {
            "signature_id": str(signature_id),
            "signature": description,
            "category": alert.get("category"),
            "action": alert.get("action"),
            "protocol": record.get("proto"),
            "flow_id": flow_id,
        }
        entities = [
            item for item in (
                _entity(record.get("src_ip"), record.get("src_port"), "source"),
                _entity(record.get("dest_ip"), record.get("dest_port"), "destination"),
            ) if item
        ]
        adapter = "bari-suricata-normalizer"
    elif "uid" in record and "id.orig_h" in record:
        timestamp = _timestamp(record.get("ts"))
        source_event_id = str(record["uid"])
        source = {"product": "zeek", "instance": "security-onion-zeek"}
        event_type = "network.connection"
        severity = "informational"
        description = "Zeek network connection"
        attrs = {
            "protocol": record.get("proto"),
            "service": record.get("service"),
            "duration": record.get("duration"),
            "origin_bytes": record.get("orig_bytes"),
            "response_bytes": record.get("resp_bytes"),
            "connection_state": record.get("conn_state"),
            "source_port": record.get("id.orig_p"),
            "destination_port": record.get("id.resp_p"),
        }
        entities = [
            item for item in (
                _entity(record.get("id.orig_h"), record.get("id.orig_p"), "source"),
                _entity(record.get("id.resp_h"), record.get("id.resp_p"), "destination"),
            ) if item
        ]
        adapter = "bari-zeek-normalizer"
    else:
        raise InputError("record is neither a supported Suricata EVE alert nor Zeek conn record")

    if not entities:
        raise InputError("record must include at least one source or destination IP")
    return {
        "schema_version": "security-event/v1",
        "event_id": f"{source['product']}:{source_event_id}",
        "observed_at": timestamp,
        "source": source,
        "event_type": event_type,
        "severity": severity,
        "entities": entities,
        "attributes": {"description": description, **attrs},
        "provenance": {
            "source_event_id": source_event_id,
            "adapter": adapter,
            "mapping_version": "2.1.0",
        },
    }


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(f"usage: {Path(argv[0]).name} EVENT.json", file=sys.stderr)
        return 2
    try:
        with Path(argv[1]).open(encoding="utf-8") as handle:
            event = normalize(json.load(handle))
    except (OSError, json.JSONDecodeError, InputError, OverflowError, OSError) as exc:
        print(f"normalization failed: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(event, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
