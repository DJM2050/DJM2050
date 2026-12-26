# SEC-08 Threat Model

## Assets
- Network telemetry provenance and event identifiers.
- Source/destination addresses and alert metadata.
- Analyst triage and evidence references.

## Threats and controls

| Threat | Control |
|---|---|
| Malformed address or port | Standard-library IP validation and strict port bounds |
| Timestamp manipulation | Require timezone-aware timestamps |
| Duplicate evidence | Unique event ID validation |
| Unsupported telemetry format | Explicit format allowlist |
| Misleading correlation | Bounded, disclosed batch-level rule logic |
| Unauthorized active response | No socket, packet capture or response client exists |
| Sensitive log disclosure | Synthetic fixtures and data minimization guidance |

## Security invariants
1. Input records are processed offline.
2. No packets are sent and no live traffic is captured.
3. Findings reference the source events that contributed to them.
4. Heuristic indicators are not confirmed malicious verdicts.
5. Any response decision remains with an authorized analyst.

## Responsible use
Use synthetic or authorized minimized logs. Avoid publishing IP addresses, user identifiers or network topology from real environments.
