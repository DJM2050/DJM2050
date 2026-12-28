# SEC-09 — Threat Intelligence Fusion

> Threat intelligence · Indicator provenance · STIX 2.1 exchange · Expiry and revocation · Observable enrichment

SEC-09 normalizes local IP, domain, URL and SHA-256 indicators; checks source provenance, confidence, creation and expiry; excludes revoked/stale records; groups duplicates while preserving source identifiers; and matches active indicators to supplied observables.

**Status:** v0.2 offline prototype. Adds bounded STIX 2.1 Indicator Bundle import/export for a documented subset of exact single-observable patterns. No TAXII, MISP or OpenCTI API connection is configured.

![SEC-09 architecture](docs/architecture.svg)

## Capabilities

| Capability | Implementation |
|---|---|
| Indicator types | IPv4, IPv6, domain, HTTP(S) URL and SHA-256 |
| Provenance | Required source and stable indicator ID; STIX created_by_ref identity mapping |
| Confidence | Source-supplied integer 0–100; absent STIX confidence defaults to 0 |
| Lifecycle | Creation/valid-from time, expiry/valid-until and revocation filtering |
| Fusion | Canonicalization, grouping and source preservation |
| Enrichment | Exact typed match to local observables |
| STIX 2.1 | Offline Bundle import/export for exact IP, domain, URL and SHA-256 patterns |
| Governance | No TAXII/network access, pattern evaluation, blocking or response action |

## Quick start

Requires Python 3.11+.

~~~bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
sec09-ti-fusion --input data/intelligence.json --output artifacts/enrichment.json
sec09-stix-import --input data/stix_bundle.json --output artifacts/stix-indicators.json
sec09-stix-export --input artifacts/stix-indicators.json --output artifacts/stix-export.json
pytest -q
~~~

## Architecture and security

See [HLD/LLD architecture](docs/ARCHITECTURE.md) and [threat model](docs/THREAT_MODEL.md). Results retain source indicator IDs, source identity, confidence and external references. Expired and revoked indicators are filtered at the caller-supplied `as_of` timestamp.

## STIX interoperability boundary

The importer validates the Bundle and Indicator object IDs, STIX 2.1 version, timestamps, confidence, revocation and source references. It supports only a single exact observable pattern for IPv4, IPv6, domain-name, URL and SHA-256 file hashes. It rejects complex boolean patterns, other pattern languages and unsupported observable types rather than partially interpreting them. Non-indicator objects are skipped and reported; Identity objects are used to resolve `created_by_ref`.

An omitted `valid_until` is treated as no expiry, per STIX 2.1. Missing confidence is mapped to 0, not guessed. The importer does not evaluate patterns, follow external references, fetch TAXII collections or make network calls. This is not a complete STIX validator; use a full STIX 2.1 implementation and the target platform's compatibility checks before production exchange.

## Limitations

This is not a calibrated reputation engine. Confidence is not a probability. No TAXII collection, MISP/OpenCTI API integration, feed licensing workflow, confidence calibration or case management is implemented.

## Responsible use

Use synthetic or licensed intelligence with clear provenance. Validate freshness, collection method, confidence and possible false positives before using a match in an investigation. Never automatically block an indicator based on this prototype's output.


## Standards reference

- [OASIS STIX 2.1 specification](https://docs.oasis-open.org/cti/stix/v2.1/os/stix-v2.1-os.html)
- [OASIS STIX 2.1 Indicator object](https://docs.oasis-open.org/cti/stix/v2.1/os/stix-v2.1-os.html#_jo3k1o6lr9)
- [STIX 2.1 Bundle object](https://docs.oasis-open.org/cti/stix/v2.1/os/stix-v2.1-os.html#_gudod4xg2k)
