#!/usr/bin/env python3
"""Create deterministic TheHive-compatible case drafts from canonical events.

Safe by default: this program performs no network requests and never executes
response actions. It writes case drafts to JSONL and uses SQLite for durable,
idempotent event tracking. A real TheHive API connector is a separate gated
deployment increment requiring a reviewed server version and credentials.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
import sys
from pathlib import Path
from typing import Any


SEVERITY = {
    "informational": 1,
    "low": 1,
    "medium": 2,
    "high": 3,
    "critical": 4,
}


class ContractError(ValueError):
    pass


def validate_event(event: Any) -> dict[str, Any]:
    if not isinstance(event, dict):
        raise ContractError("event must be a JSON object")
    required = ("schema_version", "event_id", "observed_at", "source",
                "event_type", "severity", "entities", "attributes", "provenance")
    missing = [key for key in required if key not in event]
    if missing:
        raise ContractError("missing canonical fields: " + ", ".join(missing))
    if event["schema_version"] != "security-event/v1":
        raise ContractError("unsupported schema_version")
    if not isinstance(event["event_id"], str) or not event["event_id"].strip():
        raise ContractError("event_id must be a non-empty string")
    if event["severity"] not in SEVERITY:
        raise ContractError("unsupported severity")
    if not isinstance(event["source"], dict) or not event["source"].get("product"):
        raise ContractError("source.product is required")
    if not isinstance(event["entities"], list):
        raise ContractError("entities must be an array")
    if not isinstance(event["attributes"], dict) or not isinstance(event["provenance"], dict):
        raise ContractError("attributes and provenance must be objects")
    return event


def observable_list(entities: list[dict[str, Any]]) -> list[dict[str, Any]]:
    found: set[tuple[str, str]] = set()
    result: list[dict[str, str]] = []
    for entity in entities:
        if not isinstance(entity, dict):
            continue
        kind = entity.get("type")
        value = entity.get("value")
        if kind == "ip" and value:
            observable_type = "ip"
        elif kind in {"domain", "fqdn"} and (entity.get("name") or value):
            observable_type = "fqdn"
            value = entity.get("name") or value
        elif kind == "host" and (entity.get("name") or entity.get("id")):
            observable_type = "other"
            value = entity.get("name") or entity.get("id")
        elif kind == "url" and value:
            observable_type = "url"
        elif kind == "hash" and value:
            observable_type = "hash"
        else:
            continue
        key = (observable_type, str(value))
        if key not in found:
            found.add(key)
            result.append({"dataType": observable_type, "data": str(value), "tlp": 2, "pap": 2})
    return result


def build_case(event: dict[str, Any]) -> dict[str, Any]:
    validate_event(event)
    event_id = event["event_id"]
    digest = hashlib.sha256(event_id.encode("utf-8")).hexdigest()
    case_id = "bari-" + digest[:16]
    source = event["source"]
    attrs = event["attributes"]
    description = str(attrs.get("description", event["event_type"]))
    provenance = event["provenance"]
    tags = [
        "bari-v2.1",
        "source:" + str(source["product"]),
        "event:" + str(event["event_type"]),
        "severity:" + str(event["severity"]),
    ]
    for technique in attrs.get("technique_ids", []):
        if isinstance(technique, str) and technique.startswith("T"):
            tags.append("attack:" + technique)

    # TheHive Public API v1 case creation fields; verify against the target release.
    case = {
        "title": f"[{event['severity'].upper()}] {source['product']}: {description[:160]}",
        "description": (
            f"Canonical event: {event_id}\n"
            f"Observed at: {event['observed_at']}\n"
            f"Source: {source['product']} / {source.get('instance', 'unknown')}\n"
            f"Event type: {event['event_type']}\n"
            f"Source event ID: {provenance.get('source_event_id', 'unknown')}\n"
            f"Adapter: {provenance.get('adapter', 'unknown')} "
            f"(mapping {provenance.get('mapping_version', 'unknown')})\n\n"
            f"Evidence summary: {description}\n"
            "This case was generated from a portfolio lab fixture or approved "
            "source event. An analyst must validate the evidence before action."
        ),
        "severity": SEVERITY[event["severity"]],
        "tlp": 2,
        "pap": 2,
        "tags": sorted(set(tags)),
    }
    return {
        "case_key": case_id,
        "source_event_id": event_id,
        "thehive_case_payload": case,
        "observables": observable_list(event["entities"]),
        "approval_required": True,
        "response_actions_enabled": False,
    }


def process(events: list[dict[str, Any]], state_db: Path, output: Path) -> tuple[int, int]:
    state_db.parent.mkdir(parents=True, exist_ok=True)
    output.parent.mkdir(parents=True, exist_ok=True)
    inserted = 0
    duplicates = 0
    with sqlite3.connect(state_db) as db, output.open("a", encoding="utf-8") as out:
        db.execute("""CREATE TABLE IF NOT EXISTS processed_events (
            event_id TEXT PRIMARY KEY,
            fingerprint TEXT NOT NULL,
            case_key TEXT NOT NULL,
            processed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )""")
        for raw in events:
            event = validate_event(raw)
            payload = json.dumps(event, sort_keys=True, separators=(",", ":"))
            fingerprint = hashlib.sha256(payload.encode("utf-8")).hexdigest()
            draft = build_case(event)
            try:
                db.execute(
                    "INSERT INTO processed_events(event_id, fingerprint, case_key) VALUES (?, ?, ?)",
                    (event["event_id"], fingerprint, draft["case_key"]),
                )
            except sqlite3.IntegrityError:
                existing = db.execute(
                    "SELECT fingerprint FROM processed_events WHERE event_id = ?",
                    (event["event_id"],),
                ).fetchone()
                if existing and existing[0] == fingerprint:
                    duplicates += 1
                    continue
                raise ContractError(
                    "event_id collision: the same source event ID arrived with different content"
                )
            out.write(json.dumps(draft, sort_keys=True) + "\n")
            inserted += 1
        db.commit()
    return inserted, duplicates



def build_group_case(group: dict[str, Any]) -> dict[str, Any]:
    """Create one case draft for a correlated event group, retaining every source."""
    events = [validate_event(event) for event in group.get("events", [])]
    if not events:
        raise ContractError("correlation group must contain at least one event")
    event_ids = sorted(event["event_id"] for event in events)
    if len(set(event_ids)) != len(event_ids):
        raise ContractError("correlation group contains duplicate event IDs")
    group_id = group.get("correlation_group_id")
    if not isinstance(group_id, str) or not group_id.startswith("corr-"):
        raise ContractError("correlation_group_id is invalid")

    severity_rank = {"informational": 0, "low": 1, "medium": 2, "high": 3, "critical": 4}
    highest = max(events, key=lambda item: severity_rank[item["severity"]])
    products = sorted({str(event["source"]["product"]) for event in events})
    descriptions = []
    entities = []
    tags = ["bari-v2.1", "correlated-event-group", "correlation:" + group_id]
    for event in events:
        source = event["source"]
        attrs = event["attributes"]
        provenance = event["provenance"]
        descriptions.append(
            f"- {event['event_id']} | {event['observed_at']} | "
            f"{source['product']} | {event['event_type']} | "
            f"{attrs.get('description', event['event_type'])} | "
            f"adapter={provenance.get('adapter', 'unknown')}"
        )
        entities.extend(event["entities"])
        tags.append("source:" + str(source["product"]))
        tags.append("severity:" + str(event["severity"]))
    for ip in group.get("shared_source_ips", []):
        tags.append("shared-source-ip:" + str(ip))

    case_key = "bari-" + hashlib.sha256(group_id.encode("utf-8")).hexdigest()[:16]
    title = (
        f"[{highest['severity'].upper()}] Correlated activity across "
        f"{len(events)} source event(s): {', '.join(products)}"
    )
    alert = {
        "type": "bari-correlated-detection",
        "source": "BARI SOC Integration Lab",
        "sourceRef": group_id,
        "title": title[:250],
        "description": (
            f"Correlation group: {group_id}\\n"
            f"Correlation key: {group.get('correlation_key', 'unknown')}\\n"
            f"Source event IDs: {', '.join(event_ids)}\\n\\n"
            + "\\n".join(descriptions)
            + "\\n\\nAnalyst review is required before case promotion or response."
        ),
        "severity": SEVERITY[highest["severity"]],
        "tlp": 2,
        "pap": 2,
        "tags": sorted(set(tags)),
        "observables": observable_list(entities),
    }
    case = {
        "title": title[:250],
        "description": (
            f"Correlation group: {group_id}\n"
            f"Correlation key: {group.get('correlation_key', 'unknown')}\n"
            f"Window: {group.get('window_seconds', 0)} seconds\n"
            f"Source event count: {len(events)}\n"
            f"Source products: {', '.join(products)}\n\n"
            "Source evidence (original event IDs and timestamps preserved):\n"
            + "\n".join(descriptions)
            + "\n\nThis is a correlation candidate, not a confirmed incident. "
            "An analyst must validate the source evidence before escalation or action."
        ),
        "severity": SEVERITY[highest["severity"]],
        "tlp": 2,
        "pap": 2,
        "tags": sorted(set(tags)),
    }
    return {
        "case_key": case_key,
        "correlation_group_id": group_id,
        "source_event_ids": event_ids,
        "thehive_alert_payload": alert,
        "thehive_case_payload": case,
        "observables": observable_list(entities),
        "approval_required": True,
        "response_actions_enabled": False,
    }


def process_groups(groups: list[dict[str, Any]], state_db: Path, output: Path) -> tuple[int, int]:
    """Persist correlated cases atomically and deduplicate by every source event."""
    state_db.parent.mkdir(parents=True, exist_ok=True)
    output.parent.mkdir(parents=True, exist_ok=True)
    created = 0
    duplicates = 0
    with sqlite3.connect(state_db) as db, output.open("a", encoding="utf-8") as out:
        db.execute("""CREATE TABLE IF NOT EXISTS processed_events (
            event_id TEXT PRIMARY KEY,
            fingerprint TEXT NOT NULL,
            case_key TEXT NOT NULL,
            processed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )""")
        for group in groups:
            draft = build_group_case(group)
            events = [validate_event(event) for event in group["events"]]
            expected = {
                event["event_id"]: hashlib.sha256(
                    json.dumps(event, sort_keys=True, separators=(",", ":")).encode("utf-8")
                ).hexdigest()
                for event in events
            }
            ids = list(expected)
            placeholders = ",".join("?" for _ in ids)
            rows = db.execute(
                f"SELECT event_id, fingerprint, case_key FROM processed_events WHERE event_id IN ({placeholders})",
                ids,
            ).fetchall()
            if rows:
                existing = {row[0]: (row[1], row[2]) for row in rows}
                if (
                    len(existing) == len(expected)
                    and all(existing[event_id] == (fingerprint, draft["case_key"])
                            for event_id, fingerprint in expected.items())
                ):
                    duplicates += 1
                    continue
                raise ContractError(
                    "correlation replay conflict: source events are already assigned "
                    "to another case or arrived with changed content"
                )
            db.executemany(
                "INSERT INTO processed_events(event_id, fingerprint, case_key) VALUES (?, ?, ?)",
                [(event_id, fingerprint, draft["case_key"])
                 for event_id, fingerprint in expected.items()],
            )
            out.write(json.dumps(draft, sort_keys=True) + "\n")
            created += 1
        db.commit()
    return created, duplicates


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("events", nargs="+", type=Path, help="canonical security-event JSON files")
    parser.add_argument("--state-db", type=Path, default=Path(".security-lab/state/case-bridge.sqlite3"))
    parser.add_argument("--output", type=Path, default=Path(".security-lab/out/thehive-case-drafts.jsonl"))
    parser.add_argument("--submit", action="store_true", help="reserved; remote submission is not implemented")
    args = parser.parse_args()
    if args.submit:
        parser.error("remote TheHive submission is intentionally disabled in this release")
    try:
        events = [json.loads(path.read_text(encoding="utf-8")) for path in args.events]
        inserted, duplicates = process(events, args.state_db, args.output)
    except (OSError, json.JSONDecodeError, ContractError, sqlite3.Error) as exc:
        print(f"case bridge failed: {exc}", file=sys.stderr)
        return 1
    print(json.dumps({"created_drafts": inserted, "duplicates_skipped": duplicates,
                      "output": str(args.output), "remote_submission": False}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
