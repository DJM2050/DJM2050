"""Command-line interface for offline SEC-04 rule replay."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .engine import load_rule, replay


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate and replay one Sigma-style rule offline.")
    parser.add_argument("--rule", required=True, help="Path to YAML detection rule")
    parser.add_argument("--events", required=True, help="Path to JSON array of normalized events")
    parser.add_argument("--output", help="Optional JSON output path")
    args = parser.parse_args()

    rule = load_rule(Path(args.rule).read_text(encoding="utf-8"))
    events = json.loads(Path(args.events).read_text(encoding="utf-8"))
    if not isinstance(events, list):
        parser.error("events JSON must be an array")
    result = replay(rule, events)
    rendered = json.dumps(result, indent=2, sort_keys=True)
    if args.output:
        target = Path(args.output)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
