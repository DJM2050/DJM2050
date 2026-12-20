"""Validate IPv4 subnet inventory and detect overlapping allocations."""
import argparse
import ipaddress
import json
from pathlib import Path


def validate(inventory):
    records = inventory.get("networks")
    if not isinstance(records, list):
        return {"status": "FAIL", "errors": ["networks must be a list"], "networks": []}
    errors, parsed, ids = [], [], set()
    for index, item in enumerate(records):
        if not isinstance(item, dict):
            errors.append(f"networks[{index}] must be an object.")
            continue
        nid, cidr = item.get("id"), item.get("cidr")
        if not isinstance(nid, str) or not nid.strip():
            errors.append(f"networks[{index}].id must be a non-empty string.")
            continue
        if nid in ids:
            errors.append(f"Duplicate network id: {nid}.")
            continue
        ids.add(nid)
        try:
            network = ipaddress.ip_network(cidr, strict=True)
            if network.version != 4:
                errors.append(f"{nid}: only IPv4 networks are supported in this prototype.")
                continue
            parsed.append((nid, network, item.get("purpose", "")))
        except (ValueError, TypeError):
            errors.append(f"{nid}: invalid IPv4 CIDR '{cidr}'.")
    overlaps = []
    for i, (id_a, net_a, _) in enumerate(parsed):
        for id_b, net_b, _ in parsed[i + 1:]:
            if net_a.overlaps(net_b):
                overlaps.append({"network_a": id_a, "network_b": id_b,
                                 "overlap": str(net_a if net_a.subnet_of(net_b) else net_b if net_b.subnet_of(net_a) else "partial overlap")})
    if overlaps:
        errors.extend([f"Overlapping allocations: {x['network_a']} and {x['network_b']}." for x in overlaps])
    result_networks = [{"id": nid, "cidr": str(net), "prefix_length": net.prefixlen,
                        "total_addresses": net.num_addresses,
                        "usable_hosts": max(net.num_addresses - (2 if net.prefixlen < 31 else 0), 0),
                        "purpose": purpose} for nid, net, purpose in parsed]
    return {"status": "FAIL" if errors else "PASS", "errors": errors,
            "overlaps": overlaps, "networks": result_networks}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        result = validate(json.loads(args.inventory.read_text(encoding="utf-8")))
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
