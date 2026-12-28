# SEC-06 Architecture — Cloud & Kubernetes Threat Detection

## High-level design

Cloud, Kubernetes and runtime telemetry pass through source-specific normalizers, a shared event contract, deterministic policy checks and an evidence-linked report. The implementation reads local JSON fixtures/exports only.

~~~mermaid
flowchart LR
  CLOUD[Cloud and Kubernetes audit JSON] --> C[Shared event contract]
  FALCO[Falco JSON alerts] --> NF[Falco normalizer]
  TET[Tetragon process_exec JSON] --> NT[Tetragon normalizer]
  NF --> C
  NT --> C
  C --> V[Schema and timestamp validation]
  V --> D[Deterministic detection rules]
  D --> E[Severity and recommendation mapping]
  E --> F[Evidence-linked JSON report]
  F --> G[Human platform owner]
~~~

## Detection catalogue

| Rule ID | Condition | Severity | Analyst action |
|---|---|---|---|
| K8S-001 | Pod metadata declares privileged container | Critical | Validate workload and approved exception |
| K8S-002 | Role binding references cluster-admin | Critical | Review subject, change record and privilege scope |
| K8S-003 | system:anonymous performs API read | High | Review API server exposure and anonymous auth |
| CLOUD-001 | Object storage public access flag is true | High | Verify intended exposure and least privilege |
| CLOUD-002 | Security group/firewall ingress open to world | High | Replace broad source scope with required ranges |
| RUNTIME-001 | Shell/interpreter process in a container context | High | Validate workload, parent process and approved debug activity |
| RUNTIME-002 | Process binary under temporary filesystem path | Medium | Verify image provenance and deployment context |
| RUNTIME-003 | Web-facing process spawned interpreter | High | Review request logs and process ancestry |

## Low-level data contract

Each event carries event_id, timezone-aware timestamp, source, kind, action, identity, resource and an attributes object. Event identifiers must be unique. The analyzer accepts kubernetes_audit, cloud_audit, falco_runtime and tetragon_runtime sources. Falco mapping follows its documented JSON output keys (time, rule, priority, hostname, tags, output_fields). Tetragon mapping supports documented process_exec JSON records (process.exec_id, pid, uid, binary, arguments, pod/container metadata, node_name and time).

## Limitations

This is an illustrative normalized-event engine. It does not parse complete provider-native AWS, Azure or GCP schemas, call Kubernetes APIs, inspect live clusters, connect to Falco/Tetragon, support all runtime event types, evaluate admission policies or modify cloud configuration. Production use requires provider-specific parsers, versioned schemas, access controls, scale testing and operational review.
