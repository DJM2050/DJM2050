# Cybersecurity Engineering Portfolio — Project Index and Roadmap

This index tracks original engineering work in the personal portfolio repository. It distinguishes implemented reference prototypes from planned integrations and external upstream tools. The target cross-project architecture is documented in the [Cybersecurity Platform HLD/LLD](CYBERSECURITY_REFERENCE_ARCHITECTURE.md), with a [visual architecture](CYBERSECURITY_REFERENCE_ARCHITECTURE.svg).

## Competitive benchmark and engineering priorities

The [2026 competitive engineering benchmark](CYBERSECURITY_COMPETITIVE_BENCHMARK_2026.md) compares this portfolio with high-adoption upstream projects and defines P0/P1/P2 implementation gates. The [detection rule authoring standard](DETECTION_RULE_AUTHORING_STANDARD.md) defines SEC-04 rule quality and coverage semantics.

## Upstream tool coverage

See the [Security Tool Coverage & Integration Matrix](SECURITY_TOOL_COVERAGE_MATRIX.md) for the SIEM/XDR, SOAR, EDR, IDS/IPS, pentesting, threat-intelligence and unified-stack references, including ARTEX's research-only adoption gates.

## SEC-12 — Software Supply Chain Assurance

**Status:** CI-tested v0.1 offline reference prototype. SEC-12 consumes CycloneDX 1.4–1.6 subset SBOMs and Trivy JSON reports, validates component identity, rejects duplicates, applies severity policy with unknown severity fail-closed, and emits SHA-256 input provenance. It does not run scanners, verify signed provenance, or remediate packages.

- [SEC-12 project and quick start](../projects/SEC-12-software-supply-chain-assurance/README.md)
- [SEC-12 engineering design and threat model](SEC12_SOFTWARE_SUPPLY_CHAIN_ASSURANCE.md)
- [SEC-12 CI workflow](../.github/workflows/sec12-supply-chain-assurance.yml)

## v2.2 unified SOC integration lab

The first cross-platform baseline is **Wazuh + Security Onion + TheHive + Shuffle**. The current CI-validated local path normalizes synthetic Wazuh, Zeek and Suricata events into `security-event/v1`, correlates network events by source IP and time window, generates TheHive alert-ingestion and analyst-promotion case payload drafts, and tests a default-deny Shuffle approval workflow contract. The case bridge uses SQLite for idempotency, preserves every source event ID and rejects event reassignment or changed-content collisions.

- [Run the complete offline demo](../security-lab/v2.1/README.md)
- [Source-IP/time-window correlator](../security-lab/v2.1/integration/correlate_events.py)
- [TheHive-compatible case bridge](../security-lab/v2.1/integration/case_bridge.py)
- [Shuffle approval-gate contract](../security-lab/v2.1/workflows/shuffle_approval_gate.json)
- [Deployment and operations runbook](SECURITY_LAB_V21_DEPLOYMENT_RUNBOOK.md)
- [Threat model and abuse cases](SECURITY_LAB_V21_THREAT_MODEL.md)
- [CI contract and replay run](https://github.com/DJM2050/DJM2050/actions/runs/52006629934)

**Current boundary:** local synthetic replay and case-draft generation are implemented. No live sensor ingestion, TheHive API submission, imported Shuffle workflow, automated response or production deployment is claimed. The next maturity level requires an isolated lab, exact upstream release selection, least-privilege identities and recorded runtime evidence.

## Delivery status

| ID | Project | Current status | Core evidence |
|---|---|---|---|
| SEC-01 | AI-Native XDR & Threat Detection | Prototype | Synthetic event normalization, deterministic detections, time-window correlation and hash-chained evidence ledger |
| SEC-02 | Entity Graph & Attack-Path Analytics | Prototype | Entity graph, evidence-linked edges, bounded path discovery and explainable heuristic prioritization |
| SEC-03 | AI SOC Copilot | CI-validated v0.2 prototype | Deterministic triage plus optional loopback-only local model drafting, evidence citation validation and non-executable recommendation policy |
| SEC-04 | Detection Engineering Workbench | CI-validated v0.2 prototype | ATT&CK-aware YAML rule catalogue, unique UUID and metadata gates, technique coverage report, positive/negative replay fixtures; full Sigma/pySigma conformance not claimed |
| SEC-05 | Purple-Team Validation Lab | CI-validated v0.1 prototype | Synthetic-only scenario generation, detection coverage assertions and safety checks |
| SEC-06 | Cloud, Kubernetes & Runtime Threat Detection | CI-tested v0.2 prototype | Cloud/Kubernetes audit checks plus Falco JSON and Tetragon process_exec normalizers; synthetic runtime replay; no live cluster or eBPF agent integration |
| SEC-07 | AI Agent Security Gateway | CI-validated v0.1 prototype | Principal/tool allowlists, argument schemas, risk decisions and injection marker evaluation |
| SEC-08 | Network Detection & Response | CI-validated v0.1 prototype | Zeek/Suricata-style local normalization and batch correlation |
| SEC-09 | Threat Intelligence Fusion | CI-validated v0.1 prototype | Local IP/domain/hash fusion, expiry/revocation filtering and provenance-aware enrichment |
| SEC-10 | Purple-Team Metrics & Assurance | CI-validated v0.1 prototype | Detection quality, technique coverage and remediation SLA metrics from supplied evidence |
| SEC-11 | Endpoint Threat Hunting & DFIR | CI-tested v0.1 prototype | Read-only endpoint snapshot triage, process/service/autorun heuristics, 5 MiB input ceiling, complete per-record SHA-256 manifest and deterministic findings; no live collection |
| SEC-12 | Software Supply Chain Assurance | CI-tested v0.1 prototype | CycloneDX/Trivy report assessment, duplicate SBOM identity rejection, fail-closed severity policy and SHA-256 evidence; no scanner execution or provenance signature verification |

## Project links

- [SEC-01 — AI-Native XDR & Threat Detection](../projects/SEC-01-ai-native-xdr-threat-detection/)
- [SEC-02 — Entity Graph & Attack-Path Analytics](../projects/SEC-02-entity-graph-attack-path-analytics/)
- [SEC-03 — AI SOC Copilot](../projects/SEC-03-ai-soc-copilot/)
- [SEC-04 — Detection Engineering Workbench](../projects/SEC-04-detection-engineering-workbench/)
- [SEC-05 — Purple-Team Validation Lab](../projects/SEC-05-purple-team-validation-lab/)
- [SEC-06 — Cloud & Kubernetes Threat Detection](../projects/SEC-06-cloud-kubernetes-threat-detection/)
- [SEC-07 — AI Agent Security Gateway](../projects/SEC-07-ai-agent-security-gateway/)
- [SEC-08 — Network Detection & Response](../projects/SEC-08-network-detection-response/)
- [SEC-09 — Threat Intelligence Fusion](../projects/SEC-09-threat-intelligence-fusion/)
- [SEC-10 — Purple-Team Metrics & Assurance](../projects/SEC-10-purple-team-metrics-assurance/)
- [SEC-11 — Endpoint Threat Hunting & DFIR](../projects/SEC-11-endpoint-threat-hunting-dfir/)
- [SEC-12 — Software Supply Chain Assurance](../projects/SEC-12-software-supply-chain-assurance/)

## Maturity and evidence rules

1. **Planned** means a design intent only; it is not an implemented capability.
2. **Prototype** means code and documentation exist, with scope and known limitations stated.
3. **CI-validated** means the latest relevant repository workflow completed successfully; this is not production assurance.
4. **Lab-validated** requires a documented, isolated and authorized runtime test with reproducible evidence.
5. **Production deployment** is claimed only with operational ownership, supported integrations, security review, monitoring, recovery procedures and user acceptance evidence.

## Portfolio-wide safety architecture

- Red-team concepts are implemented as synthetic event generation or tabletop validation by default.
- Any future executable adversary emulation must be isolated, disposable, explicitly authorized and separately approved.
- Event content, model output and imported intelligence are untrusted data.
- No AI model may grant itself tool permission or authorize high-impact response.
- High-impact response remains a human-approved workflow outside the detection or model boundary.
- Production telemetry, credentials and personal data are not committed to public sample repositories.

## External ecosystem boundary

CALDERA, Atomic Red Team, Stratus Red Team, Wazuh, Zeek, Suricata, Sigma, OpenCTI, MISP, Falco and other upstream systems are catalogued as external projects. Their appearance in the ecosystem catalogue does not mean they are owned, deployed, integrated or certified by this portfolio.
