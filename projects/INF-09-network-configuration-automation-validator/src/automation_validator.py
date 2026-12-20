"""Offline pre-flight validation for a constrained network change plan."""
import json
import sys
from pathlib import Path

ALLOWED_TASKS = {"backup_config", "validate_candidate", "apply_candidate", "verify_state"}

def validate(data):
    errors = []
    devices = data.get("devices", [])
    tasks = data.get("tasks", [])
    ids = [d.get("id") for d in devices]
    if not devices:
        errors.append("inventory must contain at least one device")
    if len(ids) != len(set(ids)):
        errors.append("device IDs must be unique")
    known = set(ids)
    for d in devices:
        for field in ("id", "hostname", "platform", "management_address"):
            if not d.get(field):
                errors.append(f"device missing {field}")
    if not data.get("change_id"):
        errors.append("change_id is required")
    if data.get("approval_status") != "approved":
        errors.append("change must be explicitly approved")
    if not tasks:
        errors.append("at least one task is required")
    for i, task in enumerate(tasks):
        if task.get("name") not in ALLOWED_TASKS:
            errors.append(f"task {i}: unsupported task")
        if task.get("device_id") not in known:
            errors.append(f"task {i}: unknown device reference")
    if data.get("approval_gate") is not True:
        errors.append("approval_gate must be true")
    return {"valid": not errors, "device_count": len(devices), "task_count": len(tasks), "errors": errors}

def main(path):
    result = validate(json.loads(Path(path).read_text(encoding="utf-8")))
    print(json.dumps(result, indent=2))
    return 0 if result["valid"] else 1

if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
