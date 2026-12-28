# Security Tool Coverage & Integration Matrix

**Purpose:** distinguish tools already catalogued from tools implemented in this repository and from integrations still requiring a lab. The matrix is a selection guide, not a ranking by GitHub stars.

## v2.2 integration baseline

**Selected first end-to-end lab stack:** Wazuh + Security Onion + Shuffle + TheHive.

- Wazuh is the endpoint telemetry and SIEM/alert source.
- Security Onion is the dedicated network visibility and threat-hunting VM.
- Shuffle is the workflow orchestration layer.
- TheHive is the incident case system and analyst decision record.

The v2.2 engineering increment under [security-lab/v2.1](../security-lab/v2.1/README.md) includes a TLS-validated read-only Elasticsearch-compatible search transport, Wazuh 5.x WCS normalization, Security Onion 3 Zeek/Suricata normalization, bounded cross-source correlation, TheHive Public API v1 client with analyst-gated case promotion, a Shuffle approval workflow contract and a hash-chained local audit ledger. CI uses synthetic fixtures and mocked HTTP; no live Wazuh, Security Onion, TheHive or Shuffle deployment is claimed. Security Onion is intentionally treated as a dedicated supported VM, not a generic Compose container.

## Coverage summary

| Capability | Priority upstream projects | Why they matter | Current portfolio status |
|---|---|---|---|
| Unified SIEM / XDR | [Wazuh](https://github.com/wazuh/wazuh), [Security Onion](https://github.com/Security-Onion-Solutions/securityonion), [OpenSearch Security Analytics](https://github.com/opensearch-project/security-analytics) | Central telemetry, endpoint visibility, detection, search, dashboards and investigation | Synthetic Wazuh 5.x WCS and Security Onion 3 Zeek/Suricata adapters plus read-only search transport; live ingestion not yet tested |
| SOAR / case management | [Shuffle](https://github.com/Shuffle/Shuffle), [TheHive](https://github.com/TheHive-Project/TheHive), [Cortex](https://github.com/TheHive-Project/Cortex), [DFIR-IRIS](https://github.com/dfir-iris/iris-web) | Playbook orchestration, incident workflow, observable analysis and case handling | TheHive API v1 client with mocked transport and analyst-gated case promotion; Shuffle approval contract; no live platform or workflow deployment |
| EDR / endpoint visibility | [Wazuh](https://github.com/wazuh/wazuh), [Velociraptor](https://github.com/Velocidex/velociraptor), [osquery](https://github.com/osquery/osquery), [Fleet](https://github.com/fleetdm/fleet) | Host telemetry, query, forensic collection, investigation and endpoint response workflows | SEC-11 now provides offline endpoint snapshot triage with complete record hashing; no live endpoint agent fleet, remote collection or fleet manager |
| Network IDS / IPS / NDR | [Suricata](https://github.com/OISF/suricata), [Zeek](https://github.com/zeek/zeek), [Snort 3](https://github.com/snort3/snort3), [Arkime](https://github.com/Arkime/arkime), [Security Onion](https://github.com/Security-Onion-Solutions/securityonion) | Network signatures, protocol metadata, packet analysis and network threat hunting | Security Onion/Zeek/Suricata remain deployment and adapter targets; SEC-08 is offline JSON prototype |
| Pentest / adversary emulation | [Nuclei](https://github.com/projectdiscovery/nuclei), [OWASP ZAP](https://github.com/zaproxy/zaproxy), [Metasploit](https://github.com/rapid7/metasploit-framework), [CALDERA](https://github.com/mitre/caldera), [Atomic Red Team](https://github.com/redcanaryco/atomic-red-team), [ARTEX community forks](https://github.com/failsafe-security/artex) | Authorized vulnerability assessment, adversary emulation and repeatable security validation | Nuclei, ZAP, Metasploit, CALDERA and Atomic Red Team already catalogued; ARTEX research-only with enhanced supply-chain caution |
| Runtime security | [Falco](https://github.com/falcosecurity/falco), [Tetragon](https://github.com/cilium/tetragon), [KubeArmor](https://github.com/kubearmor/KubeArmor) | Kernel/runtime event telemetry, workload context and policy enforcement | SEC-06 now has documented-subset Falco JSON and Tetragon process_exec normalizers plus synthetic CI replay; no live eBPF runtime or policy enforcement |
| Detection engineering | [Sigma](https://github.com/SigmaHQ/sigma), [pySigma](https://github.com/SigmaHQ/pySigma), [ATT&CK Navigator](https://github.com/mitre-attack/attack-navigator) | Portable detections, conversion, test coverage and ATT&CK mapping | Catalogued; SEC-04 implements a constrained subset, not a complete Sigma backend |
| Threat intelligence | [MISP](https://github.com/MISP/MISP), [OpenCTI](https://github.com/OpenCTI-Platform/opencti), [YARA](https://github.com/VirusTotal/yara) | Indicator lifecycle, enrichment, provenance and artifact classification | Catalogued; SEC-09 currently uses local sample indicators only |
| Software supply chain | [Trivy](https://github.com/aquasecurity/trivy), [Syft](https://github.com/anchore/syft), [Grype](https://github.com/anchore/grype), [Gitleaks](https://github.com/gitleaks/gitleaks) | SBOM generation, vulnerability and secret scanning, release-policy evidence | SEC-12 v0.1 consumes CycloneDX and Trivy JSON offline, rejects duplicate identities and fails closed on unknown severity; scanner execution, VEX and signed provenance remain future work |
| Cloud / workload security | [Falco](https://github.com/falcosecurity/falco), [Trivy](https://github.com/aquasecurity/trivy), [Stratus Red Team](https://github.com/DataDog/stratus-red-team) | Runtime signals, image/configuration scanning and cloud detection validation | Catalogued; SEC-06 is offline event analysis only |

## ARTEX-specific decision

ARTEX is an autonomous multi-agent penetration-testing system, not a SIEM, SOAR, EDR or IDS. It belongs in the controlled offensive-testing category.

The original ARTEX maintainer announced that the project would no longer receive public releases or maintenance and would move closed-source after reported misuse. Reuters reported the maintainer's statement and the removal of the original GitHub project. Community forks now exist, including source-built distributions that make their own audit claims. These claims must be independently verified; a fork name, star count or README statement is not a security assurance.

**Adoption gate for any ARTEX fork:**
1. Identify the exact upstream commit, maintainers, license and complete fork history.
2. Review all code changes, dependencies, container build files, update mechanisms and network destinations.
3. Build from reviewed source; do not run opaque prebuilt images or binaries.
4. Use a disposable, isolated lab with synthetic targets, explicit scope, egress controls, resource limits and a human operator.
5. Capture all test actions and findings; do not connect autonomous pentest agents to production assets or credentials.
6. Reassess legal, license and organizational approval before use.

## Unified target stack (reference design)

- **Endpoint and SIEM:** Wazuh agents, manager and indexer/dashboard. Avoid adding a second endpoint agent until telemetry overlap and host impact are measured.
- **Network visibility:** Security Onion as a dedicated sensor VM with Zeek and Suricata; do not duplicate packet ingestion without a clear data ownership model.
- **SOAR and case management:** Shuffle orchestrates; TheHive owns case lifecycle and analyst decisions. Add Cortex only after analyzer provenance, sandboxing and egress controls are designed.
- **Threat intelligence:** MISP and/or OpenCTI, with source confidence, expiry and licensing controls.
- **Detection engineering:** Sigma/pySigma, ATT&CK Navigator and reproducible replay tests.
- **Controlled testing:** Atomic Red Team and CALDERA in an isolated lab; ARTEX only as an additional research candidate after the adoption gates above.
- **Portfolio intelligence:** SEC-01 through SEC-10 provide original prototypes for normalization, correlation, analyst assistance, policy decisions, offline validation and assurance metrics.

Do not deploy every component by default. Keep one authoritative case system, one SOAR orchestrator and clearly owned telemetry sources. Overlapping agents and collectors can increase endpoint load, data volume, licensing complexity and operational risk.

## Implementation status

- **Catalogued:** upstream repository and intended role are documented.
- **Prototype:** original BARI/portfolio code exists and is covered by project tests.
- **Lab-integrated:** connector has been installed and tested in an isolated environment with recorded evidence.
- **Production-integrated:** supported, monitored, security-reviewed deployment with ownership, runbooks, recovery and acceptance evidence.

The v2.2 local prototype now normalizes synthetic Wazuh, Zeek and Suricata records into a canonical event contract, correlates network records by source IP and bounded time window, creates TheHive alert-ingestion and analyst-promotion case payload drafts with SQLite idempotency/collision detection, and tests a Shuffle approval-gate workflow contract. The full offline replay is covered by CI. The [deployment runbook](SECURITY_LAB_V21_DEPLOYMENT_RUNBOOK.md) includes current platform documentation tracks and realistic hardware sizing; the [threat model](SECURITY_LAB_V21_THREAT_MODEL.md) defines the isolated-lab gates. No live Wazuh, Security Onion, Shuffle or TheHive connector is claimed; no actual TheHive alert/case or Shuffle workflow has been deployed. No production SIEM, SOAR, EDR, IDS/IPS or ARTEX integration is claimed.


## Additional high-adoption upstream candidates (2026-12-28)

| Candidate | Capability | Portfolio adoption decision |
|---|---|---|
| [Trivy](https://github.com/aquasecurity/trivy) | Image, filesystem, IaC, secret and vulnerability scanning | Primary SEC-12 report producer; pin scanner release and run separately from the offline assessor. |
| [CrowdSec](https://github.com/crowdsecurity/crowdsec) | Behavior-based detection, remediation and community blocklists | Evaluate as a complementary edge/log defense; do not enable automatic blocking until false-positive and approval controls are validated. |
| [Arkime](https://github.com/Arkime/arkime) | Full packet capture and session indexing | Add session metadata pivot and packet evidence references to SEC-08; deploy only with explicit retention, privacy and storage limits. |
| [Fleet](https://github.com/fleetdm/fleet) | osquery fleet management | Evaluate for read-only endpoint inventory/query export into SEC-11; no remote collection is enabled in the current prototype. |
| [Chainsaw](https://github.com/WithSecureOpenSource/chainsaw) and [Hayabusa](https://github.com/Yamato-Security/hayabusa) | Windows event log hunting and timeline generation | Use as independent triage comparators and Sigma test corpus sources; preserve tool version and original artifact hashes. |

These are integration candidates, not current BARI dependencies or installed services. Review their licence, data handling, deployment footprint and maintenance status before adoption.
