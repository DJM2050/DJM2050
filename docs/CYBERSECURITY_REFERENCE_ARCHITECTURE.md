# Cybersecurity Engineering Platform — Reference Architecture (HLD/LLD)

## Purpose and implementation boundary

This document defines the target integration architecture for the SEC-01—SEC-12 engineering suite and the v2.2 SOC lab baseline. The projects are independently runnable reference prototypes. The v2.2 increment adds a canonical event schema, Wazuh 5.x WCS and Security Onion 3 Zeek/Suricata normalizers, bounded TLS-validated read-only search, deterministic cross-source correlation, a TheHive Public API v1 client with analyst-gated case promotion, a default-deny Shuffle approval contract, local hash-chain audit and CI-tested synthetic replay. It does not establish a deployed platform.

The design is local-first, evidence-centric and human-governed. No model or detection component receives authority to perform a high-impact response.

**v2.2 baseline:** Wazuh (endpoint/SIEM) + Security Onion (network visibility VM) + TheHive (case management) + Shuffle (SOAR). See [v2.2 lab runbook](../security-lab/v2.1/README.md).

![Cybersecurity platform reference architecture](CYBERSECURITY_REFERENCE_ARCHITECTURE.svg)

## 1. Capability architecture

| Platform plane | Projects | Responsibility |
|---|---|---|
| Telemetry and detection | SEC-01, SEC-04, SEC-06, SEC-08 | Normalize records, author/test detections, identify suspicious conditions and preserve source evidence |
| Correlation and context | SEC-02, SEC-09 | Link entities and attack paths; add threat-intelligence context with provenance and expiry |
| Investigation and policy | SEC-03, SEC-07 | Build evidence-grounded analyst drafts; validate agent tool proposals against static policy |
| Validation and assurance | SEC-05, SEC-10 | Run synthetic detection assertions and report test quality, technique coverage and remediation metrics |
| Software supply-chain assurance | SEC-12 | Assess SBOM and vulnerability evidence, enforce release thresholds and preserve input provenance; no scanner execution in the current offline assessor |

## 2. Logical end-to-end flow

1. **Endpoint telemetry:** Wazuh agents send endpoint events to the Wazuh manager; alert records enter the canonical event adapter.
2. **Network telemetry:** Security Onion runs as a dedicated supported VM/appliance and collects approved lab traffic through its isolated sensor interface; Zeek/Suricata records are normalized by source-specific adapters.
3. **Detection and correlation:** SEC-01/04/06/08 evaluate normalized records; SEC-02/09 add entity and intelligence context with provenance.
4. **Alert triage and case promotion:** policy-qualified findings enter TheHive as alerts with stable source references; an analyst validates evidence and promotes the alert to a case. Case IDs and source-event references remain linked.
5. **Orchestration:** Shuffle consumes approved case events and runs scoped playbooks. TheHive remains the system of record for analyst decisions.
6. **Human approval:** containment, account changes, firewall changes and other high-impact operations require explicit analyst approval and a separate auditable action boundary.
7. **Assurance:** SEC-05/10 evaluate replayed scenarios and lifecycle evidence; synthetic results are never represented as production effectiveness.

## 3. Canonical integration contracts

| Contract | Required fields | Producing / consuming projects |
|---|---|---|
| security-event/v1 | event_id, observed_at, source, event_type, severity, entities, attributes, provenance | Wazuh/Network adapters; consumers: SEC-04/05 and future adapters |
| security-detection/v1 | detection_id, rule_id, observed_at, severity, evidence_refs, technique_ids, rationale | Producers: SEC-01/04/06/08; consumers: SEC-02/03/10 |
| security-intel-match/v1 | observable, indicator_refs, sources, confidence, valid_until | SEC-09 to future case and graph adapters |
| security-case/v1 | case_id, status, priority, entity_refs, detection_refs, evidence_refs, analyst_decisions | TheHive mapping target; SEC-03 remains a stand-alone incident processor today |
| tool-policy-decision/v1 | request_id, principal, tool_id, risk_tier, decision, policy_version, approval_required | SEC-07 |
| security-validation/v1 | scenario_id, test_id, technique_id, expected, observed, evidence_refs, result | SEC-05 to SEC-10 |

The event schema is versioned at `schemas/security-event-v1.schema.json`. The Wazuh, Zeek and Suricata adapters map synthetic fixtures; the case bridge writes TheHive alert-ingestion and analyst-promotion case payload drafts and detects duplicate/colliding event IDs; the Shuffle contract maps to an authenticated webhook and User Input approval step, with no response actions enabled. An opt-in TheHive Public API v1 client now exists with HTTPS enforcement and an explicit analyst approval gate; CI uses mocked HTTP only. A local hash-chained audit ledger detects record tampering but is not immutable against privileged full-file rewrite; production requires an independent remote append-only sink. No live Wazuh/Security Onion ingestion, deployed TheHive connection, event bus, schema registry or imported Shuffle workflow is present. Project-native fields must be mapped through versioned adapters; do not silently reinterpret source data.

## 4. Trust boundaries and control plane

- **Untrusted source data:** event summaries, logs, rule files, observables and imported intelligence are data—not instructions.
- **Detection boundary:** deterministic rules emit indicators and references, not confirmed compromise verdicts.
- **Model boundary:** SEC-03 local model output is untrusted; strict schema and citation-reference checks run after generation. Citation integrity does not prove semantic truth.
- **Tool boundary:** SEC-07 applies default-deny allowlists and schemas. High-impact operations remain denied and escalated; the gateway has no executor.
- **SOAR boundary:** Shuffle apps and analyzers are treated as untrusted extensions. Use dedicated service identities, least privilege, restricted egress and explicit approval states.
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
| Project execution | Twelve project folders with local code, sample data, tests and CI; v2.2 source adapters and runtime/CTI/DFIR increments added | One orchestrated multi-service deployment |
| Data exchange | Canonical event schema, three source normalizers, local TheHive case bridge and tested Shuffle workflow contract | Live Wazuh/Security Onion ingestion, message bus and schema registry |
| SIEM/cloud/network | Offline samples and deterministic replay | Live Wazuh lab, Security Onion VM, Zeek/Suricata connectors |
| SOAR and case management | Architecture and runbook defined | Live Wazuh/Security Onion ingestion, deployed TheHive API connection, imported Shuffle playbooks and platform-verified analyst approval/audit integration |
| Agent security | Policy decisions with no tool invocation | Production gateway, verified identity, signed approvals and audit persistence |
| Local model | Optional loopback-only SEC-03 adapter | Tested local model/runtime deployment and model-quality benchmark |
| Red/purple team | Synthetic scenarios and detection assertions | Executable adversary emulation in a separately authorized isolated lab |
| Assurance | CI tests and fixture-based metrics | Production telemetry, control-owner evidence and formal operating effectiveness |

## 7. Integration sequence

1. Freeze and version the canonical event, detection, case and validation schemas.
2. **v2.2 source contract:** test Wazuh 5.x WCS and Security Onion 3 Zeek/Suricata adapters, read-only search boundaries, source IDs, timestamps and provenance against synthetic fixtures.
3. Deploy Wazuh in an isolated lab and replay a sanitized real alert through the adapter.
4. Deploy Security Onion as a separate VM; add Zeek/Suricata fixture normalization and prove source provenance.
5. Cross-source correlation and grouped TheHive-compatible case drafts are implemented offline; every original source event ID is retained and SQLite rejects replay conflicts. Add a live API connector only after exact TheHive release and least-privilege identity are validated.
6. The approval-gate workflow contract is implemented and CI-tested; import it into a disposable Shuffle instance, map its analyst approval to the platform's User Input step, and verify approval timeout and audit persistence.
7. Integrate SEC-01/04/06/08 and SEC-02/09 to the canonical event/evidence model.
8. Feed SEC-05 validation outputs into SEC-10 assurance reports with explicit dataset lineage.
9. Conduct architecture, privacy, threat-model, recovery and operational readiness reviews before any production connector.

## Engineering maturity statement

The repository provides a CI-validated cybersecurity engineering prototype suite and a v2.2 local offline pipeline: Wazuh 5.x WCS and Security Onion 3 Zeek/Suricata adapters, bounded read-only search, source-IP/time-window correlation, TheHive API v1 client tests and analyst-gated case promotion, durable idempotency, a Shuffle approval contract, hash-chained audit evidence, deployment runbook, host preflight and threat model. SEC-04 adds ATT&CK/pySigma validation, SEC-06 adds Falco/Tetragon runtime normalizers, SEC-09 adds offline STIX 2.1 exchange, and SEC-11 adds endpoint snapshot triage; SEC-12 adds offline SBOM/vulnerability policy assessment with fail-closed severity handling and input hashes. It is not a production SOC, XDR, SIEM, SOAR, cloud posture platform or deployed AI security product. Production claims require live integrations, operating evidence and assurance gates.
