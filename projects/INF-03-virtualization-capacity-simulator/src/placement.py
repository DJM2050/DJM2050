"""Deterministic VM placement simulator with CPU and memory constraints."""
import argparse
import json
from pathlib import Path


def place_workloads(data):
    errors = []
    hosts = data.get("hosts")
    workloads = data.get("workloads")
    if not isinstance(hosts, list) or not isinstance(workloads, list):
        return {"status": "FAIL", "errors": ["hosts and workloads must be lists"], "placements": [], "unplaced": []}
    remaining = {}
    for host in hosts:
        if not isinstance(host, dict) or not isinstance(host.get("id"), str):
            errors.append("Each host must have a string id.")
            continue
        if host["id"] in remaining:
            errors.append(f"Duplicate host id: {host['id']}")
            continue
        cpu, mem = host.get("vcpu"), host.get("memory_gib")
        if not isinstance(cpu, (int, float)) or not isinstance(mem, (int, float)) or cpu <= 0 or mem <= 0:
            errors.append(f"{host['id']}: host capacities must be positive numbers.")
            continue
        remaining[host["id"]] = {"vcpu": cpu, "memory_gib": mem, "total_vcpu": cpu, "total_memory_gib": mem}
    if errors:
        return {"status": "FAIL", "errors": errors, "placements": [], "unplaced": []}

    placements, unplaced = [], []
    seen = set()
    for vm in sorted(workloads, key=lambda x: (-(x.get("vcpu", 0) + x.get("memory_gib", 0)), x.get("id", ""))):
        if not isinstance(vm, dict) or not isinstance(vm.get("id"), str) or vm["id"] in seen:
            errors.append("Workloads must have unique string IDs.")
            continue
        seen.add(vm["id"])
        cpu, mem = vm.get("vcpu"), vm.get("memory_gib")
        if not isinstance(cpu, (int, float)) or not isinstance(mem, (int, float)) or cpu <= 0 or mem <= 0:
            errors.append(f"{vm['id']}: workload requirements must be positive numbers.")
            continue
        candidates = []
        for hid, cap in remaining.items():
            if cap["vcpu"] >= cpu and cap["memory_gib"] >= mem:
                # Best fit: minimize residual normalized capacity after placement.
                score = ((cap["vcpu"] - cpu) / cap["total_vcpu"]) + ((cap["memory_gib"] - mem) / cap["total_memory_gib"])
                candidates.append((score, hid))
        if not candidates:
            unplaced.append(vm["id"])
            continue
        _, chosen = min(candidates)
        remaining[chosen]["vcpu"] -= cpu
        remaining[chosen]["memory_gib"] -= mem
        placements.append({"workload": vm["id"], "host": chosen, "vcpu": cpu, "memory_gib": mem})

    host_report = []
    for hid, cap in sorted(remaining.items()):
        host_report.append({"host": hid, "free_vcpu": cap["vcpu"], "free_memory_gib": cap["memory_gib"],
                            "used_vcpu": cap["total_vcpu"] - cap["vcpu"],
                            "used_memory_gib": cap["total_memory_gib"] - cap["memory_gib"]})
    status = "FAIL" if errors else ("WARNING" if unplaced else "PASS")
    return {"status": status, "errors": errors, "placements": placements, "unplaced": unplaced, "hosts": host_report}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scenario", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        result = place_workloads(json.loads(args.scenario.read_text(encoding="utf-8")))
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
