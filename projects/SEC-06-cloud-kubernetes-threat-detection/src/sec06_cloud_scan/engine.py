"""Offline policy checks for normalized cloud and Kubernetes audit events."""
from __future__ import annotations

from datetime import datetime
from typing import Any


class EventError(ValueError):
    """Raised when supplied telemetry violates the normalized event contract."""


def validate_events(events: Any) -> list[dict[str, Any]]:
    if not isinstance(events, list):
        raise EventError("Events must be a JSON array")
    seen: set[str] = set()
    for index, event in enumerate(events):
        if not isinstance(event, dict):
            raise EventError(f"Event {index} must be an object")
        for field in ("event_id", "timestamp", "source", "kind", "action", "identity", "resource"):
            if not isinstance(event.get(field), str) or not event[field].strip():
                raise EventError(f"Event {index} requires non-empty {field}")
        if event["event_id"] in seen:
            raise EventError("event_id values must be unique")
        seen.add(event["event_id"])
        if event["source"] not in {"kubernetes_audit", "cloud_audit", "falco_runtime", "tetragon_runtime"}:
            raise EventError(f"Event {index} has unsupported source")
        try:
            dt = datetime.fromisoformat(event["timestamp"].replace("Z", "+00:00"))
        except ValueError as exc:
            raise EventError(f"Event {index} has invalid timestamp") from exc
        if dt.tzinfo is None:
            raise EventError(f"Event {index} timestamp must include a timezone")
        if not isinstance(event.get("attributes", {}), dict):
            raise EventError(f"Event {index} attributes must be an object")
    return events


def _detect(event: dict[str, Any]) -> list[dict[str, str]]:
    attrs = event.get("attributes", {})
    kind = event["kind"].casefold()
    action = event["action"].casefold()
    identity = event["identity"].casefold()
    resource = event["resource"].casefold()
    findings = []

    def add(rule_id: str, title: str, severity: str, rationale: str, recommendation: str) -> None:
        findings.append({
            "rule_id": rule_id,
            "title": title,
            "severity": severity,
            "rationale": rationale,
            "recommendation": recommendation,
        })

    if kind == "runtime_process":
        process_name = str(attrs.get("process_name") or "").casefold()
        process_binary = str(attrs.get("process_binary") or "").replace("\\\\", "/").casefold()
        parent_process = str(attrs.get("parent_process") or "").casefold()
        container_id = str(attrs.get("container_id") or "")
        if process_name in {"sh", "bash", "dash", "zsh", "powershell", "pwsh"} and container_id:
            add("RUNTIME-001", "Shell or interpreter execution in a container", "high",
                "Runtime telemetry reports a shell/interpreter process in a container context.",
                "Validate workload owner, parent process, command line and approved debugging activity.")
        if any(marker in process_binary for marker in ("/tmp/", "/var/tmp/", "/dev/shm/")):
            add("RUNTIME-002", "Process image in a temporary filesystem path", "medium",
                "Runtime telemetry reports a process binary under a temporary filesystem path.",
                "Validate binary provenance, image contents and workload deployment context.")
        if parent_process in {"nginx", "apache", "apache2", "httpd", "php-fpm"} and process_name in {"sh", "bash", "python", "python3", "perl"}:
            add("RUNTIME-003", "Web-facing process spawned an interpreter", "high",
                "Runtime telemetry reports an interpreter launched by a web-facing process.",
                "Review request logs, process ancestry and application behavior.")
    if kind == "pod" and attrs.get("privileged") is True:
        add("K8S-001", "Privileged container declared", "critical",
            "Pod audit metadata declares a privileged container.",
            "Review the workload owner and remove privileged execution unless formally approved.")
    if resource in {"clusterrolebinding", "rolebinding"} and str(attrs.get("role", "")).casefold() == "cluster-admin":
        add("K8S-002", "Cluster-admin role binding", "critical",
            "A role binding references the cluster-admin role.",
            "Verify the request, subject and change record; reduce privileges where possible.")
    if identity == "system:anonymous" and action in {"get", "list", "watch"}:
        add("K8S-003", "Anonymous Kubernetes API read", "high",
            "An anonymous identity performed a Kubernetes API read operation.",
            "Review API server exposure and anonymous authentication policy.")
    if kind in {"storage_bucket", "object_storage"} and attrs.get("public_access") is True:
        add("CLOUD-001", "Public object storage access", "high",
            "Cloud audit metadata marks the storage resource as publicly accessible.",
            "Validate intended exposure and apply least-privilege bucket or container policy.")
    if kind in {"security_group", "firewall_rule"} and attrs.get("ingress_open_to_world") is True:
        add("CLOUD-002", "Internet-wide ingress rule", "high",
            "Cloud audit metadata indicates an ingress rule open to all IPv4 sources.",
            "Confirm the required source ranges and replace broad exposure with scoped rules.")
    return findings


def analyze(events: Any) -> dict[str, Any]:
    records = validate_events(events)
    detections = []
    for event in records:
        for finding in _detect(event):
            detections.append({
                **finding,
                "event_id": event["event_id"],
                "timestamp": event["timestamp"],
                "source": event["source"],
                "identity": event["identity"],
                "resource": event["resource"],
            })
    severities = {"critical": 4, "high": 3, "medium": 2, "low": 1}
    return {
        "events_examined": len(records),
        "detection_count": len(detections),
        "severity_summary": {
            level: sum(item["severity"] == level for item in detections)
            for level in ("critical", "high", "medium", "low")
        },
        "detections": detections,
        "policy": {
            "mode": "offline_audit_analysis",
            "cloud_or_cluster_connections": False,
            "configuration_changes": False,
            "response_actions_executed": False,
        },
        "disclaimer": "Findings are rule-based indicators on supplied records, not proof of compromise or misconfiguration without contextual review.",
    }
