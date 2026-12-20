"""Validate a simplified, vendor-neutral SDN segmentation intent model."""
import argparse
import json
from pathlib import Path


def validate(intent):
    segments, endpoints, policies = intent.get("segments"), intent.get("endpoints"), intent.get("policies")
    errors = []
    if not all(isinstance(x, list) for x in (segments, endpoints, policies)):
        return {"status":"FAIL","errors":["segments, endpoints and policies must be lists"],"policy_results":[]}
    def index(items, label):
        result = {}
        for item in items:
            if not isinstance(item, dict) or not isinstance(item.get("id"), str) or not item["id"]:
                errors.append(f"{label} entries require a non-empty id.")
                continue
            if item["id"] in result:
                errors.append(f"Duplicate {label} id: {item['id']}.")
            result[item["id"]] = item
        return result
    seg=index(segments,"segment"); eps=index(endpoints,"endpoint"); pol=index(policies,"policy")
    for eid, ep in eps.items():
        if ep.get("segment") not in seg:
            errors.append(f"{eid}: unknown segment {ep.get('segment')}.")
    results=[]
    for pid, policy in pol.items():
        src, dst = policy.get("source"), policy.get("destination")
        if src not in seg or dst not in seg:
            errors.append(f"{pid}: policy references an unknown segment.")
            continue
        action=policy.get("action")
        if action not in {"allow","deny"}:
            errors.append(f"{pid}: action must be allow or deny.")
            continue
        results.append({"policy":pid,"source":src,"destination":dst,"action":action})
    declared={(p["source"],p["destination"]):p["action"] for p in results}
    required=intent.get("required_flows",[])
    if not isinstance(required,list):
        errors.append("required_flows must be a list.")
        required=[]
    flow_results=[]
    for flow in required:
        if not isinstance(flow,dict):
            errors.append("required_flows entries must be objects.")
            continue
        key=(flow.get("source"),flow.get("destination"))
        action=declared.get(key,"undeclared")
        flow_results.append({"source":key[0],"destination":key[1],"effective_declared_action":action,
                             "compliant":action=="allow"})
    status="FAIL" if errors else ("WARNING" if any(not x["compliant"] for x in flow_results) else "PASS")
    return {"status":status,"errors":errors,"policy_results":results,"required_flow_results":flow_results,
            "note":"Intent-model validation only; no controller, switch or packet-path verification."}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("intent",type=Path)
    args=parser.parse_args()
    try: result=validate(json.loads(args.intent.read_text(encoding="utf-8")))
    except (OSError,json.JSONDecodeError) as exc: parser.error(str(exc))
    print(json.dumps(result,indent=2))
    return 1 if result["status"]=="FAIL" else 0


if __name__=="__main__":
    raise SystemExit(main())
