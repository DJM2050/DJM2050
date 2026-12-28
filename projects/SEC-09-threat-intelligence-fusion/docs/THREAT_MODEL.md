# SEC-09 Threat Model

## Assets
- Indicator values, source provenance and validity windows.
- Observable identity and enrichment results.
- Analyst decisions and downstream risk assessments.

## Threats and controls

| Threat | Control |
|---|---|
| Malformed indicator values | Strict IP/domain/hash normalization |
| Stale intelligence | Explicit as_of time and expiry filtering |
| Revoked indicators remain active | Revocation excludes an indicator from the active set |
| Duplicate indicators distort counts | Group by canonical type and value while preserving source IDs |
| Untrusted feed provenance | Required source field and provenance in output |
| Confidence misinterpretation | Preserve integer confidence with no probability claim |
| Automatic blocking based on a match | No blocking or response capability exists |

## Security invariants
1. The engine makes no external feed requests.
2. Expired, not-yet-valid and revoked indicators are excluded.
3. Source references are preserved across deduplication.
4. Matching does not equal confirmed compromise.
5. No automated blocking or response is performed.

## Responsible use
Use synthetic or licensed/authorized indicator datasets. Review source quality, collection time, expiration and false-positive risk before using intelligence operationally. Do not publish private infrastructure indicators.


## STIX import threat boundary

- Treat incoming bundles and patterns as untrusted data.
- Parse only the explicit single-observable pattern grammar; never evaluate STIX expressions.
- Validate bundle/object IDs, timestamps, confidence, revocation and external-reference structure.
- Do not fetch URLs or TAXII endpoints from `external_references`.
- Preserve source identity and source object IDs.
- Reject unsupported patterns rather than partially importing them.
- Missing confidence is assigned zero; missing `valid_until` means no expiry under STIX 2.1.
