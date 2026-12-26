"""CLI for evaluating single or batched agent tool requests."""
import argparse
import json
from pathlib import Path

from .policy import authorize


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate agent tool requests against static policy.")
    parser.add_argument("--request", required=True, help="JSON file containing one request or an array")
    parser.add_argument("--output")
    args = parser.parse_args()
    payload = json.loads(Path(args.request).read_text(encoding="utf-8"))

    if isinstance(payload, list):
        result = {
            "evaluations": [authorize(item) for item in payload],
            "execution_enabled": False,
            "tool_invoked": False,
        }
    else:
        result = authorize(payload)

    rendered = json.dumps(result, indent=2, sort_keys=True)
    if args.output:
        target = Path(args.output)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
