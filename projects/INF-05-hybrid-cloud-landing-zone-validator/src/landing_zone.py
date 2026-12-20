"""Validate declared landing-zone controls without connecting to cloud APIs."""
import argparse
import json
from pathlib import Path

REQUIRED_TRUE = ("central_identity", "mfa_required", "audit_logging", "network_segmentation",
                 "encryption_at_rest", "backup_policy", "budget_owner")
REQUIRED_TEXT = ("provider", "account_name", "environment", "owner", "region")


def validate(config):
    errors, gaps = [], []
    for key in REQUIRED_TEXT:
        if not isinstance(config.get(key), str) or not config[key].strip():
            errors.append(f"{key} must be a non-empty string.")
    for key in REQUIRED_TRUE:
        value = config.get(key)
        if not isinstance(value, bool):
            errors.append(f"{key} must be a boolean.")
        elif not value:
            gaps.append(f"Control not enabled: {key}.")
    env = config.get("environment")
    if isinstance(env, str) and env.lower() not in {"development", "test", "staging", "production"}:
        errors.append("environment must be development, test, staging or production.")
    tags = config.get("mandatory_tags")
    if not isinstance(tags, list) or not all(isinstance(x, str) and x.strip() for x in tags):
        errors.append("mandatory_tags must be a list of non-empty strings.")
    status = "FAIL" if errors else ("GAP" if gaps else "PASS")
    return {"status": status, "errors": errors, "control_gaps": gaps,
            "provider": config.get("provider"), "environment": env,
            "note": "Declared metadata only; no cloud API inspection or policy enforcement was performed."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        result = validate(json.loads(args.config.read_text(encoding="utf-8")))
    except (OSError, json.JSONDecodeError) as exc:
        parser.error(str(exc))
    rendered = json.dumps(result, indent=2)
    print(rendered)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
    return 1 if result["status"] == "FAIL" else (2 if result["status"] == "GAP" else 0)


if __name__ == "__main__":
    raise SystemExit(main())
