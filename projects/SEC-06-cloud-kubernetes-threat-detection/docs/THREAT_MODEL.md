# SEC-06 Threat Model

## Assets
- Audit-event integrity and provenance.
- Cloud and Kubernetes identity/resource context.
- Analyst decisions and remediation evidence.

## Threats and controls

| Threat | Control |
|---|---|
| Malformed or ambiguous events | Strict required-field, timestamp and unique-ID validation |
| Spoofed source format | Enumerated source labels |
| Sensitive telemetry leakage | Synthetic fixtures; do not commit raw production logs |
| False positives | Transparent conditions and review recommendations |
| Over-privileged response | No cloud or Kubernetes write client exists |
| Misleading maturity claims | Explicit offline-only prototype status |

## Security invariants
- No cluster credentials, cloud credentials or external network client.
- No configuration update, pod deletion, role change or isolation action.
- Findings include event identifiers and a review rationale.
- Rules are deterministic and interpretable.
- Contextual validation is mandatory before an operational decision.

## Responsible use
Use local synthetic or authorized minimized audit exports. Treat findings as indicators requiring contextual review, not as proof of compromise.
