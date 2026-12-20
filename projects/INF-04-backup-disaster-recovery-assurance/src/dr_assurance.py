"""Evaluate declared backup and recovery evidence against RPO/RTO objectives."""
import argparse
import json
from pathlib import Path


def assess(plan):
    workloads = plan.get("workloads")
    if not isinstance(workloads, list):
        return {"status": "FAIL", "errors": ["workloads must be a list"], "results": []}
    errors, results, seen = [], [], set()
    for item in workloads:
        if not isinstance(item, dict) or not isinstance(item.get("id"), str) or not item["id"]:
            errors.append("Each workload must have a non-empty string id.")
            continue
        wid = item["id"]
        if wid in seen:
            errors.append(f"Duplicate workload id: {wid}")
            continue
        seen.add(wid)
        required = ("rpo_minutes", "rto_minutes", "backup_age_minutes", "declared_restore_minutes", "restore_test_passed")
        if any(key not in item for key in required):
            errors.append(f"{wid}: missing one or more required recovery fields.")
            continue
        numeric = required[:4]
        if any(not isinstance(item[k], (int, float)) or item[k] < 0 for k in numeric):
            errors.append(f"{wid}: recovery times must be non-negative numbers.")
            continue
        if not isinstance(item["restore_test_passed"], bool):
            errors.append(f"{wid}: restore_test_passed must be boolean.")
            continue
        rpo_ok = item["backup_age_minutes"] <= item["rpo_minutes"]
        rto_ok = item["declared_restore_minutes"] <= item["rto_minutes"]
        test_ok = item["restore_test_passed"]
        results.append({"workload": wid, "rpo_met_by_declared_age": rpo_ok,
                        "rto_met_by_declared_restore_estimate": rto_ok,
                        "restore_test_recorded_pass": test_ok,
                        "assurance": "PASS" if rpo_ok and rto_ok and test_ok else "GAP"})
    status = "FAIL" if errors else ("WARNING" if any(x["assurance"] == "GAP" for x in results) else "PASS")
    return {"status": status, "errors": errors, "results": results,
            "note": "Metadata assessment only; no backup integrity check or restore execution was performed."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        result = assess(json.loads(args.plan.read_text(encoding="utf-8")))
    except (OSError, json.JSONDecodeError) as exc:
        parser.error(str(exc))
    rendered = json.dumps(result, indent=2)
    print(rendered)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
    return 1 if result["status"] == "FAIL" else 0


if __name__ == "__main__":
    raise SystemExit(main())
