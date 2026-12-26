# Portfolio Domain & Sector Structure

This index keeps different industries and technical disciplines separate. Projects are grouped by their primary domain; shared technologies do not make two domains the same portfolio.

## Domain groups

| Domain / group | Scope | Primary repository or current home | Boundary |
|---|---|---|---|
| **Telecommunications** | RAN, transport, core/service assurance, QoS, energy, network analytics, inventory, site readiness and telecom visual inspection | [Telecom ML & AI Engineering](https://github.com/DJM2050/Telecom-ML-AI-Engineering) | Telecom-specific datasets, project numbering, tests, dashboards, documentation and roadmap stay together here. |
| **Cybersecurity** | Security architecture, Zero Trust, threat detection, AI security, security testing, cyber risk, security operations and resilience | [SEC-01 — AI-Native XDR & Threat Detection](projects/SEC-01-ai-native-xdr-threat-detection/), [SEC-02 — Entity Graph & Attack-Path Analytics](projects/SEC-02-entity-graph-attack-path-analytics/), [SEC-03 — AI SOC Copilot](projects/SEC-03-ai-soc-copilot/) and [SEC-04 — Detection Engineering Workbench](projects/SEC-04-detection-engineering-workbench/). A dedicated cybersecurity repository remains a separate future publishing step. | Keep cybersecurity project numbering, evidence and roadmap separate from telecom and general AI/ML projects. Telecom security controls may be referenced as dependencies, not reclassified as telecom AI projects. |
| **Digital Health & Health Informatics** | Clinical and public-health workflows, digital health platforms, FHIR/HL7, DHIS2/eCHIS integration, health AI/ML and offline-first systems | [Digital Health AI Portfolio](https://github.com/DJM2050/digital-health-ai-portfolio) | Health-specific workflows, terminology, interoperability, safety, privacy and evaluation remain within the health portfolio. |
| **AI/ML & Agentic Engineering** | General-purpose AI engineering, agent frameworks, RAG, model evaluation, orchestration, inference, MLOps and AI security research | [BARI Technologies AI/ML & Agentic Engineering Portfolio](https://github.com/DJM2050/BARI_AI_ML_Agentic_Portfolio_v2.2.0) | **Canonical active repository and sole source of truth.** Sector-specific implementations belong in their sector repositories; reusable components can be linked or versioned. |
| **Data Science & Machine Learning** | General data analysis, statistical learning, model development and reusable ML exercises | [Data-Science-Project](https://github.com/DJM2050/Data-Science-Project), [MLEProjects](https://github.com/DJM2050/MLEProjects), [AI_Engineer-Projects](https://github.com/DJM2050/AI_Engineer-Projects) | Keep general learning and reusable methods separate from domain-specific delivery portfolios. |
| **AI-Native Software Engineering** | AI-assisted SDLC, autonomous development workflows, repository intelligence, quality gates, bounded candidate staging, signed release attestation and SBOM/dependency policy | [AI-Native Engineering Portfolio](https://github.com/DJM2050/ai-native-engineering-portfoliov1.0) | Active specialist repository. Projects 35–39 are distinct AI-native software-delivery work; 34 inherited AI/ML packages overlap with BARI and are not counted as additional unique capabilities. |
| **Technology Strategy, Governance & Enterprise Architecture** | Enterprise architecture, IT governance, technology strategy, operating models, risk and transformation | Profile-level leadership and research area; related evidence is linked from the relevant sector and engineering repositories | Cross-cutting governance capability; do not combine unrelated project backlogs into one sector folder. |

## Classification rules

1. **One primary owner:** Every project has one primary domain and one accountable project group.
2. **No mixed sector folders:** Telecom, cybersecurity, digital health and other sectors do not share a project directory merely because they use Python, AI, cloud or data engineering.
3. **Cross-domain integration is explicit:** A project spanning domains is documented as an integration project with named contributing domains, interfaces, data boundaries and owners. It is not used to merge the source portfolios.
4. **Shared components are reusable, not duplicated blindly:** Common libraries, CI templates, security controls and evaluation utilities may be maintained in a shared engineering layer and consumed by domain repositories.
5. **Evidence stays with the project:** Each domain maintains its own README, architecture, maturity status, datasets/provenance, tests, evaluation and roadmap.
6. **Do not imply a standalone portfolio exists before it does:** Where a domain currently has work embedded in a broader repository, identify that home transparently until a dedicated repository is created.

## Current telecom repository boundary

[Telecom-ML-AI-Engineering](https://github.com/DJM2050/Telecom-ML-AI-Engineering) is a telecommunications-only portfolio. Its 17 project suites remain grouped under telecom engineering. Cybersecurity is a separate domain and should not be added as another numbered telecom project. Telecom-specific security requirements may be documented within telecom architecture as controls and dependencies.

## Recommended next separation

The cybersecurity domain has started with SEC-01 under the personal profile repository's isolated `projects/SEC-*` namespace. Establish a dedicated **Cybersecurity Engineering** repository when repository-creation access is available. Move or reproduce only explicitly cybersecurity-owned projects there after reviewing their history, dependencies and licenses; preserve the original BARI AI/ML portfolio and avoid breaking existing project links.


## Canonical AI/ML portfolio governance

The **BARI Technologies AI/ML & Agentic Engineering Portfolio** is the single canonical home for general-purpose AI engineering, ML engineering, RAG, agentic systems, MLOps and enterprise AI platform work.

The `ai-native-engineering-portfoliov1.0` repository is actively maintained as a specialist AI-native software engineering portfolio. BARI remains the canonical home for broad AI/ML, RAG, MLOps and enterprise agentic engineering. The 34 AI/ML packages inherited by AI-Native overlap with BARI; only its new Projects 35–39 are distinct specialist capabilities. See the [BARI portfolio governance document](https://github.com/DJM2050/BARI_AI_ML_Agentic_Portfolio_v2.2.0/blob/main/docs/PORTFOLIO_GOVERNANCE.md) for the boundary.



## Red Team / Blue Team / Purple Team ecosystem

The cybersecurity domain maintains a curated upstream project catalogue and integration roadmap in [RED_BLUE_PURPLE_TEAM_ECOSYSTEM.md](docs/RED_BLUE_PURPLE_TEAM_ECOSYSTEM.md), plus a capability-by-capability [SIEM/SOAR/XDR/EDR/IDS/Pentest tool coverage matrix](docs/SECURITY_TOOL_COVERAGE_MATRIX.md). It distinguishes external open-source tools from original BARI engineering projects and maps red-team emulation, blue-team monitoring, purple-team validation, threat intelligence and AI security to SEC-01 through SEC-10. Offensive tooling is restricted to isolated, authorized labs; production response remains human-approved. This is a reference catalogue, not a claim that the upstream tools are deployed or integrated.


### Current cybersecurity implementation status

- **SEC-01 — AI-Native XDR & Threat Detection:** synthetic event normalization, deterministic detections, incident correlation and hash-chained evidence ledger; prototype.
- **SEC-02 — Entity Graph & Attack-Path Analytics:** synthetic entity graph and explainable heuristic path prioritization; prototype.
- **SEC-03 — AI SOC Copilot:** deterministic evidence-grounded investigation core plus optional loopback-only local-model analyst drafting with citation validation; CI-validated v0.2 prototype. No hosted inference, live SIEM connector or tool execution is claimed.
- **SEC-04 — Detection Engineering Workbench:** constrained Sigma-style YAML rule validation, safe boolean-condition parsing, deterministic replay over synthetic JSON events and evidence-linked results; CI-validated prototype, not a complete Sigma backend.
- **SEC-05 — Purple-Team Validation Lab:** synthetic-only scenario generator and detection assertions; CI-validated prototype with no command execution or target access.
- **SEC-06 — Cloud & Kubernetes Threat Detection:** offline cloud/Kubernetes audit-event analysis for identity, workload, storage and network indicators; CI-validated prototype, no live integration.
- **SEC-07 — AI Agent Security Gateway:** allowlisted tool policy, strict argument validation, risk-tier decisions and prompt-injection markers; CI-validated decision-only prototype, no tool execution.
- **SEC-08 — Network Detection & Response:** Zeek/Suricata-style JSON normalization, IDS alert evaluation and batch fan-out correlation; CI-validated offline prototype.
- **SEC-09 — Threat Intelligence Fusion:** local indicator normalization, source provenance, expiry/revocation filtering and observable matching; CI-validated local prototype, no feed connectors or blocking.
- **SEC-10 — Purple-Team Metrics & Assurance:** validation quality, technique coverage, false-positive/negative and remediation SLA metrics from supplied evidence; CI-validated v0.1 prototype.

See the [Cybersecurity Engineering Project Index](docs/CYBERSECURITY_ENGINEERING_ROADMAP.md), implementations [SEC-03](projects/SEC-03-ai-soc-copilot/), [SEC-04](projects/SEC-04-detection-engineering-workbench/), [SEC-05](projects/SEC-05-purple-team-validation-lab/), [SEC-06](projects/SEC-06-cloud-kubernetes-threat-detection/), [SEC-07](projects/SEC-07-ai-agent-security-gateway/), [SEC-08](projects/SEC-08-network-detection-response/), [SEC-09](projects/SEC-09-threat-intelligence-fusion/) and [SEC-10](projects/SEC-10-purple-team-metrics-assurance/), plus the [Red/Blue/Purple Team ecosystem map](docs/RED_BLUE_PURPLE_TEAM_ECOSYSTEM.md).
