"""Append-only SHA-256 hash-chain ledger for prototype evidence integrity."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

GENESIS = "0" * 64


def canonical_json(value: dict[str, Any]) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def append_record(path: str | Path, payload: dict[str, Any]) -> dict[str, Any]:
    ledger_path = Path(path)
    previous_hash = GENESIS
    if ledger_path.exists():
        verification = verify_ledger(ledger_path)
        if not verification["valid"]:
            raise ValueError("Refusing to append to an invalid evidence ledger")
        previous_hash = verification["last_hash"]

    record = {
        "sequence": 1 if previous_hash == GENESIS else verification["records"] + 1,
        "previous_hash": previous_hash,
        "payload": payload,
    }
    record["record_hash"] = hashlib.sha256(canonical_json(record).encode("utf-8")).hexdigest()
    ledger_path.parent.mkdir(parents=True, exist_ok=True)
    with ledger_path.open("a", encoding="utf-8") as stream:
        stream.write(canonical_json(record) + "\n")
    return record


def verify_ledger(path: str | Path) -> dict[str, Any]:
    ledger_path = Path(path)
    if not ledger_path.exists():
        return {"valid": True, "records": 0, "last_hash": GENESIS, "error": None}

    previous_hash = GENESIS
    count = 0
    try:
        for line_number, line in enumerate(ledger_path.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            record = json.loads(line)
            supplied_hash = record.pop("record_hash")
            if record.get("previous_hash") != previous_hash:
                raise ValueError(f"previous_hash mismatch at line {line_number}")
            expected_hash = hashlib.sha256(canonical_json(record).encode("utf-8")).hexdigest()
            if supplied_hash != expected_hash:
                raise ValueError(f"record hash mismatch at line {line_number}")
            previous_hash = supplied_hash
            count += 1
    except (ValueError, KeyError, json.JSONDecodeError) as exc:
        return {"valid": False, "records": count, "last_hash": previous_hash, "error": str(exc)}
    return {"valid": True, "records": count, "last_hash": previous_hash, "error": None}
