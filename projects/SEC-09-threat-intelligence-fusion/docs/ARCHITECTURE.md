# SEC-09 Architecture — Threat Intelligence Fusion

## High-level design

SEC-09 ingests a local JSON bundle of indicators and observables. It validates indicator provenance, type, value, confidence and time bounds; removes revoked or expired records; normalizes and deduplicates active indicators; then enriches matching observables.

~~~mermaid
flowchart LR
  A[Local indicator records] --> B[Schema and provenance validation]
  B --> C[Value normalization]
  C --> D[Revocation and expiry filter]
  D --> E[Deduplication and source fusion]
  F[Local observables] --> G[Observable normalization]
  E --> H[Exact typed matching]
  G --> H
  H --> I[Enrichment report with provenance]
  I --> J[Analyst validation]
~~~

## Indicator data model

| Field | Contract |
|---|---|
| indicator_id | Unique stable identifier |
| type | ipv4, ipv6, ip, domain or sha256 |
| value | Canonicalized observable value |
| source | Required source provenance |
| confidence | Integer 0–100; not a probability |
| created / expires | ISO-8601 timezone-aware validity |
| revoked | Optional revocation flag |
| labels | Optional list of string labels |

IP aliases are canonicalized to IPv4 or IPv6 during matching. Domain names are normalized to IDNA ASCII and lowercase. SHA-256 values are normalized to lowercase hexadecimal.

## Limitations

This is a local JSON fusion prototype, not a STIX/TAXII client, MISP/OpenCTI connector, feed reputation service or automated blocklist. Confidence values are carried through as source-supplied metadata, not calibrated probabilities. No live feed connection or response integration is included.
