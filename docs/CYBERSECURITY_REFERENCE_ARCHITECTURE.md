# Cybersecurity Engineering Platform — Reference Architecture (HLD/LLD)

## Purpose and implementation boundary

This document defines the target integration architecture for the SEC-01—SEC-10 engineering suite. The projects are independently runnable reference prototypes. Their current local JSON interfaces are not yet connected into one deployed platform; the interfaces below are the integration contracts to standardize in a later integration increment.

The design is local-first, evidence-centric and human-governed. No model or detection component receives authority to perform a high-impact response.

![Cybersecurity platform reference architecture](CYBERSECURITY_REFERENCE_ARCHITECTURE.svg)

## 1. Capability architecture

| Platform plane | Projects | Responsibility |
|---|---|---|
| Telemetry and detection | SEC-01, SEC-04, SEC-06, SEC-08 | Normalize records, author/test detections, identify suspicious conditions and preserve source evidence |
| Correlation and context | SEC-02, SEC-09 | Link entities and attack paths; add threat-intelligence context with provenance and expiry |
| Investigation and policy | SEC-03, SEC-07 | Build evidence-grounded analyst drafts; validate agent tool proposals against static policy |
| Validation and assurance | SEC-05, SEC-10 | Run synthetic detection assertions and report test quality, technique coverage and remediation metrics |

## 2. Logical end-to-end flow

1. **Telemetry intake:** source adapters produce normalized security events. SEC-01, SEC-06 and SEC-08 currently accept project-specific local JSON contracts.
2. **Detection evaluation:** SEC-04 validates detection-rule definitions and replays records. SEC-01 and SEC-06/08 provide their own deterministic detection outputs.
3. **Context enrichment:** SEC-02 can relate evidence-bearing entities; SEC-09 matches observables against local, time-bounded indicators while preserving source provenance.
4. **Case assembly:** a future case adapter will combine findings and references into a stable case envelope. SEC-03 currently ingests its own incident/evidence format and produces a deterministic assessment plus optional local-model draft.
5. **Governed tool decision:** SEC-07 evaluates proposed tools and argument payloads. It is decision-only and does not invoke those tools.
6. **Validation and assurance:** SEC-05 validates synthetic scenarios against declared detections; SEC-10 calculates metrics from submitted evaluation and finding-lifecycle records.

## 3. Canonical integration contracts (target)

| Contract | Required fields | Producing / consuming projects |
|---|---|---|
| security-event/v1 | event_id, observed_at, source, event_type, severity, entities, attributes, provenance | Producers: SEC-01/06/08; consumers: SEC-04/05 and future adapters |
| security-detection/v1 | detection_id, rule_id, observed_at, severity, evidence_refs, technique_ids, rationale | Producers: SEC-01/04/06/08; consumers: SEC-02/03/10 |
| security-intel-match/v1 | observable, indicator_refs, sources, confidence, valid_until | SEC-09 to future case and graph adapters |
| security-case/v1 | case_id, status, priority, entity_refs, detection_refs, evidence_refs, analyst_decisions | Future integration envelope; SEC-03 remains a stand-alone incident processor today |
| tool-policy-decision/v1 | request_id, principal, tool_id, risk_tier, decision, policy_version, approval_required | SEC-07 |
| security-validation/v1 | scenario_id, test_id, technique_id, expected, observed, evidence_refs, result | SEC-05 to SEC-10 |

These are logical contracts, not claims that a shared event bus, schema registry or cross-project API already exists. Project-native fields must be mapped through versioned adapters; do not silently reinterpret source data.

## 4. Trust boundaries and control plane

- **Untrusted source data:** event summaries, logs, rule files, observables and imported intelligence are data—not instructions.
- **Detection boundary:** deterministic rules emit indicators and references, not confirmed compromise verdicts.
- **Model boundary:** SEC-03 local model output is untrusted; strict schema and citation-reference checks run after generation. Citation integrity does not prove semantic truth.
- **Tool boundary:** SEC-07 applies default-deny allowlists and schemas. High-impact operations remain denied and escalated; the gateway has no executor.
- **Human decision boundary:** authorized analysts validate context and approve any high-impact action in a separate operational system.
- **Assurance boundary:** SEC-05/10 report only supplied test/evaluation evidence; synthetic metrics do not establish production security effectiveness.

## 5. Non-functional requirements for a production integration

| Area | Required target before production |
|---|---|
| Identity and access | Federated identities, service-to-service authentication, scoped RBAC/ABAC, credential rotation |
| Data protection | Encryption in transit/at rest, retention schedules, minimization, tenant isolation and secrets scanning |
| Evidence integrity | Immutable audit records, source signatures where available, clock synchronization and provenance |
| Reliability | Queue/back-pressure policy, retries with idempotency, dead-letter handling, backup and recovery tests |
| Observability | Structured application logs, metrics, traces, service health and alert ownership |
| AI governance | Model inventory, prompt/version traceability, local inference controls, evaluation and human oversight |
| Change management | Versioned schemas, compatibility tests, signed releases, dependency/SBOM review and rollback |
| Security assurance | Threat models, abuse-case tests, independent review, penetration testing and operational acceptance |

## 6. Current versus target state

| Capability | Current evidence | Not yet implemented |
|---|---|---|
| Project execution | Ten project folders with local code, sample data, tests, documentation and CI | One orchestrated multi-service deployment |
| Data exchange | Project-specific JSON input/output contracts | Canonical cross-project event bus and schema registry |
| SIEM/cloud/network | Offline samples and deterministic replay | Live Wazuh, cloud, Kubernetes, Zeek or Suricata connectors |
| Agent security | Policy decisions with no tool invocation | Production gateway, verified identity, signed approvals and audit persistence |
| Local model | Optional loopback-only SEC-03 adapter | Tested local model/runtime deployment and model-quality benchmark |
| Red/purple team | Synthetic scenarios and detection assertions | Executable adversary emulation in a separately authorized isolated lab |
| Assurance | CI tests and fixture-based metrics | Production telemetry, control-owner evidence and formal operating effectiveness |

## 7. Integration sequence

1. Freeze and version the canonical event, detection, case and validation schemas.
2. Build an adapter conformance suite; require round-trip provenance and event-ID preservation.
3. Integrate SEC-01/04/06/08 to a local event/detection interface without adding response privileges.
4. Connect SEC-02/09 enrichment to the shared evidence-reference model.
5. Add a case adapter for SEC-03; retain analyst approval and citation checks.
6. Keep SEC-07 as a separate policy decision point; do not put credentials or action execution inside the model.
7. Feed SEC-05 validation outputs into SEC-10 assurance reports with explicit dataset lineage.
8. Conduct architecture, privacy, threat-model and operational readiness reviews before any live connector or production deployment.

## Engineering maturity statement

The repository provides a **CI-validated cybersecurity engineering prototype suite**. It is not a production SOC, XDR, SIEM, SOAR, cloud posture platform or deployed AI security product. Production claims require the live integrations, operating evidence and assurance gates described above.
