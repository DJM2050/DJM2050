# Cybersecurity Competitive Engineering Benchmark — 2026-12-28

**Scope:** compare the portfolio's SEC-01–SEC-12 projects and v2.2 SOC lab against mature, widely adopted open-source security repositories. This is an engineering capability benchmark, not a claim that BARI should clone or replace those products.

**Repository boundary:** this repository is the DJM2050 public portfolio/profile hub and contains the SEC-01–SEC-10 reference implementations. The related `BARI_AI_ML_Agentic_Portfolio_v2.2.0` repository is the broader AI/agentic engineering portfolio. Cybersecurity source code, test evidence and project maturity statements in this benchmark refer to this repository unless a different repository is explicitly linked.

**Star snapshot:** public GitHub star counts observed on 2026-12-28. Counts are rounded to the nearest 100 where shown; they change continuously and are only an adoption signal—not a measure of security quality, support, or correctness.

## 1. Upstream benchmark set

The following exact star counts were read from the public GitHub repository metadata API on **2026-12-28**. Counts are a time-stamped adoption signal, not a quality, security, maintenance or product ranking. Repositories have different scopes and cannot be compared as interchangeable products.

| Upstream repository | Stars | Capability | Engineering pattern to adopt |
|---|---:|---|---|
| [Trivy](https://github.com/aquasecurity/trivy) | 41,452 | Vulnerability, misconfiguration, secret and SBOM scanning | Multi-target scanners, policy-as-code integration, machine-readable reports and CI gates |
| [osquery](https://github.com/osquery/osquery) | 23,927 | SQL-based endpoint instrumentation | Stable endpoint schema, query packs, fleet scheduling and extensions |
| [Wazuh](https://github.com/wazuh/wazuh) | 18,480 | Endpoint security, SIEM and XDR | Agent lifecycle, rule/integration ecosystem, index-backed telemetry and upgrade discipline |
| [CrowdSec](https://github.com/crowdsecurity/crowdsec) | 16,380 | Collaborative behavior-based detection and response | Parser/scenario separation, explainable decisions, community intelligence and remediation boundaries |
| [Sigma](https://github.com/SigmaHQ/sigma) | 11,843 | Vendor-neutral detection rules | Portable rule format, taxonomy, contribution model, validation and backend conversion |
| [OpenCTI](https://github.com/OpenCTI-Platform/opencti) | 10,695 | Cyber threat intelligence knowledge platform | Typed intelligence objects, relationships, provenance, connectors and lifecycle management |
| [Falco](https://github.com/falcosecurity/falco) | 9,764 | Cloud-native runtime detection | Runtime event sources, rules, plugins, metadata enrichment and low-latency detection |
| [Zeek](https://github.com/zeek/zeek) | 8,409 | Network protocol analysis and telemetry | Protocol-aware structured logs, event semantics and extensibility |
| [Arkime](https://github.com/Arkime/arkime) | 7,626 | Large-scale packet capture and session indexing | Searchable packet/session evidence, retention controls and analyst pivoting |
| [Fleet](https://github.com/fleetdm/fleet) | 7,458 | osquery fleet management and endpoint operations | Fleet enrollment, query scheduling, policy reporting and multi-platform operations |
| [Suricata](https://github.com/OISF/suricata) | 7,093 | Network IDS/IPS and network security monitoring | Signature detection, protocol inspection, EVE telemetry and performance tuning |
| [MISP](https://github.com/MISP/MISP) | 6,831 | Threat intelligence sharing | Indicator/event relationships, sharing controls, confidence, taxonomy and API contracts |
| [Security Onion](https://github.com/Security-Onion-Solutions/securityonion) | 5,095 | Integrated threat hunting and security monitoring distribution | Opinionated deployment, sensor lifecycle, SOC workflows and bundled tool integration |
| [Velociraptor](https://github.com/Velocidex/velociraptor) | 4,653 | Endpoint DFIR and collection | Artifact/query packs, fleet-scale collection, forensic provenance and investigator workflows |
| [Tracecat](https://github.com/TracecatHQ/tracecat) | 3,974 | Agentic security automation and case management | Durable workflows, explicit state, typed integrations, cases and operational metrics |
| [Chainsaw](https://github.com/WithSecureOpenSource/chainsaw) | 3,800 | Rapid Windows forensic artifact hunting | Fast artifact search, Sigma integration and reproducible triage |
| [Hayabusa](https://github.com/Yamato-Security/hayabusa) | 3,598 | Sigma-based Windows event hunting and timeline generation | Timeline-centric triage, rule packs and analyst-friendly output |
| [Shuffle](https://github.com/Shuffle/Shuffle) | 2,540 | Security orchestration and automation | OpenAPI-driven integrations, workflow authoring and reusable app ecosystem |
| [DFIR-IRIS](https://github.com/dfir-iris/iris-web) | 1,691 | Collaborative incident response | Analyst collaboration, evidence, tasks, timeline and case ownership |

**TheHive note:** TheHive 6 is distributed commercially; the older public TheHive repository is not a like-for-like current open-source code benchmark. Keep TheHive as an integration target, but evaluate licensing, deployment and supported API versions independently.

## 2. Portfolio baseline and structure

As of the same snapshot, [DJM2050/DJM2050](https://github.com/DJM2050/DJM2050) has 1 star and is described by GitHub as a profile configuration repository; it has no repository licence declared and GitHub Issues are disabled. The related [BARI_AI_ML_Agentic_Portfolio_v2.2.0](https://github.com/DJM2050/BARI_AI_ML_Agentic_Portfolio_v2.2.0) has 2 stars and is the broader AI/agentic portfolio, not the home of SEC-01–SEC-11 implementation code. These numbers are the starting baseline, not a quality judgement.

**Structural gap:** security engineering source code currently lives inside the profile hub rather than a dedicated product repository. The repository now has CONTRIBUTING.md, SECURITY.md, CODEOWNERS, a pull-request template and a licensing/provenance policy. Remaining structural work: create a dedicated BARI cybersecurity repository, decide the licence with legal/ownership implications in mind, enable Issues and Discussions, establish maintainers/release governance, and generate release SBOMs. No licence has been selected because that is an ownership decision.

## 3. Current portfolio position

The portfolio now has twelve original project tracks:

- SEC-01 AI-Native XDR & Threat Detection
- SEC-02 Entity Graph & Attack-Path Analytics
- SEC-03 AI SOC Copilot
- SEC-04 Detection Engineering Workbench
- SEC-05 Purple-Team Validation Lab
- SEC-06 Cloud & Kubernetes Threat Detection
- SEC-07 AI Agent Security Gateway
- SEC-08 Network Detection & Response
- SEC-09 Threat Intelligence Fusion
- SEC-10 Purple-Team Metrics & Assurance
- SEC-11 Endpoint Threat Hunting & DFIR
- SEC-12 Software Supply Chain Assurance
- SEC-12 Software Supply Chain Assurance

SEC-12 adds an offline CycloneDX 1.4–1.6 subset and Trivy JSON assessment gate with duplicate component rejection, severity accounting, unknown-severity fail-closed behavior and input SHA-256 evidence; it consumes scanner outputs and does not execute scanners. SEC-12 adds an offline CycloneDX 1.4–1.6 subset and Trivy JSON assessment gate with duplicate component rejection, severity accounting, unknown-severity fail-closed behavior and input SHA-256 evidence; it consumes scanner outputs and does not execute scanners. The v2.2 integration lab adds synthetic Wazuh 5.x WCS and Security Onion 3 Zeek/Suricata adapters, bounded read-only Elasticsearch-compatible search, cross-source correlation, TheHive alert/case payloads, analyst-gated API methods, a Shuffle approval contract and local hash-chain audit evidence. SEC-04 adds ATT&CK-aware rule quality gates plus official pySigma parser/generic test-backend validation. SEC-06 adds documented-subset Falco/Tetragon runtime normalizers. SEC-09 adds bounded offline STIX 2.1 exchange. SEC-11 adds offline endpoint triage and a complete per-record evidence hash manifest. CI validates the offline pipeline. No live platform integration or production operation is claimed.

## 3. Capability gap analysis

| Capability benchmark | Mature upstream pattern | Current portfolio gap | Priority |
|---|---|---|---|
| Detection engineering | Sigma's broad rule corpus, taxonomy, validation and backend conversion | SEC-04 now has an ATT&CK-tagged rule catalogue, metadata linting, positive/negative replay and official pySigma 2.5.0 parser/generic test-backend CI; no target-SIEM backend conversion or labelled detection-quality evaluation | P0 |
| Endpoint visibility / DFIR | osquery query packs and Velociraptor artifacts | SEC-11 now parses supplied snapshots and hashes every record; still lacks live read-only adapters, signed collector identity and immutable chain of custody | P1 |
| Network detection | Zeek protocol telemetry + Suricata signature alerts | Offline normalizers exist; no real PCAP replay, source schema conformance against a deployed sensor, throughput or loss measurement | P1 |
| Runtime / Kubernetes | Falco and Tetragon event/policy model | SEC-06 is offline event analysis; no Falco/Tetragon fixture contract, Kubernetes audit feed, policy test or runtime benchmark | P1 |
| Threat intelligence | MISP/OpenCTI typed objects, provenance and connectors | SEC-09 now supports a bounded offline STIX 2.1 Bundle subset with source identity and external-reference preservation; no TAXII/MISP/OpenCTI live connectors, confidence calibration, source reliability or revocation sync | P1 |
| Incident response | IRIS/Tracecat/Shuffle durable cases and workflows | Local TheHive payload/API client and Shuffle contract exist; no deployed case platform, workflow state, retry/DLQ, SLA or analyst UX evidence | P1 |
| Detection validation | Atomic Red Team/Caldera-style repeatable validation and rule tests | SEC-05 synthetic scenarios are safe and useful, but lack a versioned ATT&CK test catalogue, precision/recall dataset, baseline comparisons and signed evidence bundles | P1 |
| Cloud security | Cloud posture and workload detection integrated with cloud APIs and CI | SEC-06 has no live cloud account integration, IaC scanning evidence, workload policy conformance or multi-cloud normalization | P2 |
| Software supply chain | Trivy/Syft/Grype and GitHub dependency tooling provide scan outputs, SBOMs, advisories and policy integration | SEC-12 v0.1 consumes CycloneDX and Trivy JSON and records input hashes; it still lacks full schema validation, VEX, license policy, provenance verification and scanner execution | P0 |
| Software supply chain | Trivy/Syft/Grype and GitHub dependency tooling provide scan outputs, SBOMs, advisories and policy integration | SEC-12 v0.1 consumes CycloneDX and Trivy JSON and records input hashes; it still lacks full schema validation, VEX, license policy, provenance verification and scanner execution | P0 |
| Platform engineering | Mature repos provide packaging, reproducible deploys, upgrade paths and operations | Projects have individual tests and workflows; need a unified dev environment, version matrix, dependency/SBOM controls, release artefacts and compatibility tests | P0 |
| Product experience | Mature platforms provide usable investigation, search and case workflows | Portfolio is primarily CLI/docs; no unified analyst console, evidence explorer, rule catalogue UI or operational dashboards | P2 |
| Governance and trust | Maintainer processes, contribution standards, security policy, licensing and release governance | Need repository-wide ownership, license/provenance inventory, supported-version policy, threat-model coverage and contribution/release discipline | P0 |

## 4. Differentiation strategy

Do not attempt to outbuild Wazuh, Zeek, Suricata, Falco, osquery, Velociraptor, MISP or OpenCTI as standalone replacements. Build the connective tissue those products do not provide together:

1. **Evidence-first security data plane:** versioned event, detection, observable, case and validation contracts with provenance and replayable evidence.
2. **Governed AI-assisted SOC:** retrieval-grounded analyst assistance, tool policy enforcement, explicit approvals, decision audit and deterministic fallback.
3. **Cross-domain detection assurance:** ATT&CK-mapped rules, data-source coverage, scenario replay, false-positive measurement and remediation tracking.
4. **Sovereign and hybrid deployment patterns:** local-first, offline-capable workflows; constrained egress; secret isolation; low-resource lab profiles; auditable upgrades.
5. **Interoperability over lock-in:** source-specific adapters for Wazuh, Zeek, Suricata, Sigma, osquery, Velociraptor, Falco, MISP/OpenCTI and case/automation platforms.

The portfolio should be positioned as a security engineering reference platform and integration accelerator—not a drop-in replacement for upstream products.

## 5. Implementation programme

### P0 — engineering credibility

- [x] Upgrade SEC-04 into an ATT&CK-aware detection catalogue with strict metadata linting, stable rule IDs, duplicate detection, severity/status governance, technique coverage and pySigma 2.5.0 parser/test-backend validation. [ ] Add target-SIEM backend conversion and labelled detection-quality evaluation.
- Add rule-level positive and negative test fixtures; report match rate, false-positive rate, false-negative rate, precision and recall only when labelled ground truth exists.
- [x] Add Python dependency vulnerability auditing and CycloneDX 1.6 SBOM generation for SEC-04, SEC-06, SEC-09 and SEC-11 in a scheduled/PR CI workflow. The 2026-12-28 run passed for all four environments with zero known third-party package vulnerabilities; editable local project packages are reported as not present on PyPI and are not covered by pip-audit. [ ] Extend to all project environments and release artifacts; add secret scanning, action SHA pinning, format/type gates and signed provenance.
- [x] Add SEC-12 offline CycloneDX/Trivy evidence assessment with duplicate detection, severity policy, unknown-severity fail-closed behavior, SHA-256 input provenance, unit tests and synthetic CI artifact. [ ] Add full schema validation, VEX/exception expiry, licence policy, signed in-toto/SLSA provenance and pinned scanner execution in isolated CI.
- [x] Add SEC-12 offline CycloneDX/Trivy evidence assessment with duplicate detection, severity policy, unknown-severity fail-closed behavior, SHA-256 input provenance, unit tests and synthetic CI artifact. [ ] Add full schema validation, VEX/exception expiry, licence policy, signed in-toto/SLSA provenance and pinned scanner execution in isolated CI.
- Add compatibility matrix and reproducible local test instructions.

### P1 — operational depth

- [x] Build SEC-11 Endpoint Threat Hunting & DFIR v0.1: offline snapshot validation, deterministic triage, complete per-record SHA-256 evidence manifest and CI tests. [ ] Add read-only osquery/Velociraptor export adapters, signed collector identity and immutable chain of custody; no remote collection or destructive response in the first release.
- Extend SEC-08 with PCAP-derived or documented synthetic Zeek/Suricata replay, schema conformance and packet-loss/throughput measurement where a real lab exists.
- [x] Extend SEC-06 with documented-subset Falco/Tetragon JSON normalizers, Kubernetes/cloud audit checks and synthetic runtime replay in CI. [ ] Validate against live version-pinned Falco/Tetragon and Kubernetes sources in an isolated cluster.
- Extend SEC-09 with STIX 2.1 import/export and a MISP/OpenCTI adapter contract; live API integration remains credential- and environment-gated.
- Add case workflow resilience: idempotency, retries, dead-letter records, approval expiry, state transitions and analyst-visible audit.

### P2 — product and ecosystem

- Build a unified analyst evidence explorer and rule catalogue UI only after stable APIs and schemas exist.
- Add multi-tenant isolation, role-based access, retention policy, disaster recovery and operational SLO evidence.
- Publish reproducible releases, SBOMs, signed checksums and versioned container/deployment profiles.
- Add performance and resilience test harnesses using synthetic workloads and explicit test budgets.

## 6. Acceptance criteria

A capability moves from prototype to lab-integrated only when:

- the exact upstream version and API/schema are recorded;
- the integration uses least privilege and TLS with secrets outside Git;
- representative, sanitized events are tested against a pinned schema;
- event identity, timestamp, source provenance and data classification survive normalization;
- retries and duplicate delivery are deterministic;
- security tests cover malformed input, access control and failure paths;
- the test run publishes machine-readable evidence;
- a rollback and operator runbook exist.

A passing unit test is not a live integration. A successful synthetic replay is not an operational effectiveness claim.

## 7. Reference sources

- Wazuh: https://github.com/wazuh/wazuh
- Sigma: https://github.com/SigmaHQ/sigma
- Zeek: https://github.com/zeek/zeek
- Suricata: https://github.com/OISF/suricata
- OpenCTI: https://github.com/OpenCTI-Platform/opencti
- MISP: https://github.com/MISP/MISP
- osquery: https://github.com/osquery/osquery
- Velociraptor: https://github.com/Velocidex/velociraptor
- Falco: https://github.com/falcosecurity/falco
- Tetragon: https://github.com/cilium/tetragon
- Tracecat: https://github.com/TracecatHQ/tracecat
- DFIR-IRIS: https://github.com/dfir-iris/iris-web
- Shuffle: https://github.com/Shuffle/Shuffle


## 8. 90-day execution sequence

| Window | Delivery | Exit evidence |
|---|---|---|
| Days 0–30 | Resolve repository structure and licence; decide whether the profile hub remains an index or security code moves to a dedicated BARI cybersecurity repository. Complete SBOM and dependency audit for all active Python projects. Publish tagged v0.2 releases for SEC-04, SEC-06, SEC-09 and SEC-11. | Maintainer/ownership decision, SPDX licence decision, versioned release notes, CI green, dependency audit report and CycloneDX SBOM artifacts. |
| Days 31–60 | Deploy the Wazuh/Security Onion/TheHive/Shuffle lab on an approved isolated Linux/x86-64 host. Validate real event schemas and read-only access. Add endpoint query export adapters and PCAP replay. | Version-pinned lab inventory, representative sanitized events, read-only integration tests, alert/case approval evidence, rollback/runbook and resource metrics. |
| Days 61–90 | Build the first analyst-facing evidence explorer over stable APIs; integrate governed AI summaries with retrieval, tool allowlists, human approvals and audit; publish operational performance and detection-quality measurements. | Usability test, latency/throughput benchmarks, labelled detection dataset, precision/recall report, audit evidence, documented limitations and public demo. |

**Critical path:** live deployment is blocked until an isolated host and platform versions are confirmed. Creating a new GitHub repository, selecting a licence, enabling Issues/Discussions and moving existing project history are separate ownership decisions; they are not performed automatically by this benchmark change.


## 9. Skills coverage applied to the portfolio

| Engineering discipline | Applied project/workstream | Remaining depth |
|---|---|---|
| Security architecture and data engineering | v2.2 canonical event contracts, provenance, source-specific adapters and correlation | Versioned cross-project schemas, data classification, retention and multi-tenant isolation |
| Detection engineering | SEC-04 ATT&CK catalogue, Sigma-inspired rules, official pySigma parser/test backend, positive/negative replay | Target-SIEM backend conversion, Sigma correlation rules, labelled precision/recall and rule lifecycle |
| Network security monitoring | SEC-08 plus Zeek/Suricata normalizers in the SOC lab | Real PCAP replay, throughput, packet-loss and live parser conformance |
| Cloud and Kubernetes security | SEC-06 cloud/Kubernetes checks plus Falco/Tetragon runtime normalizers | Live cluster and eBPF telemetry, admission policy validation and performance overhead |
| Endpoint threat hunting and DFIR | SEC-11 snapshot validation, deterministic triage and per-record evidence hashes | osquery/Velociraptor export adapters, signed collector attestations and immutable chain of custody |
| Threat intelligence engineering | SEC-09 provenance, confidence, expiry/revocation and STIX 2.1 subset exchange | Full STIX validation, TAXII 2.1, MISP/OpenCTI connectors, feed trust and confidence calibration |
| SOAR and incident response | TheHive API v1 client, analyst approval gate, Shuffle contract and audit ledger | Live platform deployment, workflow retries/DLQ, case SLA, analyst UX and remote immutable audit sink |
| AI security and agent governance | SEC-03 SOC Copilot and SEC-07 Agent Security Gateway | Retrieval evaluation, prompt-injection corpus, tool-call policy tests, model evaluation and human-override drills |
| DevSecOps and software supply chain | CI tests, pip-audit and CycloneDX 1.6 SBOMs for four active Python projects | Secret scanning, signed provenance, action SHA pinning, complete repository SBOM and release attestations |
| Governance and secure engineering | Threat models, SECURITY.md, CONTRIBUTING.md, CODEOWNERS and licensing/provenance policy | Dedicated product repository, licence decision, Issues/Discussions, maintainers, release cadence and vulnerability SLA |
| Product design and operator experience | Architecture diagrams, runbooks and machine-readable evidence artifacts | Unified analyst console, search UX, case timeline, accessibility and usability studies |


## 10. 2026-12-28 benchmark refresh and engineering response

### Repository-level comparison

| Repository | Stars at snapshot | Primary role | Current portfolio relationship |
|---|---:|---|---|
| [DJM2050/DJM2050](https://github.com/DJM2050/DJM2050) | 1 | Public profile hub and cybersecurity portfolio index | Contains SEC-01–SEC-12 reference code and cybersecurity engineering documentation; Issues are currently disabled; no repository licence is declared. |
| [DJM2050/BARI_AI_ML_Agentic_Portfolio_v2.2.0](https://github.com/DJM2050/BARI_AI_ML_Agentic_Portfolio_v2.2.0) | 2 | Broader BARI AI/ML and agentic engineering portfolio | Separate portfolio with its own AI/agentic labs and workflows; 5 open issues at snapshot; no SPDX licence is declared. |

**Structural priority:** preserve the profile repository as a discoverability/index layer long term, while evaluating a dedicated BARI cybersecurity product repository for versioned packages, issues, discussions, releases, security advisories and maintainers. Do not move repository history or select a licence without an explicit ownership decision.

### Highest-value capability gaps

1. **Detection quality and interoperability:** add target-specific Sigma backend conversion and labelled precision/recall evaluation; do not infer effectiveness from rule count or ATT&CK tags.
2. **Supply-chain assurance:** expand SEC-12 from report assessment to full CycloneDX/SPDX validation, VEX, exception expiry, licence obligations and signed build provenance.
3. **Endpoint evidence:** add read-only osquery/Fleet and Velociraptor export adapters, signed collector identity and evidence chain-of-custody controls.
4. **Network investigation:** add PCAP-derived Zeek/Suricata fixtures, Arkime session pivots and reproducible performance/loss measurements.
5. **Collaborative response:** add explicit case state transitions, retry/DLQ, approval expiry, analyst task/timeline UX and remote immutable audit storage.
6. **Runtime and cloud security:** validate Falco/Tetragon/Kubernetes mappings against pinned live lab versions and add IaC/image scanning through Trivy.
7. **Product engineering:** publish a versioned compatibility matrix, reproducible container profiles, signed releases, SBOMs, operator runbooks and support policy.

### Differentiation thesis

BARI should not attempt to recreate mature endpoint agents, packet engines, threat-intelligence platforms or scanners. The differentiated product opportunity is an **evidence-first, AI-governed security engineering and assurance plane** that connects best-in-class upstream tools, preserves provenance, measures detection quality, gates software releases and keeps high-impact response under explicit human authorization.

### Star-count provenance

Exact counts were retrieved from GitHub's public repository metadata endpoints on 2026-12-28 for each linked repository. Stars and repository metadata change continuously. GitHub's SPDX field was NOASSERTION for several mixed-licence or non-standard repositories; confirm the actual licence files and component-level obligations before redistributing code or rules.


## 10. 2026-12-28 benchmark refresh and engineering response

### Repository-level comparison

| Repository | Stars at snapshot | Primary role | Current portfolio relationship |
|---|---:|---|---|
| [DJM2050/DJM2050](https://github.com/DJM2050/DJM2050) | 1 | Public profile hub and cybersecurity portfolio index | Contains SEC-01–SEC-12 reference code and cybersecurity engineering documentation; Issues are currently disabled; no repository licence is declared. |
| [DJM2050/BARI_AI_ML_Agentic_Portfolio_v2.2.0](https://github.com/DJM2050/BARI_AI_ML_Agentic_Portfolio_v2.2.0) | 2 | Broader BARI AI/ML and agentic engineering portfolio | Separate portfolio with its own AI/agentic labs and workflows; 5 open issues at snapshot; no SPDX licence is declared. |

**Structural priority:** preserve the profile repository as a discoverability/index layer long term, while evaluating a dedicated BARI cybersecurity product repository for versioned packages, issues, discussions, releases, security advisories and maintainers. Do not move repository history or select a licence without an explicit ownership decision.

### Highest-value capability gaps

1. **Detection quality and interoperability:** add target-specific Sigma backend conversion and labelled precision/recall evaluation; do not infer effectiveness from rule count or ATT&CK tags.
2. **Supply-chain assurance:** expand SEC-12 from report assessment to full CycloneDX/SPDX validation, VEX, exception expiry, licence obligations and signed build provenance.
3. **Endpoint evidence:** add read-only osquery/Fleet and Velociraptor export adapters, signed collector identity and evidence chain-of-custody controls.
4. **Network investigation:** add PCAP-derived Zeek/Suricata fixtures, Arkime session pivots and reproducible performance/loss measurements.
5. **Collaborative response:** add explicit case state transitions, retry/DLQ, approval expiry, analyst task/timeline UX and remote immutable audit storage.
6. **Runtime and cloud security:** validate Falco/Tetragon/Kubernetes mappings against pinned live lab versions and add IaC/image scanning through Trivy.
7. **Product engineering:** publish a versioned compatibility matrix, reproducible container profiles, signed releases, SBOMs, operator runbooks and support policy.

### Differentiation thesis

BARI should not attempt to recreate mature endpoint agents, packet engines, threat-intelligence platforms or scanners. The differentiated product opportunity is an **evidence-first, AI-governed security engineering and assurance plane** that connects best-in-class upstream tools, preserves provenance, measures detection quality, gates software releases and keeps high-impact response under explicit human authorization.

### Star-count provenance

Exact counts were retrieved from GitHub's public repository metadata endpoints on 2026-12-28 for each linked repository. Stars and repository metadata change continuously. GitHub's SPDX field was NOASSERTION for several mixed-licence or non-standard repositories; confirm the actual licence files and component-level obligations before redistributing code or rules.
