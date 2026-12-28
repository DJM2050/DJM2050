# SEC-06 — Cloud, Kubernetes & Runtime Threat Detection

> Defensive cloud security · Kubernetes control-plane review · eBPF runtime telemetry · Offline analysis

SEC-06 evaluates normalized cloud, Kubernetes audit and runtime security events. The v0.2 increment adds source-specific, read-only normalizers for documented Falco JSON alerts and Tetragon `process_exec` JSON events, alongside existing cloud/Kubernetes audit checks.

**Status:** CI-tested offline prototype. Fixtures are synthetic and based on upstream documented field contracts; no Falco or Tetragon daemon, Kubernetes cluster or cloud account is connected.

![SEC-06 architecture](docs/architecture.svg)

## Capabilities

| Capability | Evidence |
|---|---|
| Cloud/Kubernetes audit | Privileged pod, cluster-admin binding, anonymous API read, public storage and internet-wide ingress indicators |
| Falco runtime | JSON output normalizer for timestamp, rule, priority, hostname, tags and output_fields |
| Tetragon runtime | JSON process_exec normalizer for exec ID, process binary/arguments, UID, node and pod/container metadata |
| Runtime triage | Shell in container and process image in temporary path indicators |
| Data quality | Unique event IDs, timezone-aware timestamps, priority allowlist and process identity checks |
| Governance | Human-review findings; no enforcement or response execution |

## Quick start

Requires Python 3.11+.

~~~bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
sec06-cloud-scan --input data/events.json --output artifacts/cloud-findings.json
sec06-runtime-normalize --source falco --input data/falco_alert.json --output artifacts/falco-events.json
sec06-runtime-normalize --source tetragon --input data/tetragon_process_exec.json --output artifacts/tetragon-events.json
python -c "import json; a=json.load(open('artifacts/falco-events.json')); b=json.load(open('artifacts/tetragon-events.json')); json.dump(a+b, open('artifacts/runtime-events.json','w'))"
sec06-cloud-scan --input artifacts/runtime-events.json --output artifacts/runtime-findings.json
pytest -q
~~~

The last command expects a combined JSON array of normalized Falco and Tetragon events; the CI workflow demonstrates the normalization and analysis sequence.

## Architecture and security

See [HLD/LLD architecture](docs/ARCHITECTURE.md) and [threat model](docs/THREAT_MODEL.md). All adapters are offline, deterministic and read-only. No cloud credentials, cluster credentials, external API, policy update or workload action is present.

## Limitations

The adapters implement a documented subset of Falco JSON output and Tetragon `process_exec`; they do not support all event types, fields, version variants or gRPC interfaces. Synthetic fixtures are not proof of parser compatibility with a live deployment. Performance, event loss, kernel compatibility, eBPF overhead and policy enforcement are not tested. No live runtime protection is claimed.

## Responsible use

Use synthetic fixtures or telemetry you are explicitly authorized to process. Minimize sensitive attributes and never commit credentials or production identity data.


## Upstream runtime schema references

- [Falco JSON output fields](https://falco.org/docs/concepts/outputs/channels/)
- [Falco rule fields and priorities](https://falco.org/docs/concepts/rules/basic-elements/)
- [Tetragon JSON event model](https://tetragon.io/docs/concepts/events/)
- [Tetragon process execution events](https://tetragon.io/docs/use-cases/process-lifecycle/process-execution/)
