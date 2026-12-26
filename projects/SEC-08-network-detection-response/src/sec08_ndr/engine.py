"""Offline network telemetry normalization and deterministic correlation."""
from __future__ import annotations

from datetime import datetime
from ipaddress import ip_address
from typing import Any


class NetworkEventError(ValueError):
    """Raised for malformed or unsupported network telemetry."""


def _validate_ip(value: Any, field: str) -> str:
    if not isinstance(value, str):
        raise NetworkEventError(f"{field} must be an IP address string")
    try:
        return str(ip_address(value))
    except ValueError as exc:
        raise NetworkEventError(f"{field} is not a valid IP address") from exc


def _port(value: Any) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= 65535:
        raise NetworkEventError("destination port must be an integer between 1 and 65535")
    return value


def normalize_event(raw: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise NetworkEventError("Each event must be an object")
    fmt = raw.get("source_format")
    if fmt not in {"zeek_conn", "suricata_eve"}:
        raise NetworkEventError("source_format must be zeek_conn or suricata_eve")
    timestamp = raw.get("timestamp", raw.get("ts"))
    if not isinstance(timestamp, str):
        raise NetworkEventError("timestamp is required")
    try:
        dt = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
    except ValueError as exc:
        raise NetworkEventError("timestamp is invalid") from exc
    if dt.tzinfo is None:
        raise NetworkEventError("timestamp must include a timezone")

    if fmt == "zeek_conn":
        event_id = raw.get("event_id", raw.get("uid"))
        src = raw.get("id.orig_h")
        dst = raw.get("id.resp_h")
        port = raw.get("id.resp_p")
        proto = raw.get("proto", "unknown")
        conn_state = raw.get("conn_state", "unknown")
        signature = ""
        alert_severity = None
        details = {"conn_state": conn_state, "orig_bytes": raw.get("orig_bytes"), "resp_bytes": raw.get("resp_bytes")}
    else:
        event_id = raw.get("event_id")
        src = raw.get("src_ip")
        dst = raw.get("dest_ip")
        port = raw.get("dest_port")
        proto = raw.get("proto", "unknown")
        alert = raw.get("alert", {})
        if not isinstance(alert, dict):
            raise NetworkEventError("Suricata alert must be an object")
        signature = str(alert.get("signature", ""))
        alert_severity = alert.get("severity")
        if alert_severity is not None and (
            isinstance(alert_severity, bool) or not isinstance(alert_severity, int) or not 1 <= alert_severity <= 4
        ):
            raise NetworkEventError("Suricata alert severity must be an integer from 1 to 4")
        details = {"category": alert.get("category", "")}

    if not isinstance(event_id, str) or not event_id.strip():
        raise NetworkEventError("event_id or uid must be a non-empty string")
    if not isinstance(proto, str) or not proto.strip():
        raise NetworkEventError("proto must be a non-empty string")
    return {
        "event_id": event_id,
        "timestamp": dt.isoformat(),
        "source_format": fmt,
        "source_ip": _validate_ip(src, "source_ip"),
        "destination_ip": _validate_ip(dst, "destination_ip"),
        "destination_port": _port(port),
        "protocol": proto.casefold(),
        "signature": signature,
        "alert_severity": alert_severity,
        "details": details,
    }


def analyze(events: Any) -> dict[str, Any]:
    if not isinstance(events, list):
        raise NetworkEventError("Events must be a JSON array")
    normalized = [normalize_event(item) for item in events]
    ids = [item["event_id"] for item in normalized]
    if len(ids) != len(set(ids)):
        raise NetworkEventError("Event identifiers must be unique")

    detections = []
    for event in normalized:
        if event["alert_severity"] is not None and event["alert_severity"] <= 2:
            detections.append({
                "rule_id": "NDR-001",
                "title": "High-severity network IDS alert",
                "severity": "high" if event["alert_severity"] == 2 else "critical",
                "source_event_ids": [event["event_id"]],
                "source_ip": event["source_ip"],
                "destination_ip": event["destination_ip"],
                "rationale": "Suricata event reports alert severity 1 or 2.",
            })

    by_source: dict[str, list[dict[str, Any]]] = {}
    for event in normalized:
        by_source.setdefault(event["source_ip"], []).append(event)
    for source_ip, records in by_source.items():
        destinations = sorted({item["destination_ip"] for item in records})
        if len(destinations) >= 3:
            detections.append({
                "rule_id": "NDR-002",
                "title": "High destination fan-out from one source",
                "severity": "medium",
                "source_event_ids": [item["event_id"] for item in records],
                "source_ip": source_ip,
                "destination_ip": None,
                "distinct_destination_count": len(destinations),
                "rationale": "One source address contacted at least three distinct destinations in the supplied replay set.",
            })

    return {
        "events_examined": len(normalized),
        "detections": detections,
        "detection_count": len(detections),
        "normalized_events": normalized,
        "policy": {
            "mode": "offline_network_telemetry_analysis",
            "packet_capture": False,
            "network_connections": False,
            "response_actions_executed": False,
        },
        "disclaimer": "Correlation is limited to the supplied event set; findings are indicators for analyst review, not proof of malicious behavior.",
    }
