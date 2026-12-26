# BARI SOC Integration Lab v2.1 — Threat Model

## 1. System and security objective

The lab ingests endpoint and network security records, normalizes them into a versioned event contract, creates incident case drafts, and defines an approval-gated orchestration workflow.

**Security objective:** preserve event provenance and integrity, prevent untrusted telemetry or workflow content from causing unauthorized actions, and make analyst decisions attributable.

**Out of scope:** production monitoring, automated containment, autonomous exploitation, unrestricted threat hunting, and deployment into corporate networks.

## 2. Assets

- Source telemetry and original event identifiers.
- Canonical events and mapping logic.
- TheHive alert records, promoted cases, observables and analyst decisions.
- Integration credentials and service identities.
- Shuffle workflow definitions and app extensions.
- Audit records, timestamps and evidence hashes.
- Lab network boundaries and hypervisor control plane.

## 3. Trust boundaries

| Boundary | Untrusted input | Required control |
|---|---|---|
| Endpoint/network sensor → adapter | Logs, protocol metadata, signatures, malformed fields | Strict parsing, size limits, schema validation, provenance retention |
| Adapter → case bridge | Canonical JSON and entity values | Contract validation, stable IDs, collision detection, idempotent state |
| Case bridge → TheHive | Alert/case title, description, tags, observables and source references | Least-privilege identity, escaping, TLS, API v1 payload validation and no broad permissions |
| TheHive → Shuffle | Analyst-promoted case state and metadata | Authenticated webhook, accepted-state allowlist, stable case/event references and replay protection |
| Shuffle apps → external systems | App code, enrichment responses, secrets | App review, egress allowlist, isolated runner and scoped credentials |
| Analyst → approval gate | Approval/rejection and reason | Authenticated named user, attributable timestamp and fail-closed timeout |
| Lab → enterprise network | Sensor and management traffic | Physical/virtual segmentation, no production route and deny-by-default egress |

## 4. Principal threats and mitigations

| Threat | Example | Mitigation / evidence |
|---|---|---|
| Event spoofing | Forged endpoint or network alert | Source authentication where supported; retain sensor identity; do not equate an event with confirmed compromise |
| Parser abuse | Malformed JSON, oversized nested data, invalid timestamps | Input limits, strict type checks, fuzz/property tests before live exposure |
| Event-ID collision | Same source ID reused with altered content | SQLite fingerprint check; conflict fails closed; preserve original event |
| Duplicate case storm | Replayed webhook or retry | Idempotency key, deduplication state, bounded retries and dead-letter handling |
| Prompt / instruction injection | Malicious text embedded in logs or observables | Treat telemetry as data, never instructions; no model-authorized execution |
| Credential theft | Workflow app leaks API key | Secret manager, short-lived/scoped identities, rotation and egress restrictions |
| Malicious Shuffle app | App performs unexpected outbound calls | Review source and permissions; isolated runner; explicit egress allowlist |
| Unauthorized containment | Playbook isolates endpoint without approval | Empty v2.1 action allowlist; human approval; no executor in offline prototype |
| Approval spoofing | Forged or replayed approval | Authenticated identity, case/workflow binding, nonce/expiry and immutable audit record in live implementation |
| Evidence tampering | Case record altered or logs deleted | Append-only audit destination, hashes, restricted write access and backups |
| Sensor pivot | Security Onion capture interface routes into production | Dedicated capture NIC, no bridge, network ACLs and configuration inspection |
| Resource exhaustion | Event flood fills indexer or disks | Rate limits, queue/back-pressure, storage alerts, retention and resource quotas |
| Supply-chain compromise | Compromised images or extensions | Exact version/digest pinning, SBOM, signature/provenance checks and change review |

## 5. Abuse cases and required tests

1. Submit malformed or oversized source records; the parser must reject them without writing a case.
2. Replay an identical event; the case bridge must skip it.
3. Reuse an event ID with different content; the bridge must raise a conflict.
4. Submit a case outside the accepted state/tag policy; the workflow must stop.
5. Withhold analyst approval or let approval expire; the workflow must deny.
6. Simulate an audit sink failure; the workflow must fail closed.
7. Attempt an action not in the allowlist; the policy gate must deny it.
8. Attempt to reach an unapproved destination from an app runner; egress controls must block it.
9. Remove the integration identity; API calls must fail without fallback to a privileged identity.
10. Restore from backup; validate case, workflow and audit consistency.

## 6. Residual risks

- Source sensors may be compromised or misconfigured.
- A legitimate source event can still be a false positive or incomplete observation.
- TheHive/Shuffle API and payload details vary by release; alert ingestion, alert-to-case promotion, webhook authentication and User Input approval behavior must be tested against exact versions.
- SQLite state is suitable for this local prototype, not a distributed multi-worker production deployment.
- An approval record does not guarantee the underlying action is safe; execution needs a separate policy enforcement point.
- This prototype does not provide immutable remote audit storage or cryptographic event signing.

## 7. Release gate

No production claim is permitted until the exact platform versions, identities, network boundaries, API behavior, audit retention, recovery, privacy requirements and operational ownership have been independently reviewed and tested. The current release remains a local synthetic-data engineering prototype.
