# Red Team, Blue Team & Purple Team Engineering Ecosystem

This catalogue maps established open-source security projects to the BARI cybersecurity engineering roadmap. It is an engineering reference and integration plan—not a claim that these upstream tools are installed, operated, forked, or maintained by BARI.

## Portfolio model

- **Red Team:** safely emulate adversary behavior in isolated, explicitly authorized labs.
- **Blue Team:** collect telemetry, detect suspicious behavior, investigate incidents and preserve evidence.
- **Purple Team:** connect ATT&CK techniques to repeatable tests, detection logic, coverage evidence and remediation.
- **AI Security:** evaluate LLM applications and agents for prompt injection, unsafe tool use, data leakage and policy failures.

## Curated upstream projects

### Red team — adversary emulation and controlled testing

| Project | Upstream repository | Portfolio relevance |
|---|---|---|
| MITRE/Apache CALDERA | [apache/caldera](https://github.com/apache/caldera) | ATT&CK-aligned adversary emulation and repeatable operations in an isolated lab. |
| Atomic Red Team | [redcanaryco/atomic-red-team](https://github.com/redcanaryco/atomic-red-team) | Small, technique-mapped tests to validate whether defensive controls produce expected telemetry. |
| Stratus Red Team | [datadog/stratus-red-team](https://github.com/DataDog/stratus-red-team) | Controlled cloud attack-technique emulation for cloud detection validation. |
| Infection Monkey | [guardicore/monkey](https://github.com/guardicore/monkey) | Breach-and-attack simulation for assessing segmentation and lateral-movement exposure in a lab. |
| Metasploit Framework | [rapid7/metasploit-framework](https://github.com/rapid7/metasploit-framework) | Security assessment framework; use only against intentionally vulnerable lab targets or explicitly authorized systems. |
| Nuclei | [projectdiscovery/nuclei](https://github.com/projectdiscovery/nuclei) | Template-driven vulnerability verification for approved assets and test environments. |
| ARTEX (community forks) | [failsafe-security/artex](https://github.com/failsafe-security/artex) · [MinTALI/artex](https://github.com/MinTALI/artex) | Autonomous multi-agent penetration-testing research. Treat forks as untrusted third-party code; verify provenance, license, source and build artifacts before any evaluation. Use only in a disposable, explicitly authorized lab. The original upstream was withdrawn/closed-source after reported misuse; this is not a default deployment recommendation. |

### Blue team — SIEM, endpoint, network and runtime defense

| Project | Upstream repository | Portfolio relevance |
|---|---|---|
| Wazuh | [wazuh/wazuh](https://github.com/wazuh/wazuh) | Endpoint telemetry, security analytics, file-integrity monitoring and SIEM/XDR-oriented workflows. |
| osquery | [osquery/osquery](https://github.com/osquery/osquery) | SQL-based endpoint telemetry and fleet investigation building block; not a complete EDR by itself. |
| Fleet | [fleetdm/fleet](https://github.com/fleetdm/fleet) | Endpoint management and osquery fleet orchestration for inventory, query and detection workflows. |
| Snort 3 | [snort3/snort3](https://github.com/snort3/snort3) | Network intrusion detection and prevention engine; complements Suricata and Zeek in controlled network labs. |
| Arkime | [Arkime/arkime](https://github.com/Arkime/arkime) | Full packet capture and session indexing for authorized network investigations; retention and privacy controls are mandatory. |
| CrowdSec | [crowdsecurity/crowdsec](https://github.com/crowdsecurity/crowdsec) | Behavior-based detection and collaborative threat intelligence; treat remediation/blocking as a separate approval boundary. |
| Chainsaw | [WithSecureOpenSource/chainsaw](https://github.com/WithSecureOpenSource/chainsaw) | Fast Windows forensic artifact search and Sigma-based hunting. |
| Hayabusa | [Yamato-Security/hayabusa](https://github.com/Yamato-Security/hayabusa) | Windows event-log timeline generation and Sigma-based threat hunting. |
| Zeek | [zeek/zeek](https://github.com/zeek/zeek) | Network security monitoring and structured protocol metadata for hunting and correlation. |
| Suricata | [OISF/suricata](https://github.com/OISF/suricata) | Network IDS/IPS and network security monitoring events. |
| Security Onion | [Security-Onion-Solutions/securityonion](https://github.com/Security-Onion-Solutions/securityonion) | Integrated security monitoring and threat-hunting platform for a dedicated lab. |
| Velociraptor | [Velocidex/velociraptor](https://github.com/Velocidex/velociraptor) | Endpoint visibility, digital forensics and incident-response collection. |
| Falco | [falcosecurity/falco](https://github.com/falcosecurity/falco) | Runtime threat detection for Linux, containers and Kubernetes workloads. |
| YARA | [VirusTotal/yara](https://github.com/VirusTotal/yara) | Rule-based identification and classification of suspicious files and artifacts. |

### Purple team — detection engineering, threat intelligence and response

| Project | Upstream repository | Portfolio relevance |
|---|---|---|
| Sigma | [SigmaHQ/sigma](https://github.com/SigmaHQ/sigma) | Portable detection-rule content that can be mapped to multiple SIEM backends. |
| pySigma | [SigmaHQ/pySigma](https://github.com/SigmaHQ/pySigma) | Programmatic parsing and conversion of Sigma rules. |
| MITRE ATT&CK Navigator | [mitre-attack/attack-navigator](https://github.com/mitre-attack/attack-navigator) | Visualize technique coverage and identify detection gaps. |
| OpenCTI | [OpenCTI-Platform/opencti](https://github.com/OpenCTI-Platform/opencti) | Structure threat intelligence and relationships for analysis and enrichment. |
| MISP | [MISP/MISP](https://github.com/MISP/MISP) | Share and correlate threat indicators and intelligence objects. |
| TheHive | [TheHive-Project/TheHive](https://github.com/TheHive-Project/TheHive) | Incident case management and collaborative investigation workflows. |
| Shuffle | [Shuffle/Shuffle](https://github.com/Shuffle/Shuffle) | SOAR workflow orchestration and integration automation; playbooks must use scoped credentials and approval gates. |
| Cortex | [TheHive-Project/Cortex](https://github.com/TheHive-Project/Cortex) | Observable analyzers and responders for analyst workflows; configure analyzers as untrusted plugins and restrict network/secret access. |
| DFIR-IRIS | [dfir-iris/iris-web](https://github.com/dfir-iris/iris-web) | Incident response case tracking and evidence-centered collaboration. |

### Application, cloud and software supply-chain security

| Project | Upstream repository | Portfolio relevance |
|---|---|---|
| OWASP ZAP | [zaproxy/zaproxy](https://github.com/zaproxy/zaproxy) | Web application security testing in authorized environments. |
| OWASP Juice Shop | [juice-shop/juice-shop](https://github.com/juice-shop/juice-shop) | Intentionally vulnerable application for defensive validation and training. |
| Trivy | [aquasecurity/trivy](https://github.com/aquasecurity/trivy) | Vulnerability, configuration, dependency and secret scanning; primary external report producer for SEC-12. |
| Syft | [anchore/syft](https://github.com/anchore/syft) | SBOM generation from images, filesystems and packages; candidate SEC-12 input producer. |
| Grype | [anchore/grype](https://github.com/anchore/grype) | Vulnerability scanning over SBOMs; candidate second-source vulnerability report for SEC-12. |
| Gitleaks | [gitleaks/gitleaks](https://github.com/gitleaks/gitleaks) | Detect secrets accidentally committed to source control. |
| Semgrep | [semgrep/semgrep](https://github.com/semgrep/semgrep) | Static analysis and custom secure-coding rules. |

## How these projects map to our engineering work

| BARI project | Upstream building blocks | Intended engineering outcome |
|---|---|---|
| SEC-01 — AI-Native XDR & Threat Detection | Wazuh, Zeek, Suricata, Sigma | Extend normalized telemetry and explainable detections using synthetic or approved lab data. |
| SEC-02 — Entity Graph & Attack-Path Analytics | OpenCTI, MISP, ATT&CK | Enrich entity relationships and attack-path context with provenance-aware intelligence. |
| SEC-03 — AI SOC Copilot | Wazuh, TheHive, Cortex, Shuffle, DFIR-IRIS, OpenCTI | Evidence-cited triage and investigation assistance; recommendations only, with human approval for response. |
| SEC-04 — Detection Engineering Workbench | Sigma, pySigma, ATT&CK Navigator, Atomic Red Team | Author, test, map and measure detection coverage with reproducible test evidence. |
| SEC-05 — Purple-Team Validation Lab | CALDERA, Atomic Red Team, Stratus Red Team, ARTEX (research-only) | Run controlled simulations and compare expected versus observed defensive telemetry; ARTEX evaluation requires separate source/provenance review and isolated lab approval. |
| SEC-06 — Cloud & Kubernetes Threat Detection | Falco, Trivy, Stratus Red Team | Correlate runtime signals, configuration findings and controlled cloud test results. |
| SEC-07 — AI Agent Security Gateway | Semgrep plus purpose-built LLM/agent security evaluations | Enforce tool allowlists, scoped credentials, prompt-injection defenses, policy checks and auditable approvals. |
| SEC-08 — Network Detection & Response | Zeek, Suricata, Snort 3, Security Onion | Build network-event ingestion, enrichment, correlation and investigation workflows. |
| SEC-09 — Threat Intelligence Fusion | OpenCTI, MISP, YARA | Normalize indicators, preserve source confidence and connect intelligence to detections. |
| SEC-10 — Purple-Team Metrics & Assurance | ATT&CK Navigator, Sigma, Atomic Red Team | Report tested technique coverage, telemetry gaps, false positives and remediation status. |
| SEC-11 — Endpoint Threat Hunting & DFIR | osquery, Fleet, Velociraptor, Chainsaw, Hayabusa | Compare endpoint evidence sources and preserve collection/triage provenance. |
| SEC-12 — Software Supply Chain Assurance | Trivy, Syft, Grype, Gitleaks, CycloneDX | Assess SBOM and vulnerability evidence, enforce release thresholds and retain input hashes; signed provenance is a future gate. |

## Integration and safety gates

1. **Upstream-first:** link to and integrate established tools; do not copy upstream code or imply ownership. Review each project's current maintenance, license, release and security posture before adoption.
2. **Isolated by default:** offensive tests run only in disposable, segmented labs against intentionally vulnerable targets or explicitly authorized assets.
3. **No live destructive actions:** no persistence, credential theft, lateral movement, data exfiltration or disruptive testing against real environments as part of portfolio demos.
4. **Synthetic data first:** sample events, identities, network flows and threat intelligence must be synthetic or explicitly approved and sanitized.
5. **Human-governed response:** AI can summarize evidence and recommend actions. Blocking accounts, isolating hosts, changing firewall policy or executing remediation requires explicit human approval and an auditable control path.
6. **Evidence before claims:** distinguish unit-tested prototypes, lab-validated integrations and production deployments. Never claim production readiness from a passing CI workflow alone.
7. **Supply-chain controls:** pin dependencies, scan secrets and dependencies, document licenses, generate SBOMs where applicable, and review changes before merging.

## Recommended build order

1. SEC-03 AI SOC Copilot — local-first, provider-neutral, evidence-cited and read-only by default.
2. SEC-04 Detection Engineering Workbench — Sigma rule lifecycle, ATT&CK mapping and deterministic replay tests.
3. SEC-05 Purple-Team Validation Lab — controlled Atomic Red Team/CALDERA integration with a strict lab boundary.
4. SEC-06 Cloud & Kubernetes Threat Detection — Falco events, Trivy findings and cloud telemetry correlation.
5. SEC-07 AI Agent Security Gateway — scoped tool access, prompt-injection evaluation and approval enforcement.

**Status:** This document is a curated upstream ecosystem map and project integration plan. It does not assert that these third-party platforms are deployed or that integrations have been completed.
