"""Optional official pySigma parser and test-backend conformance gate.

This module is deliberately separate from the local safe replay engine:
pySigma validates Sigma parsing and generic query conversion; the local engine
continues to evaluate only its explicitly documented subset.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


class SigmaConformanceError(ValueError):
    """Raised when a rule cannot be parsed or converted by pySigma."""


def validate_directory(rules_dir: Path) -> dict[str, Any]:
    try:
        from sigma.backends.test import TextQueryTestBackend
        from sigma.collection import SigmaCollection
        from sigma.rule import SigmaRule
    except ImportError as exc:
        raise SigmaConformanceError(
            "pySigma is optional; install SEC-04 with the [sigma] extra"
        ) from exc

    paths = sorted([*rules_dir.glob("*.yml"), *rules_dir.glob("*.yaml")])
    if not paths:
        raise SigmaConformanceError(f"No YAML rules found in {rules_dir}")

    validated = []
    for path in paths:
        try:
            rule = SigmaRule.from_yaml(path.read_text(encoding="utf-8"))
            collection = SigmaCollection(init_rules=[rule])
            queries = TextQueryTestBackend().convert(collection)
        except Exception as exc:
            raise SigmaConformanceError(f"{path.name}: pySigma validation failed: {exc}") from exc
        if not queries:
            raise SigmaConformanceError(f"{path.name}: pySigma test backend returned no query")
        validated.append({
            "file": path.name,
            "rule_id": str(rule.id),
            "title": rule.title,
            "query_count": len(queries),
            "generic_queries": [str(query) for query in queries],
        })

    return {
        "schema_version": "sec04-pysigma-conformance/v1",
        "pysigma_version": "2.5.0 (pinned by project extra)",
        "parser": "SigmaRule.from_yaml",
        "backend": "TextQueryTestBackend",
        "rule_count": len(validated),
        "validated_rules": validated,
        "conformance_boundary": {
            "official_pysigma_parser": True,
            "generic_test_backend_conversion": True,
            "target_siem_backend_conversion": False,
            "local_engine_full_sigma_compatibility": False,
            "live_siem_execution": False,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate SEC-04 rules with official pySigma.")
    parser.add_argument("--rules-dir", default="rules")
    parser.add_argument("--output")
    args = parser.parse_args()
    try:
        result = validate_directory(Path(args.rules_dir))
    except (OSError, SigmaConformanceError) as exc:
        print(f"pySigma conformance failed: {exc}", file=sys.stderr)
        return 1
    rendered = json.dumps(result, indent=2, sort_keys=True)
    if args.output:
        target = Path(args.output)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
