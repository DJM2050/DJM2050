"""Normalize one or more Falco or Tetragon JSON events into SEC-06 records."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .runtime_adapters import normalize_falco_event, normalize_tetragon_event


def main() -> int:
    parser = argparse.ArgumentParser(description="Normalize runtime telemetry offline.")
    parser.add_argument("--source", required=True, choices=("falco", "tetragon"))
    parser.add_argument("--input", required=True)
    parser.add_argument("--output")
    args = parser.parse_args()
    raw = json.loads(Path(args.input).read_text(encoding="utf-8"))
    records = raw if isinstance(raw, list) else [raw]
    normalizer = normalize_falco_event if args.source == "falco" else normalize_tetragon_event
    normalized = [normalizer(record) for record in records]
    rendered = json.dumps(normalized, indent=2, sort_keys=True)
    if args.output:
        target = Path(args.output)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
