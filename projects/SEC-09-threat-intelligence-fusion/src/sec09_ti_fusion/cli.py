"""CLI for local threat-intelligence indicator fusion."""
import argparse
import json
from pathlib import Path

from .engine import fuse


def main() -> int:
    parser = argparse.ArgumentParser(description="Fuse local indicators and enrich supplied observables.")
    parser.add_argument("--input", required=True)
    parser.add_argument("--output")
    args = parser.parse_args()
    payload = json.loads(Path(args.input).read_text(encoding="utf-8"))
    result = fuse(payload)
    rendered = json.dumps(result, indent=2, sort_keys=True)
    if args.output:
        target = Path(args.output)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
