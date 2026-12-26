# SEC-06 Architecture — Cloud & Kubernetes Threat Detection

## High-level design

Normalized cloud and Kubernetes audit records pass through an input contract, deterministic policy checks and an evidence-linked report. The current implementation reads local JSON only.

~~~mermaid
flowchart LR
  A[Local JSON audit export] --> B[Schema and timestamp validation]
  B --> C[Normalized event model]
  C --> D[Deterministic detection rules]
  D --> E[Severity and recommendation mapping]
  E --> F[Evidence-linked JSON report]
  F --> G[Human cloud or platform owner]
~~~

## Detection catalogue

| Rule ID | Condition | Severity | Analyst action |
|---|---|---|---|
| K8S-001 | Pod metadata declares privileged container | Critical | Validate workload and approved exception |
| K8S-002 | Role binding references cluster-admin | Critical | Review subject, change record and privilege scope |
| K8S-003 | system:anonymous performs API read | High | Review API server exposure and anonymous auth |
| CLOUD-001 | Object storage public access flag is true | High | Verify intended exposure and least privilege |
| CLOUD-002 | Security group/firewall ingress open to world | High | Replace broad source scope with required ranges |

## Low-level data contract

Each event carries event_id, timezone-aware timestamp, source, kind, action, identity, resource and an attributes object. Event identifiers must be unique. The analyzer accepts only kubernetes_audit and cloud_audit source labels.

## Limitations

This is an illustrative normalized-event engine. It does not parse provider-native AWS, Azure or GCP schemas, call Kubernetes APIs, inspect live clusters, evaluate admission policies or modify cloud configuration. Production use requires provider-specific parsers, versioned schemas, access controls, scale testing and operational review.
