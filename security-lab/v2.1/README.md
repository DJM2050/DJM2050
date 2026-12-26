# BARI Cybersecurity Integration Lab — v2.1

**Baseline:** Wazuh + Security Onion + Shuffle + TheHive  
**Maturity:** reproducible design + synthetic Wazuh event adapter prototype. Not a deployed SOC.

## 1. Integration decision

The v2.1 baseline assigns one clear responsibility to each platform:

| Layer | Platform | System responsibility |
|---|---|---|
| Endpoint telemetry and SIEM | [Wazuh](https://github.com/wazuh/wazuh) | Agent telemetry, security alerts, integrity monitoring and initial alert triage |
| Network visibility | [Security Onion](https://github.com/Security-Onion-Solutions/securityonion) | Dedicated network sensor, Zeek/Suricata telemetry and network hunting |
| SOAR | [Shuffle](https://github.com/Shuffle/Shuffle) | Approved workflow orchestration and connector execution |
| Incident management | [TheHive](https://github.com/TheHive-Project/TheHive) | Case ownership, tasks, observables, evidence and analyst decisions |

Security Onion is deployed as a dedicated supported VM/appliance, not represented as a generic Docker Compose service. Wazuh, Shuffle and TheHive should each follow their upstream-supported deployment guidance and version-specific prerequisites. This repository does not bundle third-party images or pin unverified deployment manifests.

## 2. Logical data flow

```mermaid
flowchart LR
  EP[Lab endpoints] --> W[Wazuh manager]
  NET[Isolated test network] --> SO[Security Onion VM]
  W --> N[Versioned event adapter]
  SO --> N
  N --> C[Canonical security-event/v1]
  C --> D[Detection and enrichment]
  D --> H[TheHive case]
  H --> A[Analyst approval]
  A --> S[Shuffle playbook]
  S --> H
  S -. approved status only .-> AUD[Audit record]
```

The current code implements only the **synthetic Wazuh alert → canonical event** slice. Security Onion ingestion, TheHive case creation and Shuffle execution are documented integration targets, not implemented connectors. The adapter performs no network calls and cannot execute response actions.

## 3. Repository contents

- `schemas/security-event-v1.schema.json`: canonical event contract.
- `security-lab/v2.1/fixtures/wazuh_alert.json`: synthetic, non-sensitive Wazuh-shaped alert.
- `security-lab/v2.1/fixtures/zeek_conn.json`: synthetic Zeek connection record.
- `security-lab/v2.1/fixtures/suricata_eve_alert.json`: synthetic Suricata EVE alert.
- `security-lab/v2.1/adapter/normalize_event.py`: Wazuh standard-library normalizer.
- `security-lab/v2.1/adapter/normalize_network_event.py`: Zeek and Suricata standard-library normalizer.
- `security-lab/v2.1/tests/`: deterministic unit tests for all three source formats.
- `security-lab/v2.1/README.md`: architecture, deployment boundary and acceptance plan.

## 4. Local validation

Requires Python 3.10+; no third-party packages are needed.

From the repository root:

```bash
python -m unittest discover -s security-lab/v2.1/tests -v
python security-lab/v2.1/adapter/normalize_event.py security-lab/v2.1/fixtures/wazuh_alert.json
python security-lab/v2.1/adapter/normalize_network_event.py security-lab/v2.1/fixtures/zeek_conn.json
python security-lab/v2.1/adapter/normalize_network_event.py security-lab/v2.1/fixtures/suricata_eve_alert.json
```

The normalizer writes one canonical JSON object to stdout. Invalid or incomplete source records fail closed with a non-zero exit code.

## 5. Lab topology and network boundaries

Use a dedicated, disposable virtualization host or isolated lab network. Suggested logical zones:

| Zone | Components | Boundary |
|---|---|---|
| Endpoint lab | One or more disposable Linux/Windows VMs with Wazuh agents | Synthetic identities and test data only |
| Network sensor | Security Onion VM with a dedicated mirrored/test interface | No bridge into production networks |
| SOC services | Wazuh manager/indexer/dashboard, TheHive and Shuffle | Private lab VLAN; admin interfaces not internet-exposed |
| Engineering | Adapter, fixtures and tests | No production secrets; outbound access disabled unless explicitly required for installation |

Do not attach a Security Onion sniffing interface to a production network for this portfolio exercise. Do not publish management ports to the public internet. Restrict analyst/admin access to a VPN or isolated management subnet.

## 6. Integration sequence

1. **Contract and replay (implemented prototype):** validate synthetic Wazuh alerts against the canonical event envelope.
2. **Wazuh lab source:** deploy Wazuh using the official version-matched deployment instructions; export a sanitized test alert.
3. **Security Onion source:** deploy the supported Security Onion VM and generate benign traffic in the isolated test segment; export a sanitized Zeek/Suricata event.
4. **Adapter conformance:** map both source types without losing event IDs, timestamps, source identity or provenance.
5. **TheHive case mapping:** create cases only from deterministic, policy-qualified findings; preserve original event references and deduplicate by stable source IDs.
6. **Shuffle workflow:** trigger only on approved case states; use a dedicated least-privilege service identity and explicit analyst approval for every containment or modification action.
7. **Evidence and assurance:** record connector version, source fixture hash, mapping version, case ID, analyst decision and workflow outcome. Replay the same fixtures to prove idempotency.

## 7. Security and operational controls

- Read-only ingestion first; no automated containment in v2.1.
- Synthetic data only. Never commit credentials, API keys, real personal data or raw production logs.
- Pin upstream releases after compatibility and security review; do not blindly use `latest`.
- Store secrets in a local secret manager or protected environment variables, never in Compose files or Git.
- Use TLS and scoped service identities for any future API integration.
- Treat Shuffle apps/analyzers as untrusted code; restrict egress, filesystem access and credentials.
- Require a human approval step in TheHive before any response workflow.
- Define retention, backup, restore, clock synchronization and audit ownership before a live pilot.

## 8. Acceptance criteria for the next increment

- [x] Canonical event schema and synthetic Wazuh fixture committed.
- [x] Deterministic Wazuh normalizer with unit tests.
- [x] Synthetic Zeek connection and Suricata EVE alert normalizers with unit tests.
- [ ] Replay sanitized Wazuh and Security Onion events from an isolated lab.
- [ ] Demonstrate cross-source event deduplication and provenance preservation.
- [ ] Create a TheHive case in a disposable lab using a least-privilege API identity.
- [ ] Demonstrate a Shuffle workflow that requires analyst approval and records an audit result.
- [ ] Complete threat model, version matrix, backup/restore and access-control review.

**Release statement:** v2.1 is an integration engineering prototype. A passing unit test does not establish that the four upstream platforms are installed, connected, secure or production-ready.
