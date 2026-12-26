"""Command-line entry point."""
import argparse
import json
from pathlib import Path

from .engine import assess, load_incident


def main() -> None:
    parser = argparse.ArgumentParser(description="SEC-03 evidence-grounded SOC copilot")
    parser.add_argument("--input", required=True, help="Incident JSON file")
    parser.add_argument("--output", help="Optional JSON report path")
    args = parser.parse_args()

    payload = json.loads(Path(args.input).read_text(encoding="utf-8"))
    report = assess(load_incident(payload))
    rendered = json.dumps(report, indent=2, ensure_ascii=False)
    if args.output:
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        Path(args.output).write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
