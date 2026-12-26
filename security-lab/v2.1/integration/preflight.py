#!/usr/bin/env python3
"""Read-only Linux host preflight for the documented SOC lab component floor.

This checks only the combined Security Onion Standalone + Wazuh 1-25 endpoint
component baseline. It does not include host overhead, TheHive, Shuffle,
retention growth, or production capacity. Passing is not deployment approval.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import socket
import sys
from pathlib import Path
from typing import Any


MINIMUM = {
    "architecture": "x86_64",
    "logical_cpus": 8,
    "memory_gib": 32,
    "free_storage_gib": 320,
    "network_interfaces": 2,
}


def assess(architecture: str, logical_cpus: int, memory_gib: float,
           free_storage_gib: float, network_interfaces: int) -> dict[str, Any]:
    checks = {
        "architecture": architecture.lower() in {"x86_64", "amd64"},
        "logical_cpus": logical_cpus >= MINIMUM["logical_cpus"],
        "memory_gib": memory_gib >= MINIMUM["memory_gib"],
        "free_storage_gib": free_storage_gib >= MINIMUM["free_storage_gib"],
        "network_interfaces": network_interfaces >= MINIMUM["network_interfaces"],
    }
    return {
        "profile": "Security Onion Standalone + Wazuh 1-25 endpoint component floor",
        "minimums": MINIMUM,
        "observed": {
            "architecture": architecture,
            "logical_cpus": logical_cpus,
            "memory_gib": round(memory_gib, 2),
            "free_storage_gib": round(free_storage_gib, 2),
            "network_interfaces": network_interfaces,
        },
        "checks": checks,
        "component_floor_passed": all(checks.values()),
        "limitations": [
            "Excludes TheHive, Shuffle, host/hypervisor overhead and growth headroom.",
            "Does not validate CPU scheduling, NIC throughput, disk IOPS, virtualization or network isolation.",
            "A passing result is not proof of platform compatibility or production readiness.",
        ],
    }


def _memory_gib() -> float:
    values = {}
    for line in Path("/proc/meminfo").read_text(encoding="utf-8").splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            parts = value.strip().split()
            if parts and parts[0].isdigit():
                values[key] = int(parts[0])
    if "MemTotal" not in values:
        raise RuntimeError("MemTotal not found in /proc/meminfo")
    return values["MemTotal"] / (1024 * 1024)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--path", type=Path, default=Path.cwd(),
                        help="filesystem path used for free-space check")
    args = parser.parse_args()
    try:
        if not Path("/proc/meminfo").exists():
            raise RuntimeError("run this preflight on the Linux lab host")
        free_gib = shutil.disk_usage(args.path).free / (1024 ** 3)
        result = assess(
            platform.machine(),
            os.cpu_count() or 0,
            _memory_gib(),
            free_gib,
            len([name for _, name in socket.if_nameindex() if name != "lo"]),
        )
    except (OSError, RuntimeError) as exc:
        print(json.dumps({"preflight_error": str(exc)}, indent=2), file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0 if result["component_floor_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
