# Read-only source connector contract — v2.2 engineering increment

**Status:** interface and transport contract; no live source connection is configured or claimed.

## Purpose

Define a safe, testable boundary for pulling event documents from the two telemetry stores without coupling the portfolio to an unverified live schema. The implementation in `integration/read_only_search_client.py` supports bounded, authenticated, TLS-validated Elasticsearch-compatible searches. It has no write, delete, index, bulk, or administrative methods.

## Platform-specific integration decisions

| Source | Read path | Important boundary |
|---|---|---|
| Wazuh 5.x | Wazuh indexer API / Elasticsearch-compatible search against an explicitly configured Wazuh event data stream | The Wazuh manager API manages agents and manager operations; it is not the event-search API. Wazuh 5.x uses the Wazuh Common Schema and `wazuh-events-v5-<category>` data streams. |
| Security Onion 3.x | Read-only Elasticsearch search against explicitly approved event indices, or the Security Onion API where licensed and enabled | The Security Onion API is documented as a Security Onion Pro enterprise feature. Do not make the project dependent on that API or assume it is available in a community lab. |
| TheHive 6.x | Existing opt-in Public API v1 client | Alert creation is separate from analyst-authorized case promotion. No automatic containment. |
| Shuffle | Existing workflow contract | Contract is not imported or executed. Human approval and audit persistence must be validated in a real instance. |

References:
- Wazuh architecture and component/API separation: https://documentation.wazuh.com/current/getting-started/architecture.html
- Wazuh indexer API: https://documentation.wazuh.com/current/user-manual/indexer-api/index.html
- Wazuh 5.x event normalization and data streams: https://documentation.wazuh.com/current/user-manual/data-analysis/events.html
- Security Onion API licensing and scope: https://docs.securityonion.net/en/3/main/connect-api.html
- Security Onion 3 Zeek field mapping: https://docs.securityonion.net/en/3/main/zeek-fields.html
- Security Onion 3 NIDS alert fields: https://docs.securityonion.net/en/3/main/alert-data-fields.html

## Transport contract

1. Require HTTPS and certificate verification. A custom CA bundle may be supplied; certificate verification cannot be disabled.
2. Use a dedicated read-only identity scoped to the approved event indices/data streams. Do not reuse an administrator account.
3. Supply credentials through a protected runtime environment or secret manager. Never put credentials in source files, CLI arguments, fixtures, workflow JSON, or GitHub.
4. Require an explicit index/data-stream pattern. No wildcard-all or cluster-wide index enumeration.
5. Bound each request to 1–500 records and a configurable response-byte ceiling. Use deterministic sorting with `search_after` for pagination.
6. The transport only calls `POST /{index}/_search`; Elasticsearch search uses POST for its query body. The client exposes no mutation method.
7. Do not log authorization headers, passwords, full source documents, or raw sensitive telemetry.
8. Normalize each returned `_source` with a source-specific mapping profile. Preserve `_index`, `_id`, source timestamp and original event reference as provenance.
9. Reject unknown or incomplete mappings rather than silently inventing timestamps, severity, identity, or source fields.

## Mapping is deliberately separate

Security Onion 3 Zeek and Suricata mappings now use the platform's documented Elasticsearch field contracts: Zeek `ts` is indexed as `@timestamp`, `uid` as `log.id.uid`, originator/responder IPs and ports as `source.*` and `destination.*`; Suricata NIDS alerts expose `event.module:Suricata`, `event.dataset:alert`, `source.*`, `destination.*`, `network.transport`, and `rule.*`. The v2.2 adapter consumes those fields and preserves index/document provenance. The mapping is validated with synthetic records; actual deployed parser output still requires lab verification.

The Wazuh 5.x normalized event model and Security Onion's Zeek/Suricata event mappings are not assumed to be identical. A Wazuh 5.x WCS normalizer now consumes an Elasticsearch hit, preserves the Wazuh event ID plus index/document provenance, and deliberately excludes `event.original` from the canonical payload. It is validated against a synthetic fixture shaped from the documented WCS event example. The existing Wazuh alert-shaped and Zeek/Suricata normalizers remain offline fixture adapters. Before enabling a live mapping, collect sanitized representative documents from the exact deployed versions and test:
- timestamp field and timezone;
- stable source event identifier;
- event category and event type;
- severity semantics;
- source/destination IP and port fields;
- host/agent identity;
- original index and document ID;
- duplicate delivery and late-arriving event behavior.

No live schema sample has been supplied, so no live source mapping is marked complete.

## Operational controls and failure behavior

- Search-only credentials, explicit index allowlist and network egress allowlist.
- TLS verification enabled; no insecure remote transport mode.
- Query timeout, result count cap and response-byte cap.
- Fail closed on invalid JSON, malformed search responses, invalid index patterns, and missing required source fields.
- Use a durable checkpoint only after the downstream event has been persisted idempotently. Do not advance a checkpoint on partial batch failure.
- Apply a bounded overlap window when polling so late-arriving events are not lost; deduplicate using source system + index + document ID, not timestamp alone.
- Keep ingestion read-only. Any response action remains outside this increment and requires a separate threat model, approval policy, and test plan.

## Acceptance criteria

- [x] HTTPS/TLS validation and optional trusted CA bundle.
- [x] Explicit index pattern validation.
- [x] Bounded page size and response bytes.
- [x] Deterministic `search_after` pagination contract.
- [x] Wazuh 5.x WCS normalizer and synthetic Elasticsearch-hit fixture.
- [x] Security Onion 3 Zeek and Suricata Elasticsearch-hit adapters using documented field mappings.
- [x] Cross-source correlation test joining one Wazuh 5.x WCS event with Security Onion Zeek and Suricata records using shared source IP and a bounded time window.
- [x] Read-only method surface with no mutation endpoints.
- [x] Unit tests using mocked HTTP; no real source endpoint contacted.
- [ ] Validate Wazuh 5.x index/data-stream permissions and field mappings against a disposable lab.
- [ ] Validate Security Onion event-index permissions and mappings against a disposable lab.
- [ ] Prove replay, overlap-window handling and checkpoint recovery end to end.

**Release statement:** this increment provides a reusable read-only transport, not a live connector. The source hostnames, index patterns, identity permissions, exact platform versions, and sanitized field samples must be confirmed before source-specific ingestion can be enabled.
