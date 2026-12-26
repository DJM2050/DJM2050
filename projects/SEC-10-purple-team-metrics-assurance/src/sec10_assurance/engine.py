"""Metrics and assurance calculations over declared validation evidence."""
from __future__ import annotations

from datetime import datetime
import re
from typing import Any


TECHNIQUE_RE = re.compile(r"^T\d{4}(?:\.\d{3})?$")
SLA_HOURS = {"critical": 24, "high": 72, "medium": 168, "low": 720}


class AssuranceError(ValueError):
    """Raised when assurance input does not meet the report contract."""


def _time(value: Any, label: str) -> datetime:
    if not isinstance(value, str):
        raise AssuranceError(f"{label} must be an ISO-8601 timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise AssuranceError(f"{label} is invalid") from exc
    if parsed.tzinfo is None:
        raise AssuranceError(f"{label} must include a timezone")
    return parsed


def build_report(payload: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise AssuranceError("Input must be an object")
    as_of = _time(payload.get("as_of"), "as_of")
    techniques = payload.get("technique_catalog")
    evaluations = payload.get("evaluations")
    findings = payload.get("findings")
    if not isinstance(techniques, list) or not techniques:
        raise AssuranceError("technique_catalog must be a non-empty array")
    if any(not isinstance(t, str) or not TECHNIQUE_RE.fullmatch(t) for t in techniques):
        raise AssuranceError("technique_catalog contains an invalid technique ID")
    if len(set(techniques)) != len(techniques):
        raise AssuranceError("technique_catalog values must be unique")
    if not isinstance(evaluations, list) or not evaluations:
        raise AssuranceError("evaluations must be a non-empty array")
    if not isinstance(findings, list):
        raise AssuranceError("findings must be an array")

    test_ids: set[str] = set()
    tested: set[str] = set()
    tp = tn = fp = fn = 0
    for index, item in enumerate(evaluations):
        if not isinstance(item, dict):
            raise AssuranceError(f"Evaluation {index} must be an object")
        for key in ("test_id", "technique_id", "expected_detection", "observed_detection", "evidence_event_ids"):
            if key not in item:
                raise AssuranceError(f"Evaluation {index} is missing {key}")
        test_id = item["test_id"]
        if not isinstance(test_id, str) or not test_id or test_id in test_ids:
            raise AssuranceError("test_id values must be non-empty and unique")
        test_ids.add(test_id)
        technique = item["technique_id"]
        if technique not in techniques:
            raise AssuranceError(f"Evaluation technique {technique} is not in technique_catalog")
        tested.add(technique)
        expected = item["expected_detection"]
        observed = item["observed_detection"]
        if not isinstance(expected, bool) or not isinstance(observed, bool):
            raise AssuranceError("Detection expectation and observation must be boolean")
        evidence = item["evidence_event_ids"]
        if not isinstance(evidence, list) or any(not isinstance(e, str) for e in evidence):
            raise AssuranceError("evidence_event_ids must be a list of strings")
        if expected and observed:
            tp += 1
        elif not expected and not observed:
            tn += 1
        elif not expected and observed:
            fp += 1
        else:
            fn += 1

    resolved_hours = []
    open_findings = 0
    sla_breaches = []
    finding_ids: set[str] = set()
    for index, finding in enumerate(findings):
        if not isinstance(finding, dict):
            raise AssuranceError(f"Finding {index} must be an object")
        finding_id = finding.get("finding_id")
        severity = finding.get("severity")
        status = finding.get("status")
        if not isinstance(finding_id, str) or not finding_id or finding_id in finding_ids:
            raise AssuranceError("finding_id values must be non-empty and unique")
        finding_ids.add(finding_id)
        if severity not in SLA_HOURS:
            raise AssuranceError(f"Finding {finding_id} has unsupported severity")
        if status not in {"open", "resolved"}:
            raise AssuranceError(f"Finding {finding_id} status must be open or resolved")
        opened = _time(finding.get("opened_at"), f"{finding_id}.opened_at")
        if opened > as_of:
            raise AssuranceError(f"Finding {finding_id} opens after as_of")
        if status == "resolved":
            closed = _time(finding.get("closed_at"), f"{finding_id}.closed_at")
            elapsed = (closed - opened).total_seconds() / 3600
            if elapsed < 0 or closed > as_of:
                raise AssuranceError(f"Finding {finding_id} has invalid closed_at")
            resolved_hours.append(elapsed)
        else:
            open_findings += 1
            elapsed = (as_of - opened).total_seconds() / 3600
        target = SLA_HOURS[severity]
        if elapsed > target:
            sla_breaches.append({
                "finding_id": finding_id,
                "severity": severity,
                "elapsed_hours": round(elapsed, 2),
                "target_hours": target,
                "status": status,
            })

    total_tests = len(evaluations)
    passed = tp + tn
    precision = tp / (tp + fp) if tp + fp else None
    recall = tp / (tp + fn) if tp + fn else None
    return {
        "as_of": as_of.isoformat(),
        "metrics": {
            "validation_tests": total_tests,
            "validation_pass_rate": round(passed / total_tests, 4),
            "true_positives": tp,
            "true_negatives": tn,
            "false_positives": fp,
            "false_negatives": fn,
            "precision": round(precision, 4) if precision is not None else None,
            "recall": round(recall, 4) if recall is not None else None,
            "techniques_tested": len(tested),
            "technique_catalog_size": len(techniques),
            "technique_coverage": round(len(tested) / len(techniques), 4),
            "open_findings": open_findings,
            "resolved_findings": len(resolved_hours),
            "mean_time_to_remediate_hours": round(sum(resolved_hours) / len(resolved_hours), 2) if resolved_hours else None,
            "sla_breach_count": len(sla_breaches),
        },
        "techniques_covered": sorted(tested),
        "techniques_not_tested": sorted(set(techniques) - tested),
        "sla_breaches": sla_breaches,
        "evidence_policy": {
            "source": "caller_supplied_validation_records",
            "synthetic_sample_data": True,
            "production_assurance_claim": False,
            "response_actions_executed": False,
        },
        "disclaimer": "Metrics describe the supplied evaluation dataset only. They are not evidence of organization-wide control effectiveness or production SOC performance.",
    }
