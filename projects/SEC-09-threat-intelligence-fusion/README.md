# SEC-09 — Threat Intelligence Fusion

> Threat intelligence · Indicator provenance · Expiry and revocation · Observable enrichment

SEC-09 normalizes local IP, domain and SHA-256 indicators; checks source provenance, confidence, creation and expiry; excludes revoked/stale records; groups duplicates while preserving source identifiers; and matches active indicators to supplied observables.

**Status:** v0.1 local prototype. No live feed, STIX/TAXII, MISP or OpenCTI integration.

![SEC-09 architecture](docs/architecture.svg)

## Capabilities

| Capability | v0.1 implementation |
|---|---|
| Indicator types | IPv4, IPv6, domain and SHA-256 |
| Provenance | Required source and stable indicator ID |
| Confidence | Source-supplied integer 0–100 |
| Lifecycle | Creation time, expiry and revocation filtering |
| Fusion | Canonicalization, grouping and source preservation |
| Enrichment | Exact typed match to local observables |
| Governance | No blocking, external feed call or response action |

## Quick start

Requires Python 3.11+.

~~~bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
sec09-ti-fusion --input data/intelligence.json --output artifacts/enrichment.json
pytest -q
~~~

## Architecture and security

See [HLD/LLD architecture](docs/ARCHITECTURE.md) and [threat model](docs/THREAT_MODEL.md). Results retain source indicator identifiers and confidence metadata. Expired and revoked indicators are filtered at the caller-supplied as_of timestamp.

## Limitations

This is not a calibrated reputation engine. Confidence is not a probability. Only a small set of indicator types is implemented; URL patterns, STIX pattern expressions, TAXII collections, feed licensing, scoring calibration and case management are outside v0.1.

## Responsible use

Use synthetic or licensed intelligence with clear provenance. Validate freshness, collection method, confidence and possible false positives before using a match in an investigation. Never automatically block an indicator based on this prototype's output.
