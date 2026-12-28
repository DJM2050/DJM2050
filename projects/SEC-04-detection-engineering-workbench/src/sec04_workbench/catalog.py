"""ATT&CK-aware rule catalogue and quality gates for SEC-04.

This validates BARI's documented Sigma-inspired subset. It does not claim full
Sigma specification or pySigma backend conformance.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import yaml

from .engine import RuleError, load_rule

ATTACK_TAG = re.compile(r"^attack\.(t\d{4}(?:\.\d{3})?)$", re.IGNORECASE)
DATE = re.compile(r"^\d{4}[-/]\d{2}[-/]\d{2}$")
REQUIRED_METADATA = (
    "id", "title", "description", "author", "date", "status",
    "level", "logsource", "detection", "falsepositives", "references", "tags",
)


class CatalogError(ValueError):
    """Raised when a detection pack fails portfolio quality gates."""


def _load_document(path: Path) -> tuple[dict[str, Any], Any]:
    text = path.read_text(encoding="utf-8")
    try:
        raw = yaml.safe_load(text)
    except yaml.YAMLError as exc:
        raise CatalogError(f"{path.name}: invalid YAML: {exc}") from exc
    if not isinstance(raw, dict):
        raise CatalogError(f"{path.name}: rule must be a YAML mapping")
    missing = [key for key in REQUIRED_METADATA if key not in raw]
    if missing:
        raise CatalogError(f"{path.name}: missing required metadata: {', '.join(missing)}")
    try:
        rule = load_rule(text)
    except RuleError as exc:
        raise CatalogError(f"{path.name}: {exc}") from exc

    for field in ("title", "description", "author"):
        if not isinstance(raw[field], str) or not raw[field].strip():
            raise CatalogError(f"{path.name}: {field} must be non-empty text")
    if not DATE.fullmatch(str(raw["date"])):
        raise CatalogError(f"{path.name}: date must use YYYY-MM-DD or YYYY/MM/DD")
    for field in ("falsepositives", "references"):
        values = raw[field]
        if not isinstance(values, list) or not values:
            raise CatalogError(f"{path.name}: {field} must be a non-empty list")
        if any(not isinstance(value, str) or not value.strip() for value in values):
            raise CatalogError(f"{path.name}: {field} entries must be non-empty strings")
    if any(not value.startswith(("https://", "http://")) for value in raw["references"]):
        raise CatalogError(f"{path.name}: references must be HTTP(S) URLs")

    techniques = []
    for tag in raw["tags"]:
        match = ATTACK_TAG.fullmatch(tag)
        if match:
            techniques.append(match.group(1).upper())
    if not techniques:
        raise CatalogError(f"{path.name}: at least one valid attack.t#### tag is required")

    logsource = raw["logsource"]
    if not isinstance(logsource, dict) or not any(
        isinstance(logsource.get(key), str) and logsource[key].strip()
        for key in ("product", "category", "service")
    ):
        raise CatalogError(f"{path.name}: logsource needs product, category or service")

    return raw, {
        "id": rule.rule_id,
        "title": rule.title,
        "description": raw["description"].strip(),
        "author": raw["author"].strip(),
        "date": str(raw["date"]),
        "status": rule.status,
        "level": rule.level,
        "logsource": rule.logsource,
        "tags": list(rule.tags),
        "attack_techniques": sorted(set(techniques)),
        "false_positive_notes": list(raw["falsepositives"]),
        "references": list(raw["references"]),
        "file": path.name,
    }


def build_catalog(rules_dir: Path) -> dict[str, Any]:
    if not rules_dir.is_dir():
        raise CatalogError(f"Rules directory does not exist: {rules_dir}")
    paths = sorted([*rules_dir.glob("*.yml"), *rules_dir.glob("*.yaml")])
    if not paths:
        raise CatalogError(f"No YAML rules found in {rules_dir}")

    rules = []
    seen_ids: dict[str, str] = {}
    for path in paths:
        _, item = _load_document(path)
        rule_id = item["id"]
        if rule_id in seen_ids:
            raise CatalogError(
                f"Duplicate rule UUID {rule_id}: {seen_ids[rule_id]} and {path.name}"
            )
        seen_ids[rule_id] = path.name
        rules.append(item)

    technique_rules: dict[str, list[str]] = {}
    for item in rules:
        for technique in item["attack_techniques"]:
            technique_rules.setdefault(technique, []).append(item["id"])

    status_counts = dict(sorted(Counter(item["status"] for item in rules).items()))
    level_counts = dict(sorted(Counter(item["level"] for item in rules).items()))
    return {
        "schema_version": "sec04-rule-catalog/v1",
        "catalogue": "BARI SEC-04 Detection Engineering Workbench",
        "rule_count": len(rules),
        "technique_count": len(technique_rules),
        "technique_coverage": [
            {"technique_id": technique, "rule_ids": sorted(ids), "rule_count": len(ids)}
            for technique, ids in sorted(technique_rules.items())
        ],
        "status_counts": status_counts,
        "severity_counts": level_counts,
        "rules": rules,
        "quality_policy": {
            "unique_rule_uuids": True,
            "required_metadata_validated": True,
            "attack_technique_tags_validated": True,
            "false_positive_notes_required": True,
            "references_required": True,
            "supported_sigma_subset_validated": True,
            "full_sigma_specification_conformance": False,
            "official_pysigma_backend_validation": False,
            "live_siem_execution": False,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Lint and report an ATT&CK-tagged SEC-04 rule pack.")
    parser.add_argument("--rules-dir", default="rules", help="Directory containing YAML rules")
    parser.add_argument("--output", help="Optional JSON report path")
    args = parser.parse_args()
    try:
        result = build_catalog(Path(args.rules_dir))
    except (OSError, CatalogError) as exc:
        print(f"catalogue validation failed: {exc}", file=sys.stderr)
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
