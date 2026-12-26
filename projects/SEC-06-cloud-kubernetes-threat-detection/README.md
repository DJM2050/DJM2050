# SEC-06 — Cloud & Kubernetes Threat Detection

> Defensive cloud security · Kubernetes control-plane review · Offline audit telemetry

SEC-06 evaluates normalized cloud and Kubernetes audit records for selected high-risk identity, workload, storage and network configurations. It produces traceable findings and human-review recommendations.

**Status:** v0.1 prototype. Synthetic local JSON only; no live cloud or Kubernetes integration.

![SEC-06 architecture](docs/architecture.svg)

## Capabilities

| Capability | v0.1 evidence |
|---|---|
| Event contract | Unique IDs, required fields, source allowlist and timezone-aware timestamps |
| Kubernetes controls | Privileged pod, cluster-admin binding and anonymous API-read indicators |
| Cloud controls | Public object storage and internet-wide ingress indicators |
| Evidence | Event IDs, identity, resource, timestamp and rationale |
| Governance | Human-review recommendations; no response execution |

## Quick start

Requires Python 3.11+.

~~~bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
sec06-cloud-scan --input data/events.json --output artifacts/findings.json
pytest -q
~~~

## Architecture and security

See [HLD/LLD architecture](docs/ARCHITECTURE.md) and [threat model](docs/THREAT_MODEL.md). The implementation is local and deterministic. No cloud credentials, cluster credentials, external API, configuration update or workload action is present.

## Limitations

The normalized fields are demonstration contracts, not direct AWS CloudTrail, Azure Activity Log, Google Cloud Audit Log or Kubernetes audit schema support. No admission controller, cloud posture management or live runtime detection is claimed. A finding must be contextualized by the platform owner.

## Responsible use

Use synthetic fixtures or audit exports you are explicitly authorized to process. Minimize sensitive attributes and never commit credentials or production identity data.
