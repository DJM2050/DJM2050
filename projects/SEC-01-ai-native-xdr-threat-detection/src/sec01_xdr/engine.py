"""Event normalization, explainable detections and incident correlation."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta
from typing import Any, Iterable
import json


SEVERITIES = {"informational", "low", "medium", "high", "critical"}


@dataclass(frozen=True)
class SecurityEvent:
    event_id: str
    timestamp: datetime
    source: str
    event_type: str
    actor: str
    asset: str
    action: str
    outcome: str
    severity: str = "informational"
    attributes: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_mapping(cls, raw: dict[str, Any]) -> "SecurityEvent":
        required = ("event_id", "timestamp", "source", "event_type", "actor",
                    "asset", "action", "outcome")
        missing = [key for key in required if key not in raw]
        if missing:
            raise ValueError(f"Missing required event fields: {', '.join(missing)}")
        timestamp = datetime.fromisoformat(str(raw["timestamp"]).replace("Z", "+00:00"))
        if timestamp.tzinfo is None:
            raise ValueError("Event timestamp must include a timezone")
        severity = str(raw.get("severity", "informational")).lower()
        if severity not in SEVERITIES:
            raise ValueError(f"Unsupported severity: {severity}")
        return cls(
            event_id=str(raw["event_id"]),
            timestamp=timestamp,
            source=str(raw["source"]),
            event_type=str(raw["event_type"]).lower(),
            actor=str(raw["actor"]),
            asset=str(raw["asset"]),
            action=str(raw["action"]).lower(),
            outcome=str(raw["outcome"]).lower(),
            severity=severity,
            attributes=dict(raw.get("attributes") or {}),
        )

    def to_dict(self) -> dict[str, Any]:
        value = asdict(self)
        value["timestamp"] = self.timestamp.isoformat()
        return value


@dataclass(frozen=True)
class Finding:
    rule_id: str
    title: str
    severity: str
    event_ids: tuple[str, ...]
    actor: str
    asset: str
    rationale: str
    event_timestamps: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        value = asdict(self)
        value["event_ids"] = list(self.event_ids)
        value["event_timestamps"] = list(self.event_timestamps)
        return value


def load_jsonl(text: str) -> list[SecurityEvent]:
    events: list[SecurityEvent] = []
    for line_number, line in enumerate(text.splitlines(), start=1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        try:
            events.append(SecurityEvent.from_mapping(json.loads(line)))
        except (json.JSONDecodeError, ValueError) as exc:
            raise ValueError(f"Invalid event on line {line_number}: {exc}") from exc
    return sorted(events, key=lambda event: event.timestamp)


def detect(events: Iterable[SecurityEvent]) -> list[Finding]:
    """Apply deterministic starter rules; every finding retains source event IDs."""
    ordered = sorted(events, key=lambda event: event.timestamp)
    findings: list[Finding] = []

    by_actor: dict[str, list[SecurityEvent]] = defaultdict(list)
    for event in ordered:
        by_actor[event.actor].append(event)

    # Rule 1: failed authentication followed by privileged success within 15 minutes.
    for actor, actor_events in by_actor.items():
        failures = [e for e in actor_events if e.event_type == "authentication"
                    and e.outcome == "failure"]
        successes = [e for e in actor_events if e.event_type == "authentication"
                     and e.outcome == "success"
                     and bool(e.attributes.get("privileged", False))]
        for success in successes:
            related = [failure for failure in failures
                       if timedelta(0) <= success.timestamp - failure.timestamp <= timedelta(minutes=15)]
            if len(related) >= 3:
                selected = related[-3:] + [success]
                findings.append(Finding(
                    rule_id="SEC01-IAM-001",
                    title="Repeated authentication failures followed by privileged success",
                    severity="high",
                    event_ids=tuple(e.event_id for e in selected),
                    actor=actor,
                    asset=success.asset,
                    rationale=f"{len(related)} failed authentications preceded a privileged success within 15 minutes.",
                    event_timestamps=tuple(e.timestamp.isoformat() for e in selected),
                ))
                break

    # Rule 2: shell/script interpreter launched by a web-facing process.
    for event in ordered:
        parent = str(event.attributes.get("parent_process", "")).lower()
        process = str(event.attributes.get("process", "")).lower()
        if (event.event_type == "process" and event.action == "process_start"
                and parent in {"nginx", "apache2", "httpd", "php-fpm", "w3wp"}
                and process in {"sh", "bash", "dash", "python", "python3", "perl", "powershell"}):
            findings.append(Finding(
                rule_id="SEC01-ENDPOINT-001",
                title="Script interpreter launched by web-facing process",
                severity="high",
                event_ids=(event.event_id,),
                actor=event.actor,
                asset=event.asset,
                rationale=f"Process '{process}' was started by web-facing parent '{parent}'.",
                event_timestamps=(event.timestamp.isoformat(),),
            ))

    # Rule 3: bulk export/read against an explicitly sensitive data asset.
    for event in ordered:
        records = event.attributes.get("records_accessed", 0)
        sensitive = bool(event.attributes.get("sensitive_data", False))
        try:
            volume = int(records)
        except (TypeError, ValueError):
            volume = 0
        if (event.event_type == "data_access" and event.outcome == "success"
                and sensitive and volume >= 1000):
            findings.append(Finding(
                rule_id="SEC01-DATA-001",
                title="High-volume access to sensitive data",
                severity="high",
                event_ids=(event.event_id,),
                actor=event.actor,
                asset=event.asset,
                rationale=f"Successful access touched {volume} records in a sensitive data asset.",
                event_timestamps=(event.timestamp.isoformat(),),
            ))

    # Stable output and duplicate suppression.
    unique = { (f.rule_id, f.event_ids): f for f in findings }
    return sorted(unique.values(), key=lambda f: (f.severity, f.rule_id, f.event_ids))


def correlate(findings: Iterable[Finding], window_minutes: int = 30) -> list[dict[str, Any]]:
    """Group same-actor findings when their event-time ranges overlap the window."""
    if window_minutes < 1:
        raise ValueError("window_minutes must be at least 1")
    groups: dict[str, list[Finding]] = defaultdict(list)
    for finding in findings:
        groups[finding.actor].append(finding)

    incidents: list[dict[str, Any]] = []
    window = timedelta(minutes=window_minutes)
    for actor, actor_findings in sorted(groups.items()):
        ordered = sorted(
            actor_findings,
            key=lambda item: min(datetime.fromisoformat(ts) for ts in item.event_timestamps),
        )
        clusters: list[list[Finding]] = []
        for finding in ordered:
            times = [datetime.fromisoformat(ts) for ts in finding.event_timestamps]
            first_seen, last_seen = min(times), max(times)
            if not clusters:
                clusters.append([finding])
                continue
            prior_times = [
                datetime.fromisoformat(ts)
                for item in clusters[-1]
                for ts in item.event_timestamps
            ]
            cluster_last = max(prior_times)
            if first_seen - cluster_last <= window:
                clusters[-1].append(finding)
            else:
                clusters.append([finding])

        for cluster in clusters:
            ids = sorted({event_id for finding in cluster for event_id in finding.event_ids})
            times = [
                datetime.fromisoformat(ts)
                for finding in cluster
                for ts in finding.event_timestamps
            ]
            incidents.append({
                "incident_id": f"INC-{len(incidents) + 1:04d}",
                "actor": actor,
                "assets": sorted({finding.asset for finding in cluster}),
                "finding_count": len(cluster),
                "rule_ids": sorted({finding.rule_id for finding in cluster}),
                "event_ids": ids,
                "first_seen": min(times).isoformat(),
                "last_seen": max(times).isoformat(),
                "severity": "high" if any(f.severity in {"high", "critical"} for f in cluster) else "medium",
                "correlation_window_minutes": window_minutes,
                "status": "open",
            })
    return incidents
