# SEC-01 Threat Model

## Scope

SEC-01 is a local defensive analytics prototype. It processes synthetic security events and emits explainable findings and correlated incident records. It does not connect to production systems or perform containment.

## Assets

- Integrity and provenance of security events.
- Identity and asset references in normalized records.
- Detection-rule configuration.
- Incident and evidence records.
- Local runtime and dependencies.

## Trust boundaries

1. **Input boundary:** JSONL files are untrusted input. Parsing and schema validation occur before detection.
2. **Detection boundary:** Rules are deterministic and have no network or shell execution capability.
3. **Evidence boundary:** Ledger records are hash chained. This detects accidental or deliberate modification within the local file but does not prevent deletion, truncation or replacement of the entire ledger.
4. **Operator boundary:** The CLI writes only to the explicitly configured local ledger path.
5. **Future integration boundary:** Any live adapter must authenticate its source, validate timestamps and preserve source metadata before data enters the event pipeline.

## Threats and mitigations

| Threat | Prototype mitigation | Remaining limitation |
|---|---|---|
| Malformed event input | Required-field and timezone validation | No schema registry or size limits yet |
| Event spoofing | Source field retained for provenance | Source authenticity is not verified |
| Detection evasion | Multiple behavioral rules and evidence IDs | Rules are illustrative and can be bypassed |
| False-positive alerting | Explicit rule rationale | No baseline learning or production tuning |
| Evidence modification | SHA-256 hash chain and verification | No signatures, trusted timestamps or remote WORM storage |
| Ledger append after tampering | Verify-before-append | Whole-file deletion/replacement is not prevented |
| Malicious rule change | Rules are code-reviewed source | No signed rule bundle or runtime policy yet |
| Unauthorized response | No response executor exists | Future response integrations require separate authorization design |

## Security requirements for future increments

- Enforce bounded input size, schema versioning and strict field types.
- Authenticate telemetry sources and protect transport.
- Use UTC timestamps and preserve original source timestamps.
- Sign evidence bundles with independently trusted keys.
- Store production evidence in access-controlled, append-only remote storage.
- Separate detection, recommendation, authorization and execution.
- Require human approval for high-impact or irreversible actions.
- Add adversarial testing, rule regression tests and drift monitoring.
