"""CLI for evaluating a single agent tool request."""
import argparse
import json
from pathlib import Path

from .policy import authorize


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate an agent tool request against static policy.")
    parser.add_argument("--request", required=True, help="JSON file containing one request")
    parser.add_argument("--output")
    args = parser.parse_args()
    request = json.loads(Path(args.request).read_text(encoding="utf-8"))
    result = authorize(request)
    rendered = json.dumps(result, indent=2, sort_keys=True)
    if args.output:
        target = Path(args.output)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 0 if result["decision"] in {"allow_read_only", "requires_human_approval"} else 2


if __name__ == "__main__":
    raise SystemExit(main())
