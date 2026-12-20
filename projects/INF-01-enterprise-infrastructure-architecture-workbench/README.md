# INF-01 — Enterprise Infrastructure Architecture Workbench

**Status:** Runnable reference prototype  
**Scope:** Vendor-neutral logical architecture inventory and validation  
**Runtime:** Python 3.10+ · Standard library only

## Purpose

A lightweight architecture workbench for describing enterprise infrastructure components and their dependencies as structured data. It validates component identifiers, dependency references, required attributes and disconnected elements, then produces a machine-readable validation report.

This is an architecture modelling utility—not an infrastructure discovery tool, CMDB product, network controller or deployment engine.

## Quick start

```bash
python -m unittest discover -s tests -v
python src/architecture_workbench.py validate examples/enterprise_architecture.json
python src/architecture_workbench.py report examples/enterprise_architecture.json --output report.json
```

Exit code is non-zero when validation finds errors. Warnings (for example, isolated components) are reported separately.

## Model

Each component has:
- `id`: unique stable identifier
- `name`: human-readable component name
- `layer`: architecture layer
- `kind`: component type
- `criticality`: low, medium, high or critical
- `owner`: accountable team or role
- `depends_on`: list of component IDs

Supported layers: access, network, infrastructure, cloud, platform, application, operations.

## Validation rules

1. Required fields and enumerated values must be valid.
2. Component IDs must be unique.
3. Every dependency must reference an existing component.
4. Self-dependencies are rejected.
5. Components with no dependency relationship are reported as warnings.
6. A dependency cycle is reported as an error because it complicates impact analysis and ownership boundaries.

## Evidence boundary

The included model is illustrative synthetic architecture data. It does not represent a real customer or employer environment. Passing tests demonstrate this prototype's software behaviour only; they do not validate a physical data centre, cloud tenant, network or production architecture.

## Roadmap

- Add JSON Schema and richer architecture viewpoints.
- Add Mermaid/Graphviz export.
- Add service-to-infrastructure traceability and risk scoring.
- Add import/export adapters for CMDB and enterprise architecture tools.
