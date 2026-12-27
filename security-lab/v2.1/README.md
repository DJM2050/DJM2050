# BARI Cybersecurity Integration Lab — v2.2 engineering increment

**Baseline:** Wazuh + Security Onion + Shuffle + TheHive  
**Maturity:** v2.1 offline SOC pipeline plus v2.2 read-only Elasticsearch-compatible source-search transport, source connector contract, bounded event correlation, TheHive alert/case payload drafts, analyst-gated API promotion, durable deduplication and local hash-chained audit ledger. Not a deployed SOC.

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
  N --> EVT[Canonical security-event/v1]
  EVT --> D[Detection and enrichment]
  D --> H[TheHive alert]
  H --> A[Analyst validation and case promotion]
  A --> CASE[TheHive case]
  CASE --> S[Shuffle webhook]
  S --> U[User Input approval]
  U --> AUD[Audit ledger / remote sink]
```

The current code implements **synthetic Wazuh/Zeek/Suricata fixtures → canonical events → TheHive alert/case payload drafts**. The case bridge is local-only and writes JSONL alert/case payload drafts. The opt-in API client can submit an alert over HTTPS and promote it only when an analyst approval flag, identity and reason are explicitly supplied; its CI tests use mocked HTTP and do not contact a TheHive server. The intended live sequence is alert ingestion, analyst review, case promotion, then case-state-triggered Shuffle workflow. The Shuffle artifact is a tested workflow contract, not an imported or executed Shuffle workflow. No live Wazuh/Security Onion connector or response action is enabled. The local audit chain is tamper-evident, not immutable against a privileged full-file rewrite; production requires a remote append-only sink.

## 3. Repository contents

- `schemas/security-event-v1.schema.json`: canonical event contract.
- `security-lab/v2.1/fixtures/wazuh_alert.json`: synthetic, non-sensitive Wazuh 4.x-shaped alert.
- `security-lab/v2.1/fixtures/wazuh5_wcs_hit.json`: synthetic Wazuh 5.x WCS Elasticsearch hit.
- `security-lab/v2.1/fixtures/security_onion3_zeek_hit.json` and `security_onion3_suricata_alert_hit.json`: synthetic Security Onion 3 Elasticsearch hits.
- `security-lab/v2.1/fixtures/zeek_conn.json`: synthetic Zeek connection record.
- `security-lab/v2.1/fixtures/suricata_eve_alert.json`: synthetic Suricata EVE alert.
- `security-lab/v2.1/adapter/normalize_event.py`: Wazuh 4.x-shaped alert fixture normalizer.
- `security-lab/v2.1/adapter/normalize_wazuh5_wcs.py`: Wazuh 5.x WCS Elasticsearch-hit normalizer; retains index/document provenance and excludes raw `event.original`.
- `security-lab/v2.1/adapter/normalize_network_event.py`: raw Zeek and Suricata fixture normalizer.
- `security-lab/v2.1/adapter/normalize_security_onion3.py`: Security Onion 3 Elasticsearch-hit normalizer for documented Zeek `log.id.uid` / source / destination fields and Suricata NIDS alert rule fields.
- `security-lab/v2.1/integration/correlate_events.py`: deterministic correlation by shared source IP and bounded time window.
- `security-lab/v2.1/integration/case_bridge.py`: TheHive-compatible grouped alert/case payload mapper with SQLite idempotency and event-ID collision detection.
- `security-lab/v2.1/integration/thehive_api_client.py`: opt-in TheHive Public API v1 client with HTTPS enforcement and explicit analyst approval for alert-to-case promotion.
- `security-lab/v2.1/integration/read_only_search_client.py`: bounded, TLS-validated, read-only Elasticsearch-compatible search transport; no index, bulk, update or delete methods.
- `docs/SECURITY_LAB_V22_SOURCE_CONNECTOR_CONTRACT.md`: Wazuh 5.x / Security Onion 3.x source access decisions, trust boundaries, mapping requirements and acceptance criteria.
- `security-lab/v2.1/integration/audit_ledger.py`: local hash-chained analyst-decision ledger with verification and tamper detection.
- `security-lab/v2.1/integration/run_demo.py`: one-command replay of all three sources through correlation and case generation.
- `security-lab/v2.1/integration/preflight.py`: read-only Linux host check against the documented Security Onion Standalone + Wazuh component floor.
- `security-lab/v2.1/workflows/shuffle_approval_gate.json`: approval-gated workflow contract with an empty response-action allowlist.
- `security-lab/v2.1/tests/`: deterministic adapter, correlation, case-bridge, API-client, preflight, hash-chain audit, deduplication and workflow-contract tests.
- `security-lab/v2.1/README.md`: architecture, deployment boundary and acceptance plan.

## 4. Local validation

Requires Python 3.10+; no third-party packages are needed.

From the repository root:

```bash
python -m unittest discover -s security-lab/v2.1/tests -v
python security-lab/v2.1/adapter/normalize_event.py security-lab/v2.1/fixtures/wazuh_alert.json
python security-lab/v2.1/adapter/normalize_network_event.py security-lab/v2.1/fixtures/zeek_conn.json
python security-lab/v2.1/adapter/normalize_network_event.py security-lab/v2.1/fixtures/suricata_eve_alert.json
python security-lab/v2.1/adapter/normalize_event.py security-lab/v2.1/fixtures/wazuh_alert.json > /tmp/wazuh-event.json
python security-lab/v2.1/integration/case_bridge.py /tmp/wazuh-event.json
python security-lab/v2.1/integration/run_demo.py --output-dir /tmp/bari-v21-demo
python security-lab/v2.1/integration/preflight.py --path /path/to/lab-storage
python security-lab/v2.1/integration/audit_ledger.py verify --ledger /path/to/audit.jsonl
# Expected first run: 3 source events, 2 correlation groups, 2 case drafts.
# Expected second run: 0 new drafts; both existing groups are skipped.
```

The host preflight checks x86-64, logical CPUs, memory, free storage and non-loopback NIC count. Its component floor excludes TheHive, Shuffle, host overhead and capacity headroom; passing does not prove deployment readiness. Each normalizer writes one canonical JSON object to stdout. The case bridge writes local drafts to `.security-lab/out/thehive-case-drafts.jsonl` and tracks processed event IDs in `.security-lab/state/case-bridge.sqlite3`. Replaying the same event is skipped; reusing an event ID with changed content fails closed. Use `--state-db` and `--output` to select alternate local paths. No remote submission option is enabled. The full demo correlates the Zeek and Suricata records sharing a source IP inside the 300-second window, keeps the Wazuh event as a singleton, and creates two case drafts. Replaying the same fixture set skips both groups. Each grouped case preserves all source event IDs and uses the highest source severity.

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

1. **Contract and replay (implemented prototype):** validate synthetic Wazuh, Zeek and Suricata alerts against the canonical event envelope.
2. **Wazuh lab source:** deploy Wazuh using the official version-matched deployment instructions; export a sanitized test alert.
3. **Security Onion source:** deploy the supported Security Onion VM and generate benign traffic in the isolated test segment; export a sanitized Zeek/Suricata event.
4. **Adapter conformance:** map both source types without losing event IDs, timestamps, source identity or provenance.
5. **Correlation and TheHive case mapping (offline prototype implemented):** correlate events by shared source IP and time window; preserve every event ID; create one TheHive-compatible case draft per group. SQLite idempotency prevents duplicate drafts and rejects changed-content collisions. Live API submission remains gated.
6. **Shuffle workflow contract (implemented):** validate case state, require analyst approval, deny by default and specify required audit fields. The contract is not yet deployed into a Shuffle instance; audit persistence must be verified in the actual platform.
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
- [x] Deterministic Wazuh 4.x-shaped alert and Wazuh 5.x WCS event normalizers with unit tests.
- [x] Synthetic Zeek connection and Suricata EVE alert normalizers with unit tests.
- [x] Security Onion 3 Elasticsearch mappings for Zeek conn and Suricata NIDS alert documents, validated with synthetic fixtures.
- [ ] Replay sanitized Wazuh and Security Onion events from an isolated lab.
- [x] Implement and test a read-only, TLS-validated, bounded search transport with explicit index patterns and pagination contract.
- [x] Add a Wazuh 5.x WCS normalizer using the documented normalized event field model and a synthetic Elasticsearch-hit fixture.
- [x] Document Wazuh 5.x API separation and Security Onion Pro API licensing boundary.
- [x] Demonstrate same-source event idempotency, collision rejection and provenance preservation in local case-draft generation.
- [x] Correlate synthetic Zeek and Suricata records by shared source IP and bounded time window; preserve source evidence in a single case draft.
- [x] Generate TheHive-compatible case payloads and observable drafts offline.
- [ ] Create a TheHive case in a disposable lab using a least-privilege API identity.
- [x] Define and test a Shuffle approval-gate workflow contract with default-deny response actions.
- [ ] Import and execute the workflow in a disposable Shuffle instance and verify audit persistence.
- [x] Document the threat model, abuse cases and deployment/operations runbook.
- [ ] Freeze the exact platform version matrix, test backup/restore and complete access-control review.

**Release statement:** v2.2 adds a tested read-only search transport and source integration contract; it does not add live Wazuh or Security Onion connectivity. A passing unit test does not establish that the four upstream platforms are installed, connected, secure or production-ready.
