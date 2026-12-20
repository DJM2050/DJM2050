#!/usr/bin/env python3
"""Evaluate aggregate data-centre resource headroom from a JSON scenario."""
import argparse
import json
from pathlib import Path

RESOURCES = ("vcpu", "memory_gib", "storage_gib", "power_kw")


def evaluate(scenario):
    errors = []
    warnings = []
    capacity = scenario.get("capacity", {})
    demand = scenario.get("demand", {})
    thresholds = scenario.get("thresholds", {"warning_pct": 80, "maximum_pct": 100})
    warning_pct = thresholds.get("warning_pct", 80)
    maximum_pct = thresholds.get("maximum_pct", 100)
    if not isinstance(warning_pct, (int, float)) or not isinstance(maximum_pct, (int, float)) or not 0 < warning_pct < maximum_pct:
        return {"status": "FAIL", "errors": ["Thresholds must satisfy 0 < warning_pct < maximum_pct."], "warnings": [], "resources": {}}

    results = {}
    for resource in RESOURCES:
        total = capacity.get(resource)
        used = demand.get(resource)
        if not isinstance(total, (int, float)) or not isinstance(used, (int, float)) or total <= 0 or used < 0:
            errors.append(f"{resource}: capacity must be positive and demand must be non-negative numbers.")
            continue
        utilization = used / total * 100
        headroom = total - used
        results[resource] = {
            "capacity": total,
            "demand": used,
            "headroom": round(headroom, 2),
            "utilization_pct": round(utilization, 2),
        }
        if utilization > maximum_pct:
            errors.append(f"{resource}: demand exceeds maximum capacity ({utilization:.2f}%).")
        elif utilization >= warning_pct:
            warnings.append(f"{resource}: utilization is at or above warning threshold ({utilization:.2f}%).")

    status = "FAIL" if errors else ("WARNING" if warnings else "PASS")
    return {"status": status, "errors": errors, "warnings": warnings, "resources": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scenario", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        scenario = json.loads(args.scenario.read_text(encoding="utf-8"))
        report = evaluate(scenario)
    except (OSError, json.JSONDecodeError) as exc:
        parser.error(str(exc))
    rendered = json.dumps(report, indent=2)
    print(rendered)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
    return 1 if report["status"] == "FAIL" else 0


if __name__ == "__main__":
    raise SystemExit(main())
