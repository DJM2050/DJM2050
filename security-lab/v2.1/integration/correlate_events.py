#!/usr/bin/env python3
"""Correlate canonical events by shared source IP and bounded time window.

This is deterministic enrichment, not a verdict that an incident occurred.
All original events and source identifiers remain attached to each group.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any


class CorrelationError(ValueError):
    pass


def _epoch(value: Any) -> float:
    if not isinstance(value, str):
        raise CorrelationError("observed_at must be an ISO-8601 string")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise CorrelationError("observed_at must be ISO-8601") from exc
    if parsed.tzinfo is None:
        raise CorrelationError("observed_at must include a timezone")
    return parsed.timestamp()


def _source_ips(event: dict[str, Any]) -> set[str]:
    return {
        str(entity["value"])
        for entity in event.get("entities", [])
        if isinstance(entity, dict)
        and entity.get("type") == "ip"
        and entity.get("role") == "source"
        and entity.get("value")
    }


def correlate(events: list[dict[str, Any]], window_seconds: int = 300) -> list[dict[str, Any]]:
    if window_seconds < 0:
        raise CorrelationError("window_seconds cannot be negative")
    if not events:
        return []

    ordered = sorted(events, key=lambda event: str(event.get("event_id", "")))
    for event in ordered:
        if not isinstance(event, dict) or not event.get("event_id"):
            raise CorrelationError("each event must have an event_id")
        _epoch(event.get("observed_at"))

    parents = list(range(len(ordered)))
    timestamps = [_epoch(event["observed_at"]) for event in ordered]
    group_min = list(timestamps)
    group_max = list(timestamps)

    def find(index: int) -> int:
        while parents[index] != index:
            parents[index] = parents[parents[index]]
            index = parents[index]
        return index

    def union(left: int, right: int) -> None:
        root_left, root_right = find(left), find(right)
        if root_left == root_right:
            return
        combined_min = min(group_min[root_left], group_min[root_right])
        combined_max = max(group_max[root_left], group_max[root_right])
        # Prevent transitive chains from stretching a group beyond the window.
        if combined_max - combined_min <= window_seconds:
            new_root = min(root_left, root_right)
            old_root = max(root_left, root_right)
            parents[old_root] = new_root
            group_min[new_root] = combined_min
            group_max[new_root] = combined_max

    source_ips = [_source_ips(event) for event in ordered]
    for left in range(len(ordered)):
        if not source_ips[left]:
            continue
        for right in range(left + 1, len(ordered)):
            shared = source_ips[left].intersection(source_ips[right])
            if shared and abs(timestamps[left] - timestamps[right]) <= window_seconds:
                union(left, right)

    buckets: dict[int, list[int]] = {}
    for index in range(len(ordered)):
        buckets.setdefault(find(index), []).append(index)

    groups = []
    for indices in buckets.values():
        members = [ordered[index] for index in indices]
        event_ids = sorted(event["event_id"] for event in members)
        shared_ips = sorted(\n            ip for ip in set().union(*(source_ips[index] for index in indices))\n            if sum(1 for index in indices if ip in source_ips[index]) > 1\n        )
        digest = hashlib.sha256("|".join(event_ids).encode("utf-8")).hexdigest()[:16]
        groups.append({
            "correlation_group_id": "corr-" + digest,
            "correlation_key": "source-ip:" + ",".join(shared_ips) if shared_ips else "singleton:" + event_ids[0],
            "window_seconds": window_seconds,
            "shared_source_ips": shared_ips,
            "source_event_ids": event_ids,
            "events": members,
        })
    return sorted(groups, key=lambda group: group["correlation_group_id"])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("events", nargs="+", type=Path)
    parser.add_argument("--window-seconds", type=int, default=300)
    args = parser.parse_args()
    try:
        events = [json.loads(path.read_text(encoding="utf-8")) for path in args.events]
        print(json.dumps(correlate(events, args.window_seconds), indent=2, sort_keys=True))
    except (OSError, json.JSONDecodeError, CorrelationError) as exc:
        print(f"correlation failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
