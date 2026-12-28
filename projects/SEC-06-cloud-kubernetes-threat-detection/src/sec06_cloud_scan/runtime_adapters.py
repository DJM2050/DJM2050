"""Read-only normalizers for documented Falco JSON and Tetragon JSON events."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime
from typing import Any


class RuntimeAdapterError(ValueError):
    """Raised when a Falco or Tetragon event is malformed."""


def _required_text(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise RuntimeAdapterError(f"{label} must be non-empty text")
    return value.strip()


def _timestamp(value: Any) -> str:
    raw = _required_text(value, "event time")
    try:
        parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError as exc:
        raise RuntimeAdapterError("event time must be ISO-8601") from exc
    if parsed.tzinfo is None:
        raise RuntimeAdapterError("event time must include a timezone")
    return parsed.isoformat().replace("+00:00", "Z")


def _event_id(source: str, value: Any) -> str:
    if isinstance(value, str) and value.strip():
        return f"{source}:{value.strip()}"
    raise RuntimeAdapterError(f"{source} event identity is required")


def normalize_falco_event(raw: Any) -> dict[str, Any]:
    """Map one Falco JSON output record into SEC-06 normalized audit event."""
    if not isinstance(raw, dict):
        raise RuntimeAdapterError("Falco event must be an object")
    timestamp = _timestamp(raw.get("time"))
    rule = _required_text(raw.get("rule"), "rule")
    priority = _required_text(raw.get("priority"), "priority").casefold()
    hostname = _required_text(raw.get("hostname"), "hostname")
    fields = raw.get("output_fields")
    if not isinstance(fields, dict):
        raise RuntimeAdapterError("output_fields must be an object")
    process = str(fields.get("proc.name") or "unknown")
    parent = str(fields.get("proc.pname") or "unknown")
    namespace = str(fields.get("k8s.ns.name") or "")
    pod = str(fields.get("k8s.pod.name") or "")
    container_id = str(fields.get("container.id") or "")
    resource = f"{namespace}/{pod}" if namespace and pod else hostname
    severity = {
        "emergency": "critical", "alert": "critical", "critical": "critical",
        "error": "high", "warning": "medium", "notice": "low",
        "informational": "informational", "info": "informational", "debug": "informational",
    }.get(priority)
    if severity is None:
        raise RuntimeAdapterError(f"unsupported Falco priority: {priority}")
    source_id = raw.get("evt.num") or raw.get("event_id")
    if not source_id:
        source_id = hashlib.sha256(
            json.dumps(raw, sort_keys=True, separators=(",", ":")).encode("utf-8")
        ).hexdigest()[:24]
    return {
        "event_id": _event_id("falco", source_id),
        "timestamp": timestamp,
        "source": "falco_runtime",
        "kind": "runtime_process",
        "action": "falco_alert",
        "identity": str(fields.get("user.name") or "unknown"),
        "resource": resource,
        "attributes": {
            "rule_name": rule,
            "priority": priority,
            "severity": severity,
            "process_name": process,
            "parent_process": parent,
            "command_line": str(fields.get("proc.cmdline") or ""),
            "container_id": container_id,
            "namespace": namespace,
            "pod_name": pod,
            "host": hostname,
            "tags": raw.get("tags") if isinstance(raw.get("tags"), list) else [],
            "output": str(raw.get("output") or ""),
        },
    }


def normalize_tetragon_event(raw: Any) -> dict[str, Any]:
    """Map one Tetragon process_exec JSON event into SEC-06 normalized form."""
    if not isinstance(raw, dict):
        raise RuntimeAdapterError("Tetragon event must be an object")
    event = raw.get("process_exec")
    if not isinstance(event, dict):
        raise RuntimeAdapterError("only Tetragon process_exec events are supported")
    process = event.get("process")
    if not isinstance(process, dict):
        raise RuntimeAdapterError("process_exec.process must be an object")
    timestamp = _timestamp(raw.get("time") or process.get("start_time"))
    exec_id = _required_text(process.get("exec_id"), "process.exec_id")
    binary = _required_text(process.get("binary"), "process.binary")
    pid = process.get("pid")
    if isinstance(pid, bool) or not isinstance(pid, int) or pid <= 0:
        raise RuntimeAdapterError("process.pid must be a positive integer")
    node = _required_text(raw.get("node_name"), "node_name")
    pod = process.get("pod") if isinstance(process.get("pod"), dict) else {}
    container = pod.get("container") if isinstance(pod.get("container"), dict) else {}
    namespace = str(pod.get("namespace") or "")
    pod_name = str(pod.get("name") or "")
    container_id = str(container.get("id") or "")
    resource = f"{namespace}/{pod_name}" if namespace and pod_name else node
    uid = process.get("uid")
    if isinstance(uid, bool) or not isinstance(uid, int) or uid < 0:
        raise RuntimeAdapterError("process.uid must be a non-negative integer")
    return {
        "event_id": _event_id("tetragon", exec_id),
        "timestamp": timestamp,
        "source": "tetragon_runtime",
        "kind": "runtime_process",
        "action": "process_exec",
        "identity": f"uid:{uid}",
        "resource": resource,
        "attributes": {
            "process_binary": binary,
            "process_name": binary.replace("\\", "/").rstrip("/").split("/")[-1],
            "process_arguments": str(process.get("arguments") or ""),
            "process_pid": pid,
            "process_exec_id": exec_id,
            "parent_exec_id": str(process.get("parent_exec_id") or ""),
            "container_id": container_id,
            "container_name": str(container.get("name") or ""),
            "container_image": str((container.get("image") or {}).get("name") or "") if isinstance(container.get("image"), dict) else "",
            "namespace": namespace,
            "pod_name": pod_name,
            "node_name": node,
        },
    }
