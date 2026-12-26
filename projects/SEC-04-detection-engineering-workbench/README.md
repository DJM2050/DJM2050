# SEC-04 — Detection Engineering Workbench

> Defensive security engineering · Offline rule validation and replay · Synthetic event data

SEC-04 provides a runnable Python workbench for validating and replaying a constrained Sigma-style detection-rule subset against synthetic or explicitly authorized event records. It supports a controlled condition grammar, common string modifiers, evidence-linked match output and CI tests.

**Status:** v0.1 reference prototype. Not the official Sigma CLI, not a full Sigma backend, and not connected to a live SIEM.

![SEC-04 architecture](docs/architecture.svg)

## Capabilities

| Capability | Evidence in this repository |
|---|---|
| Rule ingestion | YAML safe parsing and required metadata validation |
| Rule identity | UUID validation, status and severity allowlists |
| Condition evaluation | Named selectors; AND, OR, NOT and parentheses |
| Field operators | Exact, contains, startswith, endswith and all |
| Offline replay | Deterministic evaluation over JSON event arrays |
| Traceability | Rule metadata, event indexes and stable event IDs |
| Safety boundary | No eval, regex, shell, network or response actions |

## Quick start

Requires Python 3.11+.

~~~bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
sec04-workbench --rule rules/failed-logon-burst.yml --events data/events.json --output artifacts/replay.json
pytest -q
~~~

On Windows PowerShell, activate with .venv\Scripts\Activate.ps1.

## Example

The supplied rule selects failed network logons from the documentation-only IP range 198.51.100.0/24. The event file contains four synthetic records; two should match. The output is a replay result—not an incident verdict or proof of attack.

## Supported subset

- Required top-level fields: id, title, status, logsource, detection and level.
- Detection selectors are mappings of field names to scalar or list values.
- Conditions support selector names, parentheses, AND, OR and NOT.
- String modifiers: contains, startswith, endswith and all.
- Field lookup is case-insensitive.

Unsupported constructs fail closed. Timeframe aggregation, correlation rules, pipelines, wildcards, regular expressions, field mapping backends and full Sigma specification compatibility are outside v0.1.

## Architecture and security

See the HLD/LLD architecture in docs/ARCHITECTURE.md and the threat model in docs/THREAT_MODEL.md. The engine parses rules as data, uses a fixed grammar and only evaluates supplied records. It has no live telemetry connectors and cannot execute remediation.

## Roadmap

1. Expand rule conformance tests against a pinned Sigma specification subset.
2. Add ATT&CK technique metadata validation and rule coverage reporting.
3. Add deterministic time-window aggregation with explicit event-time semantics.
4. Add adapters only as separately tested, read-only integrations.
5. Add analyst feedback and false-positive evaluation datasets.

## Responsible use

Run against synthetic events or minimized data you are explicitly authorized to process. Do not commit production logs, credentials, customer data or personal information. Review each match and validate data provenance before operational decisions.
