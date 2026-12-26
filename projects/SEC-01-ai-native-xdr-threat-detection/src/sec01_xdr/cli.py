"""Command-line demonstration for SEC-01."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .engine import correlate, detect, load_jsonl
from .ledger import append_record, verify_ledger


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the SEC-01 synthetic XDR demonstration.")
    parser.add_argument("--input", required=True, help="Path to newline-delimited JSON events.")
    parser.add_argument("--ledger", default="artifacts/evidence-ledger.jsonl",
                        help="Path for the hash-chained evidence ledger.")
    args = parser.parse_args()

    events = load_jsonl(Path(args.input).read_text(encoding="utf-8"))
    findings = detect(events)
    incidents = correlate(findings)
    record = {
        "project": "SEC-01",
        "event_count": len(events),
        "findings": [finding.to_dict() for finding in findings],
        "incidents": incidents,
    }
    append_record(args.ledger, record)
    integrity = verify_ledger(args.ledger)
    print(json.dumps({
        "event_count": len(events),
        "finding_count": len(findings),
        "incident_count": len(incidents),
        "findings": record["findings"],
        "incidents": incidents,
        "ledger": integrity,
    }, indent=2))
    if not integrity["valid"]:
        raise SystemExit("Evidence ledger integrity verification failed")


if __name__ == "__main__":
    main()
