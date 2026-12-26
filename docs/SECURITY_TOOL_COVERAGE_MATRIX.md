# Security Tool Coverage & Integration Matrix

**Purpose:** distinguish tools already catalogued from tools implemented in this repository and from integrations still requiring a lab. The matrix is a selection guide, not a ranking by GitHub stars.

## Coverage summary

| Capability | Priority upstream projects | Why they matter | Current portfolio status |
|---|---|---|---|
| Unified SIEM / XDR | [Wazuh](https://github.com/wazuh/wazuh), [Security Onion](https://github.com/Security-Onion-Solutions/securityonion), [OpenSearch Security Analytics](https://github.com/opensearch-project/security-analytics) | Central telemetry, endpoint visibility, detection, search, dashboards and investigation | Wazuh and Security Onion catalogued; no live deployment or connector |
| SOAR / case management | [Shuffle](https://github.com/Shuffle/Shuffle), [TheHive](https://github.com/TheHive-Project/TheHive), [Cortex](https://github.com/TheHive-Project/Cortex), [DFIR-IRIS](https://github.com/dfir-iris/iris-web) | Playbook orchestration, incident workflow, observable analysis and case handling | TheHive and DFIR-IRIS catalogued; Shuffle and Cortex now added; no operational playbooks or connector |
| EDR / endpoint visibility | [Wazuh](https://github.com/wazuh/wazuh), [Velociraptor](https://github.com/Velocidex/velociraptor), [osquery](https://github.com/osquery/osquery), [Fleet](https://github.com/fleetdm/fleet) | Host telemetry, query, forensic collection, investigation and endpoint response workflows | Wazuh and Velociraptor catalogued; osquery and Fleet now added; no live endpoint agent fleet |
| Network IDS / IPS / NDR | [Suricata](https://github.com/OISF/suricata), [Zeek](https://github.com/zeek/zeek), [Snort 3](https://github.com/snort3/snort3), [Security Onion](https://github.com/Security-Onion-Solutions/securityonion) | Network signatures, protocol metadata, packet analysis and network threat hunting | Suricata, Zeek and Security Onion catalogued; Snort 3 now added; SEC-08 is offline JSON prototype |
| Pentest / adversary emulation | [Nuclei](https://github.com/projectdiscovery/nuclei), [OWASP ZAP](https://github.com/zaproxy/zaproxy), [Metasploit](https://github.com/rapid7/metasploit-framework), [CALDERA](https://github.com/mitre/caldera), [Atomic Red Team](https://github.com/redcanaryco/atomic-red-team), [ARTEX community forks](https://github.com/failsafe-security/artex) | Authorized vulnerability assessment, adversary emulation and repeatable security validation | Nuclei, ZAP, Metasploit, CALDERA and Atomic Red Team already catalogued; ARTEX now added as research-only with enhanced supply-chain caution |
| Detection engineering | [Sigma](https://github.com/SigmaHQ/sigma), [pySigma](https://github.com/SigmaHQ/pySigma), [ATT&CK Navigator](https://github.com/mitre-attack/attack-navigator) | Portable detections, conversion, test coverage and ATT&CK mapping | Catalogued; SEC-04 implements a constrained subset, not a complete Sigma backend |
| Threat intelligence | [MISP](https://github.com/MISP/MISP), [OpenCTI](https://github.com/OpenCTI-Platform/opencti), [YARA](https://github.com/VirusTotal/yara) | Indicator lifecycle, enrichment, provenance and artifact classification | Catalogued; SEC-09 currently uses local sample indicators only |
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

A practical open-source lab stack can be assembled as:

- **Collection and endpoint:** Wazuh agents + osquery/Fleet + Velociraptor (use only the endpoint components needed).
- **Network visibility:** Suricata + Zeek, with Security Onion as an integrated monitoring distribution where appropriate.
- **SIEM and search:** Wazuh Indexer/Dashboard or OpenSearch Security Analytics; avoid duplicating ingestion and alert pipelines without a clear data ownership model.
- **Case management and SOAR:** TheHive + Cortex + Shuffle, with approval gates, restricted analyzers and dedicated service identities.
- **Threat intelligence:** MISP and/or OpenCTI, with source confidence, expiry and licensing controls.
- **Detection engineering:** Sigma/pySigma, ATT&CK Navigator and reproducible replay tests.
- **Controlled testing:** Atomic Red Team and CALDERA in an isolated lab; ARTEX only as an additional research candidate after the adoption gates above.
- **Portfolio intelligence:** SEC-01 through SEC-10 provide original prototypes for normalization, correlation, analyst assistance, policy decisions, offline validation and assurance metrics.

Do not deploy every component by default. Select one authoritative SIEM/indexer, one case-management workflow and clearly owned telemetry sources. Overlapping agents and collectors can increase endpoint load, data volume, licensing complexity and operational risk.

## Implementation status

- **Catalogued:** upstream repository and intended role are documented.
- **Prototype:** original BARI/portfolio code exists and is covered by project tests.
- **Lab-integrated:** connector has been installed and tested in an isolated environment with recorded evidence.
- **Production-integrated:** supported, monitored, security-reviewed deployment with ownership, runbooks, recovery and acceptance evidence.

At the time of this document, the upstream tools in this matrix are **catalogued references**. The SEC projects are independently runnable, CI-validated prototypes. No live SIEM, SOAR, EDR, IDS/IPS or ARTEX integration is claimed.
