"""Integrated, deterministic infrastructure operations reference lab."""
from __future__ import annotations
import argparse
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

def _load(relative_path: str, module_name: str):
    path = ROOT / relative_path
    spec = importlib.util.spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Unable to load existing project module: {relative_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def _cmdb_assess(data: dict) -> dict:
    items = data.get("items", [])
    ids = [item.get("id") for item in items]
    errors = []
    if any(not value for value in ids):
        errors.append("every CMDB item requires an id")
    if len(ids) != len(set(ids)):
        errors.append("duplicate CMDB item id")
    known = set(ids)
    for edge in data.get("dependencies", []):
        if edge.get("from") not in known or edge.get("to") not in known:
            errors.append(f"dangling dependency: {edge}")
        if edge.get("from") == edge.get("to"):
            errors.append(f"self dependency: {edge}")
    return {"valid": not errors, "item_count": len(items),
            "dependency_count": len(data.get("dependencies", [])), "errors": errors,
            "item_ids": sorted(value for value in ids if value)}

def _telemetry_assess(data: dict) -> dict:
    thresholds = data.get("thresholds", {})
    assessed = []
    for sample in data.get("samples", []):
        alerts = []
        if sample.get("latency_ms", 0) > thresholds.get("latency_max_ms", float("inf")):
            alerts.append("latency_above_threshold")
        if sample.get("packet_loss_pct", 0) > thresholds.get("packet_loss_max_pct", float("inf")):
            alerts.append("packet_loss_above_threshold")
        if sample.get("availability_pct", 100) < thresholds.get("availability_min_pct", 99.9):
            alerts.append("availability_below_threshold")
        if sample.get("utilization_pct", 0) > thresholds.get("utilization_max_pct", 90):
            alerts.append("utilization_above_threshold")
        if sample.get("errors", 0) > thresholds.get("errors_max", 10):
            alerts.append("errors_above_threshold")
        assessed.append({"device_id": sample.get("device_id"), "alerts": alerts,
                         "health": "degraded" if alerts else "within_thresholds"})
    return {"sample_count": len(assessed), "degraded_count": sum(x["health"] == "degraded" for x in assessed),
            "assessments": assessed}

def run_scenario(data: dict) -> dict:
    correlate = _load("projects/INF-16-infrastructure-operations-intelligence/src/correlate.py", "inf16_correlate")
    itsm = _load("projects/INF-12-itsm-workflow-reference-platform/src/itsm.py", "inf12_itsm")
    governance = _load("projects/INF-18-infrastructure-governance-investment-tracker/src/governance.py", "inf18_governance")

    cmdb = _cmdb_assess(data.get("cmdb", {}))
    telemetry = _telemetry_assess(data.get("telemetry", {}))
    events = correlate.correlate(data.get("events", {}))
    ticket = itsm.process(data.get("ticket", {}))
    investment = governance.assess(data.get("governance", {}))

    cmdb_ids = set(cmdb["item_ids"])
    event_services = {group["service_id"] for group in events["groups"]}
    unknown_services = sorted(event_services - cmdb_ids)
    telemetry_devices = {item["device_id"] for item in telemetry["assessments"] if item.get("device_id")}
    unknown_devices = sorted(telemetry_devices - cmdb_ids)
    linkage = {"event_services_in_cmdb": not unknown_services,
               "telemetry_devices_in_cmdb": not unknown_devices,
               "unknown_event_services": unknown_services,
               "unknown_telemetry_devices": unknown_devices}
    return {
        "scenario_id": data.get("scenario_id", "unnamed"),
        "evidence_class": "synthetic_reference_lab",
        "overall_status": "REVIEW_REQUIRED" if (
            not cmdb["valid"] or not linkage["event_services_in_cmdb"] or
            not linkage["telemetry_devices_in_cmdb"] or telemetry["degraded_count"] or
            not ticket["accepted"] or investment["ready_count"] < investment["proposal_count"]
        ) else "NO_EXCEPTIONS_DETECTED",
        "stages": {
            "cmdb": cmdb, "telemetry": telemetry, "event_correlation": events,
            "itsm_ticket": ticket, "investment_governance": investment,
            "cross_system_linkage": linkage
        },
        "decision_boundary": (
            "This local lab evaluates synthetic and declared records only. It does not "
            "connect to devices, cloud accounts, monitoring platforms, service desks, "
            "identity providers, financial systems or production infrastructure."
        )
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scenario", nargs="?", default=str(Path(__file__).resolve().parents[1] / "examples/scenario.json"))
    parser.add_argument("--output", help="Optional path for a JSON report")
    args = parser.parse_args()
    result = run_scenario(json.loads(Path(args.scenario).read_text(encoding="utf-8")))
    rendered = json.dumps(result, indent=2)
    if args.output:
        Path(args.output).write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
