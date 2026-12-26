# SEC-01 — AI-Native XDR & Threat Detection

> **Personal engineering portfolio · Security research and reference implementation**  
> Maintainer: [DJM2050](https://github.com/DJM2050)

A modular, evidence-first reference implementation for cross-domain threat detection. The project demonstrates how normalized security telemetry can be evaluated by deterministic behavioral rules, correlated into incidents and preserved in a tamper-evident investigation ledger.

**Status:** Prototype implementation. Synthetic events only. Not a production XDR, SIEM, EDR agent or automated containment system.

## Why this project exists

Security events are often investigated in isolation. A suspicious authentication, process launch or database access may look benign independently but become meaningful when linked by identity, asset and time.

SEC-01 establishes the first layer of an AI-native XDR portfolio:

1. Normalize heterogeneous security events into a stable schema.
2. Apply explainable behavioral detections.
3. Correlate related findings into an incident.
4. Preserve the investigation record in a hash-chained ledger.
5. Expose structured evidence for later graph analytics and analyst-assist workflows.

The detection engine is deliberately deterministic. Later AI-assisted components must consume its evidence rather than replace the underlying security decision.

## Demonstrated capabilities

| Capability | Implementation | Validation |
|---|---|---|
| Event normalization | Typed Python event model | Unit tests |
| Behavioral detection | Explainable rules for identity, process and data access | Unit tests |
| Incident correlation | Actor/asset/time-window grouping | Unit tests |
| Evidence integrity | SHA-256 hash-chained JSONL ledger | Tamper-detection test |
| Reproducible demo | Synthetic JSONL event stream and CLI | Local execution |
| Autonomous response | Not implemented | Explicitly out of scope |

## Architecture

![SEC-01 architecture](docs/architecture.svg)

The initial pipeline is:

`Synthetic / imported events → Normalization → Detection rules → Correlation → Incident evidence → Integrity ledger`

The event contract is intentionally vendor-neutral. Future adapters can map supported EDR, NDR, IAM, cloud, database and application logs into this schema.

## Quick start

Requires Python 3.11 or later. Runtime dependencies: Python standard library only.

```bash
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows PowerShell
.venv\Scripts\Activate.ps1

python -m pip install -e ".[dev]"
python -m sec01_xdr.cli --input data/sample-events.jsonl
python -m unittest discover -s tests -v
```

The demo prints normalized event counts, detection findings, correlated incidents and ledger verification status.

## Detection scenarios

The starter rules cover three deliberately simplified patterns:

- **Identity sequence:** repeated failed authentication followed by a successful privileged session for the same actor.
- **Suspicious execution:** shell or script interpreter launched by a web-facing application process.
- **Sensitive data access:** unusually large export or bulk-read action against a sensitive data asset.

These are illustrative detection hypotheses, not universal indicators of compromise. Production tuning requires baseline data, environment context and false-positive measurement.

## Event contract

Each JSONL record contains:

- `event_id`: stable event identifier.
- `timestamp`: ISO-8601 timestamp with timezone.
- `source`: originating telemetry source.
- `event_type`: normalized category.
- `actor`: user, service principal or workload identity.
- `asset`: affected host, application or data resource.
- `action`: normalized action name.
- `outcome`: success, failure or unknown.
- `severity`: informational, low, medium, high or critical.
- `attributes`: source-specific context retained as structured data.

Never place real credentials, personal data or production security logs in the sample directory.

## Engineering boundaries

- Detection is explainable and rule-based in this increment.
- Event data is synthetic and contains no real customer or infrastructure information.
- The hash chain detects modification of ledger records; it does not provide a digital signature, trusted timestamp or remote immutability.
- The prototype does not ingest live telemetry, isolate hosts, revoke credentials or execute response actions.
- A passing test suite is prototype evidence, not production assurance.

## Roadmap

| Project | Planned capability | Status |
|---|---|---|
| SEC-01 | XDR event normalization, detection, correlation and evidence ledger | Prototype |
| SEC-02 | Entity graph and attack-path analytics | Planned |
| SEC-03 | Evidence-grounded SOC investigation assistant | Planned |
| SEC-04 | Detection rule authoring, replay and quality evaluation | Planned |
| SEC-05 | Zero Trust identity risk and policy simulation | Planned |
| SEC-06 | Cloud and Kubernetes threat analytics | Planned |
| SEC-07 | AI agent identity, tool authorization and runtime monitoring | Planned |
| SEC-08 | Network detection and encrypted-flow analytics | Planned |
| SEC-09 | Threat intelligence enrichment and ATT&CK mapping | Planned |
| SEC-10 | Purple-team simulation and response assurance | Planned |

## Next engineering increments

1. Add a versioned event schema and source adapters.
2. Add ATT&CK technique references and rule metadata.
3. Add time-window correlation and incident scoring.
4. Add replay-based precision/recall evaluation on labeled synthetic scenarios.
5. Add graph-backed entity relationships.
6. Add an analyst-assist API only after evidence provenance and authorization boundaries are established.

## License and responsible use

This is a defensive security engineering and educational project. Use only on systems and datasets you own or are explicitly authorized to assess. No offensive exploitation or autonomous disruptive action is included.
