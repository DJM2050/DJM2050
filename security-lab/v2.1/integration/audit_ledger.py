#!/usr/bin/env python3
"""Append and verify a local hash-chained SOC decision audit ledger.

Single-writer local prototype only. Use a separately managed immutable remote
sink for production; a local hash chain detects edits but cannot prevent an
administrator from rewriting the entire file.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path
from typing import Any


GENESIS = "0" * 64
REQUIRED = (
    "event_type", "case_id", "analyst_id", "decision", "reason",
    "source_event_ids", "workflow_version", "occurred_at",
)


class AuditError(ValueError):
    pass


def _canonical(value: dict[str, Any]) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def verify_ledger(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {"valid": True, "records": 0, "last_hash": GENESIS}
    previous = GENESIS
    count = 0
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
        for number, line in enumerate(lines, start=1):
            record = json.loads(line)
            if not isinstance(record, dict):
                raise AuditError(f"line {number}: record must be an object")
            supplied_hash = record.pop("record_hash", None)
            if record.get("sequence") != number:
                raise AuditError(f"line {number}: sequence mismatch")
            if record.get("previous_hash") != previous:
                raise AuditError(f"line {number}: previous hash mismatch")
            calculated = hashlib.sha256(_canonical(record)).hexdigest()
            if supplied_hash != calculated:
                raise AuditError(f"line {number}: record hash mismatch")
            previous = supplied_hash
            count += 1
    except (OSError, json.JSONDecodeError) as exc:
        raise AuditError(f"cannot read audit ledger: {exc}") from exc
    return {"valid": True, "records": count, "last_hash": previous}


def append_record(path: Path, record: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(record, dict):
        raise AuditError("audit record must be an object")
    missing = [key for key in REQUIRED if key not in record]
    if missing:
        raise AuditError("missing audit fields: " + ", ".join(missing))
    if not isinstance(record["source_event_ids"], list) or not record["source_event_ids"]:
        raise AuditError("source_event_ids must be a non-empty array")
    if not all(isinstance(record[key], str) and record[key].strip()
               for key in REQUIRED if key != "source_event_ids"):
        raise AuditError("audit identity and decision fields must be non-empty strings")

    state = verify_ledger(path)
    entry = {
        "sequence": state["records"] + 1,
        "previous_hash": state["last_hash"],
        **record,
    }
    entry["record_hash"] = hashlib.sha256(_canonical(entry)).hexdigest()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry, sort_keys=True, ensure_ascii=False) + "\n")
        handle.flush()
        os.fsync(handle.fileno())
    return entry


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    verify = sub.add_parser("verify")
    verify.add_argument("--ledger", type=Path, required=True)
    append = sub.add_parser("append")
    append.add_argument("--ledger", type=Path, required=True)
    append.add_argument("--record", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.command == "verify":
            result = verify_ledger(args.ledger)
        else:
            record = json.loads(args.record.read_text(encoding="utf-8"))
            result = append_record(args.ledger, record)
    except (OSError, json.JSONDecodeError, AuditError) as exc:
        print(f"audit ledger error: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
