# SEC-10 Architecture — Purple-Team Metrics & Assurance

## High-level design

SEC-10 consumes a declared technique catalog, expected-versus-observed validation records and finding lifecycle data. It computes detection quality, technique coverage and remediation metrics with traceable inputs.

~~~mermaid
flowchart LR
  A[Technique catalog] --> D[Input validation]
  B[Detection test results] --> D
  C[Finding lifecycle records] --> D
  D --> E[Confusion matrix]
  D --> F[Technique coverage]
  D --> G[Remediation SLA]
  E --> H[Assurance report]
  F --> H
  G --> H
  H --> I[Governance review]
~~~

## Metric definitions

| Metric | Calculation |
|---|---|
| Validation pass rate | (TP + TN) / total declared test cases |
| Precision | TP / (TP + FP), when denominator is non-zero |
| Recall | TP / (TP + FN), when denominator is non-zero |
| False positive | Expected false, observed true |
| False negative | Expected true, observed false |
| Technique coverage | Unique techniques with a test / catalog size |
| Mean time to remediate | Mean closed_at - opened_at for resolved findings |
| SLA breach | Elapsed time exceeds severity target at resolution or as_of for open findings |

Severity targets in v0.1 are illustrative: critical 24h, high 72h, medium 168h and low 720h. Organizations must approve and configure their own service-level objectives before operational use.

## Data and trust contracts

Every test has a stable ID, technique ID, boolean expected/observed values and evidence event ID list. Findings have unique IDs, severity, state and timezone-aware lifecycle timestamps. The report records the as_of timestamp used for open-finding age calculations.

## Limitations

The engine does not derive organization-wide ATT&CK coverage, ingest live SIEM outcomes, calculate statistically calibrated metrics or validate remediation quality. Metrics are only as reliable as their declared input data. It is a local reporting prototype, not a GRC or SOC performance platform.
