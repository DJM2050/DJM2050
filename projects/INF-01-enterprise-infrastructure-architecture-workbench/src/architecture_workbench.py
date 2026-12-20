#!/usr/bin/env python3
"""Validate and report on a vendor-neutral enterprise infrastructure model."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from typing import Any

LAYERS = {"access", "network", "infrastructure", "cloud", "platform", "application", "operations"}
CRITICALITIES = {"low", "medium", "high", "critical"}
REQUIRED = {"id", "name", "layer", "kind", "criticality", "owner", "depends_on"}


def load_model(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        model = json.load(handle)
    if not isinstance(model, dict):
        raise ValueError("Architecture document must be a JSON object.")
    return model


def validate_model(model: dict[str, Any]) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    components = model.get("components")
    if not isinstance(components, list):
        return {"valid": False, "errors": ["'components' must be a list."], "warnings": [], "component_count": 0}

    ids: list[str] = []
    by_id: dict[str, dict[str, Any]] = {}
    for index, component in enumerate(components):
        prefix = f"components[{index}]"
        if not isinstance(component, dict):
            errors.append(f"{prefix} must be an object.")
            continue
        missing = sorted(REQUIRED - component.keys())
        if missing:
            errors.append(f"{prefix} missing required fields: {', '.join(missing)}.")
            continue
        cid = component["id"]
        if not isinstance(cid, str) or not cid.strip():
            errors.append(f"{prefix}.id must be a non-empty string.")
            continue
        if cid in by_id:
            errors.append(f"Duplicate component id: {cid}.")
        else:
            ids.append(cid)
            by_id[cid] = component
        if component["layer"] not in LAYERS:
            errors.append(f"{cid}: unsupported layer '{component['layer']}'.")
        if component["criticality"] not in CRITICALITIES:
            errors.append(f"{cid}: unsupported criticality '{component['criticality']}'.")
        for field in ("name", "kind", "owner"):
            if not isinstance(component[field], str) or not component[field].strip():
                errors.append(f"{cid}: '{field}' must be a non-empty string.")
        if not isinstance(component["depends_on"], list) or not all(isinstance(x, str) for x in component["depends_on"]):
            errors.append(f"{cid}: 'depends_on' must be a list of component IDs.")

    adjacency: dict[str, list[str]] = {cid: [] for cid in by_id}
    referenced: set[str] = set()
    for cid, component in by_id.items():
        dependencies = component.get("depends_on", [])
        if not isinstance(dependencies, list):
            continue
        for dependency in dependencies:
            if dependency == cid:
                errors.append(f"{cid}: self-dependency is not allowed.")
            elif dependency not in by_id:
                errors.append(f"{cid}: dependency '{dependency}' does not exist.")
            else:
                adjacency[cid].append(dependency)
                referenced.add(dependency)

    # Directed cycle detection (DFS with active recursion stack).
    visited: set[str] = set()
    active: set[str] = set()
    cycle_nodes: set[str] = set()

    def visit(node: str, trail: list[str]) -> None:
        if node in active:
            start = trail.index(node) if node in trail else 0
            cycle_nodes.update(trail[start:] + [node])
            return
        if node in visited:
            return
        active.add(node)
        trail.append(node)
        for neighbour in adjacency.get(node, []):
            visit(neighbour, trail)
        trail.pop()
        active.remove(node)
        visited.add(node)

    for cid in adjacency:
        visit(cid, [])
    if cycle_nodes:
        errors.append("Dependency cycle detected: " + " -> ".join(sorted(cycle_nodes)) + ".")

    connected = set()
    for source, targets in adjacency.items():
        if targets:
            connected.add(source)
            connected.update(targets)
    isolated = sorted(set(by_id) - connected)
    if isolated:
        warnings.append("Isolated components: " + ", ".join(isolated) + ".")

    return {
        "valid": not errors,
        "component_count": len(components),
        "dependency_count": sum(len(v) for v in adjacency.values()),
        "errors": errors,
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("validate", "report"):
        command = sub.add_parser(name)
        command.add_argument("model", type=Path)
        if name == "report":
            command.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        report = validate_model(load_model(args.model))
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        parser.error(str(exc))
    rendered = json.dumps(report, indent=2)
    if args.command == "report":
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 0 if report["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
