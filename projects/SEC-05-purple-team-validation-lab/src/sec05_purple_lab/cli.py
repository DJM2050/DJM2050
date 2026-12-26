"""CLI for synthetic-only purple-team validation."""
import argparse
import json
from pathlib import Path

from .engine import run_validation


def main() -> int:
    parser = argparse.ArgumentParser(description="Run synthetic purple-team detection assertions.")
    parser.add_argument("--scenario", required=True)
    parser.add_argument("--rules", required=True)
    parser.add_argument("--output")
    args = parser.parse_args()
    scenario = json.loads(Path(args.scenario).read_text(encoding="utf-8"))
    rules = json.loads(Path(args.rules).read_text(encoding="utf-8"))
    result = run_validation(scenario, rules)
    rendered = json.dumps(result, indent=2, sort_keys=True)
    if args.output:
        target = Path(args.output)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 0 if result["validation_passed"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
