"""Deterministic investigation core; no model or external service is required."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any


@dataclass(frozen=True)
class Evidence:
    evidence_id: str
    timestamp: str
    source: str
    event_type: str
    severity: str
    summary: str
    entity: str
    outcome: str = "unknown"


@dataclass(frozen=True)
class Incident:
    incident_id: str
    title: str
    description: str
    evidence: tuple[Evidence, ...]


@dataclass(frozen=True)
class Recommendation:
    action: str
    rationale: str
    approval_required: bool = True
    execution_enabled: bool = False


def _parse_time(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("Evidence timestamps must include a timezone")
    return parsed.astimezone(timezone.utc)


def load_incident(payload: dict[str, Any]) -> Incident:
    required = ("incident_id", "title", "description", "evidence")
    missing = [key for key in required if key not in payload]
    if missing:
        raise ValueError(f"Missing incident fields: {', '.join(missing)}")
    if not isinstance(payload["evidence"], list) or not payload["evidence"]:
        raise ValueError("Incident must contain at least one evidence record")

    evidence: list[Evidence] = []
    seen: set[str] = set()
    for item in payload["evidence"]:
        record = Evidence(**item)
        if not record.evidence_id or record.evidence_id in seen:
            raise ValueError("Evidence IDs must be non-empty and unique")
        seen.add(record.evidence_id)
        _parse_time(record.timestamp)
        if record.severity not in {"info", "low", "medium", "high", "critical"}:
            raise ValueError(f"Unsupported severity: {record.severity}")
        evidence.append(record)
    evidence.sort(key=lambda item: _parse_time(item.timestamp))
    return Incident(
        incident_id=str(payload["incident_id"]),
        title=str(payload["title"]),
        description=str(payload["description"]),
        evidence=tuple(evidence),
    )


def assess(incident: Incident) -> dict[str, Any]:
    """Create a deterministic, traceable assessment; score is a heuristic, not probability."""
    weights = {"info": 0, "low": 5, "medium": 12, "high": 22, "critical": 30}
    score = min(100, sum(weights[item.severity] for item in incident.evidence))
    if any(item.severity == "critical" for item in incident.evidence):
        priority = "critical"
    elif score >= 45:
        priority = "high"
    elif score >= 20:
        priority = "medium"
    else:
        priority = "low"

    sources = sorted({item.source for item in incident.evidence})
    entities = sorted({item.entity for item in incident.evidence})
    times = [_parse_time(item.timestamp) for item in incident.evidence]
    recommendations: list[Recommendation] = [
        Recommendation(
            action="Validate the affected identity and asset with the system owner.",
            rationale="Confirm business context before interpreting the activity as malicious.",
        ),
        Recommendation(
            action="Preserve source telemetry and record analyst decisions in the case.",
            rationale="Maintain traceability and support subsequent incident review.",
        ),
    ]
    types = {item.event_type.lower() for item in incident.evidence}
    if "authentication" in types or "identity" in types:
        recommendations.append(Recommendation(
            action="Review recent authentication history and privileged-session activity.",
            rationale="Identity-related evidence is present in this incident.",
        ))
    if "network" in types or "connection" in types:
        recommendations.append(Recommendation(
            action="Correlate network telemetry with the affected host and time window.",
            rationale="Network or connection evidence is present in this incident.",
        ))

    evidence_refs = [
        {"evidence_id": item.evidence_id, "source": item.source,
         "timestamp": item.timestamp, "summary": item.summary}
        for item in incident.evidence
    ]
    return {
        "incident_id": incident.incident_id,
        "title": incident.title,
        "assessment": (
            f"{len(incident.evidence)} evidence records from {len(sources)} source(s) "
            f"affect {len(entities)} distinct entity/entities. "
            f"Observed window: {times[0].isoformat()} to {times[-1].isoformat()}."
        ),
        "priority": priority,
        "heuristic_score": score,
        "score_disclaimer": "Heuristic triage aid; not a probability or confirmed compromise verdict.",
        "evidence": evidence_refs,
        "entities": entities,
        "sources": sources,
        "recommendations": [asdict(item) for item in recommendations],
        "response_policy": {
            "mode": "recommend_only",
            "execution_enabled": False,
            "human_approval_required": True,
        },
    }
