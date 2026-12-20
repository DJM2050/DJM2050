# Enterprise Infrastructure, Cloud & Network Engineering Portfolio

**Portfolio owner:** Dereje Mitiku Jara  
**Corporate engineering identity:** BARI Technologies  
**Status:** Portfolio blueprint and architecture reference; project implementations are to be built and validated incrementally.

## Purpose

This portfolio demonstrates the design and engineering of the enterprise technology foundations required to operate secure, resilient and scalable digital services. It complements the separate AI/ML, digital health, telecom AI/ML, cybersecurity and AI-native engineering portfolios.

The portfolio is organized around architecture, implementation labs, automation, validation and operational evidence—not technology-name inventories.

## Domain architecture

1. **Data centres and enterprise infrastructure** — compute, storage, virtualization, capacity, high availability, backup, disaster recovery and facility/service dependencies.
2. **Cloud and hybrid infrastructure** — AWS, Microsoft Azure, Oracle Cloud Infrastructure (OCI), private cloud, landing-zone patterns, workload placement, governance and FinOps.
3. **Enterprise networking and SDN** — LAN/WAN, routing, switching, segmentation, SD-WAN, software-defined networking concepts, network automation and telemetry.
4. **Infrastructure automation and observability** — Ansible, Terraform examples, configuration compliance, monitoring, event correlation, service health and operational analytics.
5. **Software platforms and integration** — Linux and platform services, APIs, identity integration, databases, middleware, application deployment patterns and workflow automation.
6. **IT services and service management** — incident, problem, change, request, configuration, asset, availability, capacity, SLA and vendor management.
7. **Security, resilience and governance** — Zero Trust patterns, privileged access, secure configuration, backup assurance, recovery exercises, risk controls and evidence traceability.

## Proposed project catalogue

| ID | Project | Expected deliverable | Initial validation approach |
|---|---|---|---|
| INF-01 | Enterprise Infrastructure Architecture Workbench | Runnable Python model validator, synthetic architecture example, unit tests and CI workflow | Six unit-test scenarios authored; GitHub Actions execution pending |
| INF-02 | Data Centre Capacity & Resilience Planner | Runnable Python capacity evaluator for vCPU, memory, storage and power, with thresholds, headroom and JSON report | Six unit-test scenarios authored; hosted CI execution pending |
| INF-03 | Virtualization Capacity Simulator | Runnable best-fit VM placement simulator using vCPU and memory constraints, host allocation and unplaced workload reporting | Six unit-test scenarios authored; hosted CI execution pending |
| INF-04 | Backup & Disaster Recovery Assurance Lab | Runnable metadata assessment of backup age, declared restore estimate, RPO/RTO and recorded restore-test evidence | Six unit-test scenarios authored; no real backup/restore execution; hosted CI pending |
| INF-05 | Hybrid Cloud Landing Zone Blueprint | Runnable vendor-neutral validator for identity, MFA, audit, segmentation, encryption, backup, budget ownership and tagging declarations | Six unit-test scenarios authored; cloud API inspection/enforcement not implemented |
| INF-06 | Cloud Workload Placement & FinOps Analyzer | Cost, risk, latency and dependency-aware placement model | Deterministic synthetic workload scenarios |
| INF-07 | Network Design & IP Address Management Workbench | Runnable IPv4 CIDR inventory validator, overlap detection and usable-address reporting | Six unit-test scenarios authored; no live network discovery/configuration |
| INF-08 | SDN Control-Plane Learning Lab | Controller, policy and virtual topology simulation | Policy enforcement tests in an isolated lab |
| INF-09 | Network Configuration Automation | Ansible-based inventory, templates and compliance checks | Containerized/mock-device tests before device use |
| INF-10 | Network Telemetry & Observability Pipeline | Metrics collection, normalization and dashboards | Synthetic telemetry replay and schema tests |
| INF-11 | Infrastructure Asset & CMDB Graph | Assets, services, dependencies and ownership relationships | Referential integrity and graph traversal tests |
| INF-12 | ITSM Workflow Reference Platform | Incident, problem, change and service-request lifecycle | State-transition, authorization and audit tests |
| INF-13 | SLA, Availability & Capacity Analytics | Service performance and operational reporting | Reproducible sample datasets and calculation tests |
| INF-14 | Enterprise API & Identity Integration Lab | API gateway, OIDC patterns, service-to-service identity | Contract and authorization tests |
| INF-15 | Secure Configuration & Drift Detection | Baselines, policy checks and drift reports | Negative tests and controlled configuration fixtures |
| INF-16 | Infrastructure Operations Intelligence | Cross-domain event correlation and operational summaries | Replay-based detection and traceability tests |
| INF-17 | Site Readiness & Technology Handover Workbench | Site readiness checklist, BOQ/asset mapping and handover evidence | Workflow and reconciliation tests |
| INF-18 | Infrastructure Governance & Investment Tracker | Standards, lifecycle risk, CAPEX/OPEX and decision traceability | Data-quality and approval-path tests |

## Implementation status\n\n### INF-08 — SDN Network Intent Validator\n\nA runnable, vendor-neutral intent model validates segment and endpoint references, policy actions and required communication flows. It is not an SDN controller integration and does not program network devices or verify packet paths. Six unit-test scenarios and CI coverage are committed; hosted CI execution is pending.\n\n### INF-06 — Cloud Workload Placement & FinOps Analyzer\n\nA transparent scoring prototype ranks declared cloud placement options against budget, allowed-region, capability and latency constraints. Prices and latency scores are supplied illustrative inputs; no provider pricing APIs or cloud provisioning are connected. Six unit-test scenarios and CI coverage are committed; hosted CI execution is pending.\n\n### INF-07 — Network Design & IP Address Management Workbench\n\nA runnable Python IPAM workbench validates IPv4 CIDR records, detects duplicate IDs and overlapping subnets, and reports address capacity. It is an offline inventory validator, not a live network discovery or configuration system. Six unit-test scenarios and CI coverage are committed; hosted CI execution is pending.\n\n### INF-05 — Hybrid Cloud Landing Zone Validator\n\nA vendor-neutral policy metadata validator checks declared landing-zone ownership, environment classification, central identity, MFA, audit logging, segmentation, encryption, backup policy, budget ownership and mandatory tags. It does not inspect or enforce controls in AWS, Azure, OCI or private-cloud tenants. Six unit-test scenarios and CI coverage are committed; hosted CI execution is pending.\n\n### INF-04 — Backup & Disaster Recovery Assurance Lab\n\nA runnable Python prototype checks declared backup age, recovery time estimates and recorded restore-test outcomes against workload RPO/RTO targets. It clearly distinguishes metadata assessment from real backup integrity verification and restore execution. Six unit-test scenarios and CI coverage are committed; hosted CI execution is pending.\n\n### INF-03 — Virtualization Capacity Simulator\n\nA deterministic best-fit placement prototype allocates synthetic VM workloads across host CPU and memory capacity, reports residual resources and flags unplaced workloads. It does not model vendor hypervisor schedulers, NUMA, HA admission control or live migration. Six unit-test scenarios and CI coverage are committed; hosted CI execution is pending.\n\n### INF-02 — Data Centre Capacity & Resilience Planner\n\nA runnable Python prototype evaluates aggregate vCPU, memory, storage and power demand against configured capacity and warning/maximum thresholds. It emits resource headroom and PASS/WARNING/FAIL outcomes. The example is synthetic and does not model facility-level electrical/cooling engineering or vendor-specific hypervisor behaviour. Six unit-test scenarios and CI coverage are committed; hosted CI execution is pending.\n\n### INF-01 — Enterprise Infrastructure Architecture Workbench\n\nA first runnable reference prototype has been added under `projects/INF-01-enterprise-infrastructure-architecture-workbench/`. It validates component metadata, unique IDs, dependency references, self-dependencies, cycles and isolated components; it also emits JSON reports. The example model is synthetic. Unit tests and a dedicated GitHub Actions workflow are committed, but their hosted CI execution has not yet been observed.\n\n## Recommended implementation sequence

### Phase 1 — Foundation and demonstrable labs
- INF-01 architecture workbench
- INF-02 data-centre capacity and resilience planner
- INF-07 network design and IPAM workbench
- INF-09 network configuration automation lab
- INF-11 infrastructure asset and CMDB graph

### Phase 2 — Cloud, operations and service management
- INF-05 hybrid cloud landing zone blueprint
- INF-06 workload placement and FinOps analyzer
- INF-10 network telemetry and observability
- INF-12 ITSM workflow reference platform
- INF-13 SLA and availability analytics

### Phase 3 — Advanced engineering and governance
- INF-03 virtualization capacity simulator
- INF-04 backup and disaster recovery assurance
- INF-08 SDN control-plane learning lab
- INF-14 API and identity integration
- INF-15 secure configuration and drift detection
- INF-16 operations intelligence
- INF-17 site readiness and handover
- INF-18 infrastructure governance and investment tracking

## Technology approach

| Area | Candidate technologies |
|---|---|
| Systems and platforms | Linux, Windows Server concepts, Docker, Kubernetes |
| Cloud | AWS, Microsoft Azure, OCI; use provider-specific labs only where credentials and environments are available |
| Automation | Ansible, Terraform, Python, Bash, PowerShell |
| Networking | Linux networking, FRRouting, containerized network labs, Open vSwitch and Mininet for SDN learning |
| Observability | Prometheus, Grafana, OpenTelemetry, structured logs |
| ITSM and CMDB | Python/FastAPI, PostgreSQL, graph data models, workflow/state machines |
| Security | OIDC concepts, policy-as-code, secrets handling, configuration baselines |
| Quality | pytest, linting, static analysis, CI workflows, reproducible fixtures |

Technology selection is project-specific. Tools will not be listed as implemented until there is code, a reproducible lab or a documented architecture artifact demonstrating their use.

## Engineering quality gates

Every project should include, where applicable:

- A clear problem statement, scope, assumptions and non-goals.
- Architecture diagram, data-flow diagram and key design decisions.
- Reproducible setup instructions and dependency pinning.
- Runnable implementation, lab or simulation.
- Unit, integration and negative-path tests.
- Security and privacy considerations, including secrets and access boundaries.
- Operational runbook, failure modes, rollback and recovery guidance.
- CI validation and a project status report.
- Evidence classification: **concept**, **architecture reference**, **prototype**, **automated-test verified**, **lab validated**, **independently reviewed** or **production deployed**.

## Evidence and professional integrity

The portfolio is independent engineering work unless a project explicitly states otherwise. Employer environments, customer data, confidential configurations, credentials and internal diagrams must not be copied into public repositories.

The user's professional experience includes enterprise IT and network operations, university infrastructure and data-centre initiatives, large-scale end-user computing and Microsoft 365 enablement, and regional telecom operations. These are professional experience claims and should be evidenced separately from newly developed GitHub labs.

Do not claim:
- Production cloud migrations or live SDN deployments without documented evidence.
- Vendor certification from using a vendor's platform or studying its architecture.
- Carrier-grade performance from synthetic network simulations.
- Tier III certification for a facility based only on a reference design.
- ITIL certification unless formally awarded.

## Success criteria

The portfolio is considered materially complete when each published project has a clear README, architecture artifacts, reproducible execution path, automated tests, CI status, security notes, operational guidance and an honest validation statement. A project count alone is not a completion metric.
