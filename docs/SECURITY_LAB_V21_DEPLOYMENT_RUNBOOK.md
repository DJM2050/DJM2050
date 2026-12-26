# BARI SOC Lab v2.1 — Deployment and Operations Runbook

## 1. Purpose and scope

This runbook moves the v2.1 local integration prototype toward a controlled, disposable SOC lab. It covers the intended Wazuh + Security Onion + TheHive + Shuffle topology and the already-implemented offline replay pipeline.

**Current evidence boundary:** synthetic Wazuh, Zeek and Suricata records normalize into `security-event/v1`; the local case bridge generates TheHive-compatible case drafts and uses SQLite for idempotency; the Shuffle approval gate is a workflow contract. No service is deployed by this repository, no remote API is called, and no response action is enabled.

## 2. Deployment prerequisites

Before installing any platform, record:

- Hypervisor and host operating system versions.
- CPU, RAM, storage, NIC count and virtualization support.
- Lab subnet plan, DNS, NTP and certificate authority.
- Exact upstream release and installation guide for each platform.
- Support status, license, hardware sizing and upgrade path.
- Data retention, backup location, restore owner and access-control owner.

Do not copy generic resource estimates from this document into a production bill of materials. Use the current official sizing guidance for the exact selected releases. Security Onion must be installed as a supported dedicated VM/appliance with a correctly isolated sniffing interface.

## 3. Network segmentation

Use separate virtual networks or VLANs:

| Zone | Permitted traffic | Prohibited by default |
|---|---|---|
| Endpoint test zone | Test endpoints to Wazuh manager; benign test traffic to sensor | Routing to corporate/production networks |
| Sensor zone | Security Onion management on management NIC; passive capture on isolated test mirror | Management access from untrusted networks; sensor bridge into production |
| SOC services zone | Explicit Wazuh/TheHive/Shuffle service-to-service flows | Publicly exposed admin/API ports |
| Admin zone | Named administrators over VPN or isolated management network | Shared accounts and direct internet administration |
| Engineering zone | Read-only fixture replay and reviewed installation downloads | Production credentials, production logs and uncontrolled egress |

The capture interface must not be used as a management interface. Do not bridge the lab to production. Use synthetic targets and benign traffic only.

## 4. Deployment order

1. **Foundation:** build isolated virtual networks, NTP, DNS, backup target and administrator access.
2. **Wazuh:** install the chosen supported release using its official instructions; enroll disposable test agents; verify agent identity and event timestamps.
3. **Security Onion:** install the chosen supported release as a dedicated VM; validate management and capture NIC separation; generate benign traffic inside the isolated endpoint zone.
4. **TheHive:** deploy using its release-matched official prerequisites; configure a dedicated service identity with only case creation/read permissions required for the pilot.
5. **Shuffle:** deploy using its release-matched official instructions; restrict workflow execution, egress and app permissions; do not add broad administrator credentials to workflow variables.
6. **Integration:** first export sanitized sample events; replay them through the offline adapters and inspect case drafts. Only then configure a reviewed API connector in a non-production environment.
7. **Acceptance:** run duplicate, malformed-event, API-denial, approval-timeout, audit-failure and recovery tests before considering a pilot.

Do not use floating `latest` container tags. Record exact versions and image digests in a separate reviewed deployment bill of materials before installation.

## 5. Data flow and ownership

- Wazuh owns endpoint alerts and host-level source context.
- Security Onion owns network sensor telemetry and hunting context.
- The canonical adapter preserves source event IDs, timestamps, product identity and mapping version.
- TheHive owns incident case lifecycle and analyst decisions.
- Shuffle owns approved workflow orchestration; it does not become a second case system.
- The append-only audit record captures who approved what, under which workflow version, and with which evidence references.

A case is a hypothesis container, not proof of compromise. Analysts must review original evidence and context before escalation or action.

## 6. Secrets and identities

- Create separate non-human identities for each integration.
- Grant the minimum API scopes required; prefer case creation and read-only access initially.
- Store credentials in a secret manager or protected runtime environment, never in Git, workflow JSON, Compose files or logs.
- Rotate credentials after testing and record the owner and expiry.
- Use TLS with certificate validation; do not disable verification to make a connector work.
- Restrict egress to documented endpoints and monitor DNS/network activity from workflow runners.

## 7. Operational controls

| Control | Minimum evidence |
|---|---|
| Time synchronization | NTP source and measured clock offset |
| Availability | Service health checks and named alert owner |
| Storage | Capacity threshold, retention policy and disk-full test |
| Backups | Encrypted backup, restore test and recovery owner |
| Audit | Analyst identity, case ID, decision, timestamp and workflow version |
| Change control | Versioned config, reviewed changes, rollback procedure |
| Detection quality | Replay dataset, expected detections, false-positive review |
| Access review | Periodic identity and permission recertification |
| Incident response | Runbooks, escalation contacts and documented authority |

## 8. Go/no-go acceptance gates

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

## 9. Rollback and containment

For a lab fault, stop workflow execution first, revoke the integration service identity, preserve logs and configuration, and isolate the affected lab VM/network. Do not delete evidence before incident review. Restore from a known-good snapshot only after confirming that credentials and trust material are safe. Production rollback requires a separately approved operational plan.

## 10. Authoritative project references

- [Wazuh documentation](https://documentation.wazuh.com/current/index.html)
- [Security Onion documentation](https://docs.securityonion.net/en/2.4/)
- [TheHive documentation](https://docs.strangebee.com/thehive/)
- [Shuffle documentation](https://shuffler.io/docs)
- [v2.1 local integration prototype](../security-lab/v2.1/README.md)

The upstream documentation and supported release requirements take precedence over this portfolio runbook.
