"""Read-only endpoint snapshot triage and evidence manifest.

Consumes an explicitly supplied JSON snapshot. It does not query a host,
execute commands, collect remotely, alter files, or perform response actions.
"""
from __future__ import annotations

import argparse
import hashlib
import ipaddress
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

SHA256 = re.compile(r"^[a-fA-F0-9]{64}$")
WEB_PARENTS = {"nginx", "apache", "apache2", "httpd", "php-fpm", "w3wp", "tomcat"}
INTERPRETERS = {"sh", "bash", "dash", "zsh", "python", "python3", "perl", "powershell", "pwsh", "cmd"}
WRITABLE_MARKERS = (
    "\\tmp\\", "\\var\\tmp\\", "\\dev\\shm\\",
    "\\appdata\\local\\temp\\", "\\users\\public\\",
)
MAX_SNAPSHOT_BYTES = 5 * 1024 * 1024


class SnapshotError(ValueError):
    """Raised when a snapshot violates the read-only evidence contract."""


def _text(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise SnapshotError(f"{label} must be non-empty text")
    return value.strip()


def _timestamp(value: Any) -> str:
    raw = _text(value, "collected_at")
    try:
        parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError as exc:
        raise SnapshotError("collected_at must be ISO-8601") from exc
    if parsed.tzinfo is None:
        raise SnapshotError("collected_at must include a timezone")
    return parsed.isoformat().replace("+00:00", "Z")


def _canonical_hash(value: Any) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def _path_is_writable(path: str) -> bool:
    normalized = path.replace("/", "\\").casefold()
    return any(marker in normalized for marker in WRITABLE_MARKERS)


def _base_name(path_or_name: str) -> str:
    return path_or_name.replace("\\", "/").rstrip("/").split("/")[-1].casefold()


def _validate_records(snapshot: dict[str, Any], key: str, required: tuple[str, ...]) -> list[dict[str, Any]]:
    records = snapshot.get(key, [])
    if not isinstance(records, list):
        raise SnapshotError(f"{key} must be an array")
    seen: set[str] = set()
    for index, record in enumerate(records):
        if not isinstance(record, dict):
            raise SnapshotError(f"{key}[{index}] must be an object")
        for field in required:
            if field not in record:
                raise SnapshotError(f"{key}[{index}] is missing {field}")
        record_id = _text(record.get("record_id"), f"{key}[{index}].record_id")
        if record_id in seen:
            raise SnapshotError(f"duplicate record_id in {key}: {record_id}")
        seen.add(record_id)
    return records


def validate_snapshot(snapshot: Any) -> dict[str, Any]:
    if not isinstance(snapshot, dict):
        raise SnapshotError("snapshot must be a JSON object")
    snapshot_id = _text(snapshot.get("snapshot_id"), "snapshot_id")
    collected_at = _timestamp(snapshot.get("collected_at"))
    collector = snapshot.get("collector")
    if not isinstance(collector, dict):
        raise SnapshotError("collector must be an object")
    collector_name = _text(collector.get("name"), "collector.name")
    collector_version = _text(collector.get("version"), "collector.version")
    host = snapshot.get("host")
    if not isinstance(host, dict):
        raise SnapshotError("host must be an object")
    hostname = _text(host.get("hostname"), "host.hostname")
    platform = _text(host.get("platform"), "host.platform")
    host_id = _text(host.get("host_id"), "host.host_id")

    processes = _validate_records(snapshot, "processes", ("record_id", "pid", "name", "path", "parent_name"))
    services = _validate_records(snapshot, "services", ("record_id", "name", "image_path"))
    autoruns = _validate_records(snapshot, "autoruns", ("record_id", "location", "path", "signer_status"))
    connections = _validate_records(snapshot, "network_connections", ("record_id", "process_name", "remote_ip", "remote_port", "protocol"))
    all_record_ids = [record["record_id"] for group in (processes, services, autoruns, connections) for record in group]
    if len(all_record_ids) != len(set(all_record_ids)):
        raise SnapshotError("record_id values must be unique across all evidence categories")

    for process in processes:
        if isinstance(process["pid"], bool) or not isinstance(process["pid"], int) or process["pid"] <= 0:
            raise SnapshotError("process pid must be a positive integer")
        if process.get("sha256") is not None and not SHA256.fullmatch(str(process["sha256"])):
            raise SnapshotError(f"invalid process SHA-256: {process['record_id']}")
        _text(process["name"], "process.name")
        _text(process["path"], "process.path")
        _text(process["parent_name"], "process.parent_name")
    for service in services:
        _text(service["name"], "service.name")
        _text(service["image_path"], "service.image_path")
    for autorun in autoruns:
        _text(autorun["location"], "autorun.location")
        _text(autorun["path"], "autorun.path")
        if autorun["signer_status"] not in {"signed", "unsigned", "unknown"}:
            raise SnapshotError("autorun signer_status must be signed, unsigned or unknown")
    for connection in connections:
        try:
            ipaddress.ip_address(connection["remote_ip"])
        except (ValueError, TypeError) as exc:
            raise SnapshotError(f"invalid remote IP: {connection['record_id']}") from exc
        if isinstance(connection["remote_port"], bool) or not isinstance(connection["remote_port"], int) or not 1 <= connection["remote_port"] <= 65535:
            raise SnapshotError("remote_port must be an integer from 1 to 65535")
        if str(connection["protocol"]).lower() not in {"tcp", "udp"}:
            raise SnapshotError("network protocol must be tcp or udp")

    return {
        "snapshot_id": snapshot_id,
        "collected_at": collected_at,
        "collector": {"name": collector_name, "version": collector_version},
        "host": {"host_id": host_id, "hostname": hostname, "platform": platform},
        "processes": processes,
        "services": services,
        "autoruns": autoruns,
        "network_connections": connections,
    }


def triage(snapshot: Any) -> dict[str, Any]:
    normalized = validate_snapshot(snapshot)
    findings: list[dict[str, Any]] = []
    all_records = (
        [("processes", item) for item in normalized["processes"]]
        + [("services", item) for item in normalized["services"]]
        + [("autoruns", item) for item in normalized["autoruns"]]
        + [("network_connections", item) for item in normalized["network_connections"]]
    )
    manifest = [
        {"category": category, "record_id": record["record_id"], "sha256": _canonical_hash(record)}
        for category, record in all_records
    ]
    evidence_index = {(item["category"], item["record_id"]): item for item in manifest}

    def emit(rule_id: str, severity: str, title: str, rationale: str,
             category: str, record: dict[str, Any]) -> None:
        reference = evidence_index[(category, record["record_id"])]
        finding_id = "EP-" + hashlib.sha256(
            (rule_id + "|" + reference["sha256"]).encode("utf-8")
        ).hexdigest()[:16]
        findings.append({
            "finding_id": finding_id,
            "rule_id": rule_id,
            "severity": severity,
            "title": title,
            "rationale": rationale,
            "evidence": [reference],
        })

    for process in normalized["processes"]:
        parent = _base_name(str(process["parent_name"]))
        name = _base_name(str(process["name"]))
        if parent in WEB_PARENTS and name in INTERPRETERS:
            emit(
                "EP-PROC-001", "high", "Interpreter launched by a web-facing process",
                f"{parent} spawned {name}; validate request context, process ancestry and application logs.",
                "processes", process,
            )
        if _path_is_writable(str(process["path"])):
            emit(
                "EP-PROC-002", "medium", "Process image in a user-writable temporary location",
                "Executable path is under a commonly user-writable temporary directory; verify signer, hash and deployment context.",
                "processes", process,
            )

    for service in normalized["services"]:
        if _path_is_writable(str(service["image_path"])):
            emit(
                "EP-SVC-001", "high", "Service image in a user-writable location",
                "Service image path references a commonly user-writable temporary directory; validate installation owner and binary provenance.",
                "services", service,
            )

    for autorun in normalized["autoruns"]:
        if autorun["signer_status"] == "unsigned":
            emit(
                "EP-AUTORUN-001", "medium", "Unsigned autorun entry",
                "An autorun entry is marked unsigned by the supplied snapshot; verify signer policy, file hash and publisher.",
                "autoruns", autorun,
            )

    manifest = sorted(manifest, key=lambda item: (item["category"], item["record_id"]))
    snapshot_hash = _canonical_hash(normalized)
    return {
        "schema_version": "bari-endpoint-triage/v1",
        "snapshot_id": normalized["snapshot_id"],
        "snapshot_sha256": snapshot_hash,
        "collected_at": normalized["collected_at"],
        "collector": normalized["collector"],
        "host": normalized["host"],
        "inventory_counts": {
            "processes": len(normalized["processes"]),
            "services": len(normalized["services"]),
            "autoruns": len(normalized["autoruns"]),
            "network_connections": len(normalized["network_connections"]),
        },
        "evidence_manifest": manifest,
        "finding_count": len(findings),
        "findings": sorted(findings, key=lambda item: (item["severity"], item["rule_id"], item["finding_id"])),
        "execution_policy": {
            "mode": "offline_snapshot_triage",
            "remote_collection": False,
            "commands_executed": False,
            "network_actions": False,
            "file_changes": False,
            "automated_response": False,
        },
        "limitations": [
            "Findings are triage signals, not proof of compromise.",
            "Evidence hashes establish integrity of supplied records, not authenticity of the collector or host.",
            "No live endpoint query, remote collection, malware scan or response action is performed.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Triage a supplied endpoint JSON snapshot without host access.")
    parser.add_argument("snapshot", type=Path, help="Path to an authorized or synthetic JSON snapshot")
    parser.add_argument("--output", type=Path, help="Optional JSON report output path")
    args = parser.parse_args()
    try:
        raw = args.snapshot.read_bytes()
        if len(raw) > MAX_SNAPSHOT_BYTES:
            raise SnapshotError(f"snapshot exceeds {MAX_SNAPSHOT_BYTES} byte input limit")
        snapshot = json.loads(raw.decode("utf-8"))
        result = triage(snapshot)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, SnapshotError) as exc:
        print(f"endpoint triage failed: {exc}", file=sys.stderr)
        return 1
    rendered = json.dumps(result, indent=2, sort_keys=True)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
