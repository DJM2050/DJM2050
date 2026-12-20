"""Rank declared cloud placement options with transparent cost and fit scoring."""
import argparse
import json
from pathlib import Path


def rank(workload):
    required = ("id", "monthly_budget", "required_capabilities", "allowed_regions", "max_latency_score")
    errors = [f"Missing or invalid {key}." for key in required if key not in workload]
    if errors:
        return {"status": "FAIL", "errors": errors, "ranked_options": []}
    if not isinstance(workload["monthly_budget"], (int, float)) or workload["monthly_budget"] < 0:
        errors.append("monthly_budget must be non-negative.")
    if not isinstance(workload["required_capabilities"], list) or not isinstance(workload["allowed_regions"], list):
        errors.append("required_capabilities and allowed_regions must be lists.")
    if not isinstance(workload["max_latency_score"], (int, float)) or workload["max_latency_score"] < 0:
        errors.append("max_latency_score must be non-negative.")
    if errors:
        return {"status": "FAIL", "errors": errors, "ranked_options": []}
    candidates, rejected = [], []
    for option in workload.get("options", []):
        reasons = []
        if not isinstance(option, dict):
            rejected.append({"option": None, "reasons": ["Option must be an object."]})
            continue
        if option.get("region") not in workload["allowed_regions"]:
            reasons.append("Region not allowed.")
        missing = sorted(set(workload["required_capabilities"]) - set(option.get("capabilities", [])))
        if missing:
            reasons.append("Missing capabilities: " + ", ".join(missing))
        if option.get("latency_score", float("inf")) > workload["max_latency_score"]:
            reasons.append("Latency score exceeds limit.")
        cost = option.get("monthly_cost")
        if not isinstance(cost, (int, float)) or cost < 0:
            reasons.append("Invalid monthly cost.")
        elif cost > workload["monthly_budget"]:
            reasons.append("Monthly budget exceeded.")
        if reasons:
            rejected.append({"option": option.get("id"), "reasons": reasons})
            continue
        cost_score = 1 - (cost / workload["monthly_budget"]) if workload["monthly_budget"] else (1 if cost == 0 else 0)
        latency_score = 1 - (option["latency_score"] / max(workload["max_latency_score"], 1))
        score = round(0.7 * cost_score + 0.3 * latency_score, 4)
        candidates.append({"option": option.get("id"), "region": option["region"],
                           "monthly_cost": cost, "estimated_annual_cost": round(cost * 12, 2),
                           "score": score})
    candidates.sort(key=lambda x: (-x["score"], x["monthly_cost"], str(x["option"])))
    return {"status": "PASS" if candidates else "WARNING", "errors": [],
            "ranked_options": candidates, "rejected_options": rejected,
            "note": "Scores use declared illustrative inputs; no provider pricing or live latency was queried."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workload", type=Path)
    args = parser.parse_args()
    try:
        result = rank(json.loads(args.workload.read_text(encoding="utf-8")))
    except (OSError, json.JSONDecodeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))
    return 1 if result["status"] == "FAIL" else 0


if __name__ == "__main__":
    raise SystemExit(main())
