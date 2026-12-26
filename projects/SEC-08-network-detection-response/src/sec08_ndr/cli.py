"""CLI for offline Zeek/Suricata telemetry analysis."""
import argparse
import json
from pathlib import Path

from .engine import analyze


def main() -> int:
    parser = argparse.ArgumentParser(description="Normalize and correlate local Zeek/Suricata-style events.")
    parser.add_argument("--input", required=True)
    parser.add_argument("--output")
    args = parser.parse_args()
    events = json.loads(Path(args.input).read_text(encoding="utf-8"))
    result = analyze(events)
    rendered = json.dumps(result, indent=2, sort_keys=True)
    if args.output:
        target = Path(args.output)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
