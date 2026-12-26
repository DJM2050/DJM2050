# SEC-10 — Purple-Team Metrics & Assurance

> Security assurance · Detection quality · ATT&CK test coverage · Remediation metrics

SEC-10 calculates evidence-based validation and remediation metrics from declared test records. It measures detection test pass rate, precision, recall, false positives/negatives, technique test coverage, mean time to remediate and severity-based SLA breaches.

**Status:** v0.1 prototype. Synthetic sample records only; not a production GRC or SOC-performance platform.

![SEC-10 architecture](docs/architecture.svg)

## Capabilities

| Capability | v0.1 evidence |
|---|---|
| Detection quality | TP/TN/FP/FN, pass rate, precision and recall |
| Technique coverage | Tested versus untested technique catalog |
| Remediation | Mean time to remediate for resolved findings |
| SLA assurance | Open and resolved finding breach checks |
| Evidence | Test IDs, technique IDs and event references |
| Governance | Explicit as_of time and production-assurance disclaimer |

## Quick start

Requires Python 3.11+.

~~~bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
sec10-assurance --input data/assurance-input.json --output artifacts/assurance-report.json
pytest -q
~~~

## Sample metric output

The synthetic dataset contains five validation cases, a five-technique catalog and three lifecycle records. It is designed to produce a 60% validation pass rate, 80% technique test coverage and one SLA breach. These values are fixture assertions, not real operating results.

## Architecture and controls

See [HLD/LLD architecture](docs/ARCHITECTURE.md) and [threat model](docs/THREAT_MODEL.md). The metric definitions and illustrative SLA targets are documented for reproducibility. Teams must approve their own thresholds before operational adoption.

## Limitations

This prototype does not fetch actual ATT&CK data, infer coverage from live SIEM deployments, validate remediation efficacy or establish organizational control effectiveness. Metrics depend entirely on the completeness and integrity of input records.

## Responsible use

Use authorized, auditable evidence. Define denominators and thresholds before reporting. Do not compare teams or claim production performance using synthetic examples.
