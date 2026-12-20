# Enterprise Infrastructure Operations Lab

**Status:** Runnable integrated reference lab · synthetic scenario · automated tests

## What it demonstrates

A single local scenario traverses five of the infrastructure portfolio's capabilities:

1. **INF-11 CMDB context:** checks configuration-item identifiers and dependency references.
2. **INF-10 telemetry assessment:** evaluates declared network measurements against thresholds.
3. **INF-16 event correlation:** groups related events by service and correlation key.
4. **INF-12 ITSM lifecycle:** submits a synthetic incident through role-checked state transitions.
5. **INF-18 investment governance:** evaluates whether a proposed corrective investment has the required reviews and approval evidence.

The lab adds cross-system linkage checks so event service IDs and telemetry device IDs must resolve to CMDB items. It reuses the existing INF-12, INF-16 and INF-18 Python logic directly.

## Run locally

Requires Python 3.11+ and no third-party packages.

```bash
python -m unittest discover -s labs/enterprise-infrastructure-operations-lab/tests -v
python labs/enterprise-infrastructure-operations-lab/src/operations_lab.py
```

Write a report to a file:

```bash
python labs/enterprise-infrastructure-operations-lab/src/operations_lab.py --output operations-report.json
```

## Run with Docker

```bash
docker build -f labs/enterprise-infrastructure-operations-lab/Dockerfile -t bari-infrastructure-ops-lab .
docker run --rm bari-infrastructure-ops-lab
```

## Expected interpretation

The bundled scenario should return `REVIEW_REQUIRED`: telemetry is degraded, a correlated event group exists, the synthetic incident can reach `Resolved`, but the investment proposal remains on `HOLD` because approval and review evidence is pending. Ticket resolution does not authorize spending or bypass governance.

## Architecture flow

```mermaid
flowchart LR
  A[CMDB: INF-11] --> F[Cross-system linkage]
  B[Telemetry: INF-10] --> C[Threshold assessment]
  C --> F
  D[Events: INF-16] --> E[Correlation]
  E --> F
  F --> G[ITSM incident: INF-12]
  G --> H[Governance review: INF-18]
  H --> I[Evidence report]
```

## Security and operational boundaries

- All records are synthetic; no customer, employer or production data is included.
- The lab is local and read-only with respect to external systems.
- It does not connect to routers, switches, SNMP/gNMI, Prometheus, Grafana, cloud APIs, an identity provider, a production CMDB, service desk, ERP or procurement platform.
- It does not execute remediation or approve expenditure.
- Correlation supports triage; it does not establish root cause.
- A successful run validates only the included deterministic logic and test cases.

## Evidence classification

**Prototype / automated-test verified** when the local test suite and CI pass. This is not a production deployment, live integration, independent security review or field validation.
