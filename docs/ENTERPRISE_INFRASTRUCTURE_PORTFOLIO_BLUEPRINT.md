# Enterprise Infrastructure, Cloud & Network Engineering Portfolio

**Portfolio owner:** Dereje Mitiku Jara  
**Corporate engineering identity:** BARI Technologies  
**Status:** Eighteen runnable reference prototypes published; the integrated operations lab is also published. The 18 project suites and example assessments previously passed hosted CI; the integrated lab is now included in the shared workflow and awaits its hosted run confirmation.

## Purpose and domain model

This portfolio demonstrates architecture and engineering methods for secure, resilient enterprise technology foundations. It complements the separate AI/ML, digital health, telecom AI/ML, cybersecurity and AI-native engineering portfolios.

1. **Data centres and enterprise infrastructure:** compute, storage, virtualization, capacity, high availability, backup and disaster recovery.
2. **Cloud and hybrid infrastructure:** AWS, Azure, OCI, private cloud, landing-zone patterns, workload placement, governance and FinOps.
3. **Enterprise networking and SDN:** LAN/WAN, routing, switching, segmentation, SD-WAN/SDN concepts, IPAM, automation and telemetry.
4. **Infrastructure automation and observability:** configuration validation, monitoring, event analysis and operational analytics.
5. **Software platforms and integration:** APIs, identity, databases, middleware, application platforms and workflow automation.
6. **IT services and service management:** incident, problem, change, request, CMDB, availability, capacity and SLA management.
7. **Security, resilience and governance:** Zero Trust patterns, privileged access, secure configuration, recovery assurance and evidence traceability.

## Project catalogue and implementation status

| ID | Project | Current implementation and boundary |
|---|---|---|
| INF-01 | [Enterprise Infrastructure Architecture Workbench](../projects/INF-01-enterprise-infrastructure-architecture-workbench/) | Runnable Python architecture model validator; synthetic model; validates IDs, dependencies, cycles and disconnected components. |
| INF-02 | [Data Centre Capacity & Resilience Planner](../projects/INF-02-data-centre-capacity-resilience-planner/) | Runnable capacity evaluator for vCPU, memory, storage and power; synthetic inputs; not facility electrical/cooling engineering. |
| INF-03 | [Virtualization Capacity Simulator](../projects/INF-03-virtualization-capacity-simulator/) | Deterministic best-fit VM placement using CPU and memory constraints; not a vendor hypervisor scheduler. |
| INF-04 | [Backup & Disaster Recovery Assurance](../projects/INF-04-backup-disaster-recovery-assurance/) | Metadata assessment of backup age, declared recovery estimates, RPO/RTO and recorded restore-test evidence; no real restore execution. |
| INF-05 | [Hybrid Cloud Landing Zone Validator](../projects/INF-05-hybrid-cloud-landing-zone-validator/) | Vendor-neutral validator of declared identity, MFA, audit, segmentation, encryption, backup and ownership controls; no cloud API inspection/enforcement. |
| INF-06 | [Cloud Workload Placement & FinOps Analyzer](../projects/INF-06-cloud-workload-placement-finops-analyzer/) | Transparent scoring of declared cost, region, capability and latency inputs; no live pricing API or provisioning. |
| INF-07 | [Network Design & IPAM Workbench](../projects/INF-07-network-design-ipam-workbench/) | IPv4 CIDR inventory validation, duplicate detection, overlap detection and address reporting; no live discovery/configuration. |
| INF-08 | [SDN Network Intent Validator](../projects/INF-08-sdn-network-intent-validator/) | Vendor-neutral segment, endpoint and communication-intent validation; no controller integration or packet-path verification. |
| INF-09 | [Network Configuration Automation Validator](../projects/INF-09-network-configuration-automation-validator/) | Offline pre-flight validator for structured inventory, approved change metadata, task allowlists and approval gates; does not run Ansible or connect to devices. |
| INF-10 | [Network Telemetry & Observability Pipeline](../projects/INF-10-network-telemetry-observability-pipeline/) | JSON telemetry normalization and threshold-based alert evaluation using synthetic measurements; no SNMP/gNMI/NetFlow or live observability integration. |
| INF-11 | [Infrastructure Asset & CMDB Relationship Graph](../projects/INF-11-infrastructure-asset-cmdb-relationship-graph/) | CI ownership/dependency graph validation, dangling-reference checks and cycle detection; no live CMDB or discovery integration. |
| INF-12 | [ITSM Workflow Reference Platform](../projects/INF-12-itsm-workflow-reference-platform/) | Incident/change/request state-machine reference with role checks and audit events; no persistent service desk, identity or wall-clock SLA integration. |
| INF-13 | SLA, Availability & Capacity Analytics | Implemented reference analytics for availability, SLA attainment and capacity headroom using synthetic declared records; no live monitoring or contract integration. |
| INF-14 | Enterprise API & Identity Integration Lab | Implemented API catalogue validation and declared OAuth2 scope-policy evaluation; no live identity provider, cryptographic token validation or gateway integration. |
| INF-15 | Secure Configuration & Drift Detection | Implemented offline baseline comparison for missing, changed and unbaselined settings; no host scanning or remediation. |
| INF-16 | Infrastructure Operations Intelligence | Implemented deterministic batch event grouping by service and correlation key; no live event bus or causal root-cause inference. |
| INF-17 | Site Readiness & Technology Handover Workbench | Planned: site readiness, BOQ/asset mapping and handover evidence. |
| INF-17 | Site Readiness & Technology Handover Workbench | Planned: site readiness, BOQ/asset mapping and handover evidence. |
| INF-17 | [Site Readiness & Technology Handover Workbench](../projects/INF-17-site-readiness-technology-handover-workbench/) | Readiness gates and BOQ-to-installed-asset reconciliation using synthetic records; no ERP/procurement or field-system integration. |
| INF-18 | [Infrastructure Governance & Investment Tracker](../projects/INF-18-infrastructure-governance-investment-tracker/) | Proposal metadata, CAPEX/OPEX classification, review gates and approval traceability; no financial authorization or procurement integration. |

## CI and quality status

- INF-01–INF-08: the shared GitHub Actions workflow completed successfully, including all eight unit-test suites and example evaluations.
- INF-09–INF-18: each project includes six unit-test scenarios. The shared workflow discovers all INF-* test suites and executes example commands for INF-01–INF-18. The latest hosted run completed successfully: every suite and every example assessment passed.
- The workflow uses Python 3.12 and standard-library test discovery.
- A successful test run establishes only the behaviour covered by those tests and fixtures; it does not establish production readiness or external conformance.


## Integrated operations lab

The [Enterprise Infrastructure Operations Lab](../labs/enterprise-infrastructure-operations-lab/) connects five existing project capabilities in one reproducible local scenario:

- INF-11 CMDB identifiers and dependency context.
- INF-10 synthetic telemetry threshold assessment.
- INF-16 deterministic event correlation.
- INF-12 role-checked incident lifecycle.
- INF-18 CAPEX/OPEX review and approval gates.

The lab checks that event services and telemetry devices resolve to CMDB items, then emits a single JSON evidence report. Its example intentionally ends in **REVIEW_REQUIRED**: a degraded telemetry signal and pending investment reviews remain visible even though the synthetic incident can reach Resolved. This demonstrates that ticket resolution does not imply root-cause confirmation or financial authorization.

Run the lab using the instructions in its README. It is a local Python reference implementation with synthetic data; it does not connect to external infrastructure, monitoring, service desk, identity, cloud or financial systems. The CI workflow runs its integration tests and example scenario.

## Technology approach

| Area | Candidate technologies |
|---|---|
| Systems and platforms | Linux, Windows Server concepts, Docker, Kubernetes |
| Cloud | AWS, Microsoft Azure, OCI; provider-specific labs only where authorized environments exist |
| Automation | Ansible, Terraform, Python, Bash, PowerShell |
| Networking | Linux networking, FRRouting, Open vSwitch, Mininet and containerized network labs |
| Observability | Prometheus, Grafana, OpenTelemetry and structured logs |
| ITSM and CMDB | Python/FastAPI, PostgreSQL, graph data models and workflow state machines |
| Security | OIDC concepts, policy-as-code, secrets handling and configuration baselines |
| Quality | unittest/pytest, static analysis, CI workflows and reproducible fixtures |

Technology names are not implementation claims. A tool will be marked as implemented only when code, a reproducible lab or a documented architecture artifact demonstrates its use.

## Engineering quality gates

Each project should provide:
- Problem statement, scope, assumptions and explicit non-goals.
- Architecture and data-flow diagrams plus key design decisions.
- Reproducible setup and execution instructions.
- Runnable implementation, lab or simulation.
- Unit, integration and negative-path tests where applicable.
- Security/privacy considerations and access boundaries.
- Operational runbook, failure modes, rollback and recovery guidance.
- CI evidence and an honest validation statement.
- Evidence classification: **concept**, **architecture reference**, **prototype**, **automated-test verified**, **lab validated**, **independently reviewed** or **production deployed**.

## Professional integrity and data protection

This is independent engineering work unless a project explicitly states otherwise. Do not publish employer/customer data, confidential configurations, credentials, private network ranges, internal diagrams or operational security details.

The user's professional experience in enterprise IT/network operations, university infrastructure and data-centre initiatives, large-scale end-user computing/Microsoft 365 enablement and regional telecom operations must be evidenced separately from these newly developed GitHub prototypes.

Do not claim:
- Production cloud migrations or live SDN deployments without documented evidence.
- Vendor certification from studying or using a vendor's platform.
- Carrier-grade performance from synthetic simulations.
- Tier III certification based only on a reference design.
- ITIL certification unless formally awarded.
- Live backup restoration, CMDB discovery, ITSM integration or device configuration where only metadata prototypes exist.

## Completion criteria

The portfolio is materially complete when each published project has a coherent README, architecture artifacts, reproducible execution, automated tests, CI status, security notes, operational guidance and an accurate validation statement. Project count alone is not a completion metric.
