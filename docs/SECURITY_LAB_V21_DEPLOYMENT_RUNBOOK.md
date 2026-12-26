# BARI SOC Lab v2.1 — Deployment and Operations Runbook

## 1. Purpose and scope

This runbook moves the v2.1 local integration prototype toward a controlled, disposable SOC lab. It covers the intended Wazuh + Security Onion + TheHive + Shuffle topology and the already-implemented offline replay pipeline.

**Current evidence boundary:** synthetic Wazuh, Zeek and Suricata records normalize into `security-event/v1`; the local case bridge generates TheHive-compatible case drafts and uses SQLite for idempotency; the Shuffle approval gate is a workflow contract. No service is deployed by this repository, no remote API is called, and no response action is enabled.

## 2. Version and compatibility baseline

Documentation checked on 2026-12-26 points to these current documentation tracks:

| Platform | Documentation track | Deployment gate |
|---|---|---|
| Wazuh | 5.0 installation and quickstart docs | Confirm exact 5.0 patch and API/event export compatibility |
| Security Onion | 3.x documentation | Confirm ISO release, checksum, x86-64 host and dedicated capture NIC |
| TheHive | 6.x documentation | Use Public API v1; API v0 is deprecated in TheHive 5.4+ |
| Shuffle | Current workflow documentation | Confirm self-hosted edition/version, User Input behavior and app permissions |

This is a documentation baseline, not a validated compatibility matrix. Do not pin or install these versions as a presumed compatible bundle. Record exact patch versions, image digests and API behavior after compatibility testing. TheHive documents POST /api/v1/alert for alert intake, POST /api/v1/alert/{alertId}/case for alert-to-case promotion, POST /api/v1/case for case creation, and POST /api/v1/case/{caseId}/observable for case observables. Prefer the alert-first path: ingest a detection as an alert with a stable sourceRef, let an analyst validate it, then promote it to a case. Use API v1; TheHive 5.6 documentation says API v0 is deprecated. The service identity must use TLS and the target release's documented bearer/API-key authentication; never disable certificate validation. Shuffle documents a User Input node that pauses execution for human approval/denial. Map the JSON workflow contract to the actual node types and verify timeout semantics in the selected release.

## 3. Resource sizing gate

Official minimums are a floor, not a recommended all-in-one host specification:

| Component / mode | Documented minimum or sizing point | Notes |
|---|---|---|
| Security Onion 3 Standalone | 4 CPU cores, 24 GB RAM, 200 GB storage, 2 NICs | x86-64 only; minimum for standalone evaluation/POC |
| Security Onion 3 Eval | 4 CPU cores, 8 GB RAM, 200 GB storage, 2 NICs | Temporary evaluation mode; not production and feature-limited |
| Wazuh 5.0 all-in-one, 1–25 endpoints | 4 vCPU, 8 GB RAM, 120 GB storage | Quickstart sizing, 90-day findings assumption |
| Wazuh 5.0 all-in-one, 26–50 endpoints | 8 vCPU, 16 GB RAM, 160 GB storage | Quickstart sizing |
| Wazuh 5.0 all-in-one, 51–100 endpoints | 8 vCPU, 16 GB RAM, 230 GB storage | Quickstart sizing |

For a separate-VM lab using Security Onion Standalone plus Wazuh's 1–25 endpoint all-in-one profile, the documented component minimums already total **32 GB RAM and 320 GB storage**, before the hypervisor, TheHive, Shuffle, operating-system overhead, event growth and retention headroom. TheHive and Shuffle require additional capacity. Do not plan this stack on a low-memory laptop or single small VM. A Security Onion Eval configuration lowers its own memory floor but is temporary and is not a production architecture.

Sources: [Security Onion 3 hardware requirements](https://docs.securityonion.net/en/3/main/hardware/), [Security Onion 3 architecture](https://docs.securityonion.net/en/3/main/architecture/), [Wazuh 5.0 quickstart sizing](https://documentation.wazuh.com/current/quickstart.html), [TheHive 6 case API functions](https://docs.strangebee.com/thehive/user-guides/organization/configure-organization/manage-functions/functions-objects/), [TheHive 5.6 release notes and API v0 deprecation](https://docs.strangebee.com/thehive/release-notes/release-notes-5.6/), [Shuffle workflow and User Input documentation](https://github.com/Shuffle/shuffle-docs/blob/master/docs/workflows.md).

The repository includes a read-only host check: run python security-lab/v2.1/integration/preflight.py --path /path/to/lab-storage on the Linux host before provisioning. It checks the combined Security Onion Standalone + Wazuh 1–25 endpoint component floor, excluding loopback from the NIC count. A pass is necessary only for that component floor; it does not certify TheHive/Shuffle capacity, virtualization performance, storage IOPS or production suitability.

## 4. Deployment prerequisites

Before installing any platform, record:

- Hypervisor and host operating system versions.
- CPU, RAM, storage, NIC count and virtualization support.
- Lab subnet plan, DNS, NTP and certificate authority.
- Exact upstream release and installation guide for each platform.
- Support status, license, hardware sizing and upgrade path.
- Data retention, backup location, restore owner and access-control owner.

Do not copy generic resource estimates from this document into a production bill of materials. Use the current official sizing guidance for the exact selected releases. Security Onion must be installed as a supported dedicated VM/appliance with a correctly isolated sniffing interface.

The repository includes a local hash-chained audit ledger at security-lab/v2.1/integration/audit_ledger.py. It detects record edits and broken chains but cannot prevent a privileged administrator from rewriting the entire local file; production approval records must also be forwarded to a separately administered append-only/immutable audit destination. Verify a local ledger with python security-lab/v2.1/integration/audit_ledger.py verify --ledger /path/to/audit.jsonl.\n\nThe repository includes an opt-in client at security-lab/v2.1/integration/thehive_api_client.py. It uses HTTPS with certificate validation and Bearer API-key authentication, creates alerts through API v1, and blocks alert-to-case promotion unless analyst_approved, analyst_id and approval_reason are explicitly supplied. CI tests mock HTTP calls; no live TheHive server has been contacted. Load THEHIVE_URL and THEHIVE_API_KEY from a secret manager at runtime and never place them in source files or workflow definitions.

## 5. Network segmentation

Use separate virtual networks or VLANs:

| Zone | Permitted traffic | Prohibited by default |
|---|---|---|
| Endpoint test zone | Test endpoints to Wazuh manager; benign test traffic to sensor | Routing to corporate/production networks |
| Sensor zone | Security Onion management on management NIC; passive capture on isolated test mirror | Management access from untrusted networks; sensor bridge into production |
| SOC services zone | Explicit Wazuh/TheHive/Shuffle service-to-service flows | Publicly exposed admin/API ports |
| Admin zone | Named administrators over VPN or isolated management network | Shared accounts and direct internet administration |
| Engineering zone | Read-only fixture replay and reviewed installation downloads | Production credentials, production logs and uncontrolled egress |

The capture interface must not be used as a management interface. Do not bridge the lab to production. Use synthetic targets and benign traffic only.

## 6. Deployment order

1. **Foundation:** build isolated virtual networks, NTP, DNS, backup target and administrator access.
2. **Wazuh:** install the chosen supported release using its official instructions; enroll disposable test agents; verify agent identity and event timestamps.
3. **Security Onion:** install the chosen supported release as a dedicated VM; validate management and capture NIC separation; generate benign traffic inside the isolated endpoint zone.
4. **TheHive:** deploy using its release-matched official prerequisites; configure a dedicated service identity with only case creation/read permissions required for the pilot.
5. **Shuffle:** deploy using its release-matched official instructions; restrict workflow execution, egress and app permissions; do not add broad administrator credentials to workflow variables.
6. **Integration:** first export sanitized sample events; replay them through the offline adapters and inspect case drafts. Only then configure a reviewed API connector in a non-production environment.
7. **Acceptance:** run duplicate, malformed-event, API-denial, approval-timeout, audit-failure and recovery tests before considering a pilot.

Do not use floating `latest` container tags. Record exact versions and image digests in a separate reviewed deployment bill of materials before installation.

## 7. Data flow and ownership

- Wazuh owns endpoint alerts and host-level source context.
- Security Onion owns network sensor telemetry and hunting context.
- The canonical adapter preserves source event IDs, timestamps, product identity and mapping version.
- TheHive owns alert triage, incident case lifecycle and analyst decisions. Detection events should enter as alerts; case creation/promotion follows analyst review.
- Shuffle owns approved workflow orchestration; it does not become a second case system.
- The append-only audit record captures who approved what, under which workflow version, and with which evidence references.

A case is a hypothesis container, not proof of compromise. Analysts must review original evidence and context before escalation or action.

## 8. Secrets and identities

- Create separate non-human identities for each integration.
- Grant the minimum API scopes required; prefer case creation and read-only access initially.
- Store credentials in a secret manager or protected runtime environment, never in Git, workflow JSON, Compose files or logs.
- Rotate credentials after testing and record the owner and expiry.
- Use TLS with certificate validation; do not disable verification to make a connector work.
- Restrict egress to documented endpoints and monitor DNS/network activity from workflow runners.

## 9. Operational controls

| Control | Minimum evidence |
|---|---|
| Time synchronization | NTP source and measured clock offset |
| Availability | Service health checks and named alert owner |
| Storage | Capacity threshold, retention policy and disk-full test |
| Backups | Encrypted backup, restore test and recovery owner |
| Audit | Analyst identity, case ID, decision, timestamp and workflow version; local hash chain plus independent immutable remote retention |
| Change control | Versioned config, reviewed changes, rollback procedure |
| Detection quality | Replay dataset, expected detections, false-positive review |
| Access review | Periodic identity and permission recertification |
| Incident response | Runbooks, escalation contacts and documented authority |

## 10. Go/no-go acceptance gates

A lab integration is not accepted until all applicable checks pass:

- [ ] Service versions and image digests recorded.
- [ ] Management and sensor networks demonstrably separated.
- [ ] Wazuh endpoint alert exported and normalized with source provenance intact.
- [ ] Zeek and Suricata records exported from the isolated Security Onion sensor and normalized.
- [ ] Invalid or incomplete events are rejected without partial case creation.
- [ ] Replayed event IDs are idempotent; same ID with changed content raises a conflict.
- [ ] TheHive API connector uses TLS and a least-privilege service identity.
- [ ] Shuffle workflow requires attributable analyst approval; timeout means deny.
- [ ] No high-impact response action is enabled in the pilot.
- [ ] Audit failure causes workflow failure, not silent success.
- [ ] Backup and restore are tested.
- [ ] Threat model, privacy review and operating ownership are signed off.

## 11. Rollback and containment

For a lab fault, stop workflow execution first, revoke the integration service identity, preserve logs and configuration, and isolate the affected lab VM/network. Do not delete evidence before incident review. Restore from a known-good snapshot only after confirming that credentials and trust material are safe. Production rollback requires a separately approved operational plan.

## 12. Authoritative project references

- [Wazuh documentation](https://documentation.wazuh.com/current/index.html)
- [Security Onion 3 documentation](https://docs.securityonion.net/en/3/main/)
- [TheHive 6 documentation](https://docs.strangebee.com/thehive/)
- [Shuffle documentation](https://shuffler.io/docs)
- [v2.1 local integration prototype](../security-lab/v2.1/README.md)

The upstream documentation and supported release requirements take precedence over this portfolio runbook.
