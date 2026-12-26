# SEC-05 Threat Model

## Assets
- Scenario scope and authorization metadata.
- Synthetic event records and identifiers.
- Detection rule definitions and assertion results.

## Threats and controls

| Threat | Control |
|---|---|
| Scenario requests production or arbitrary scope | Require exact synthetic-lab scope and execution mode |
| Embedded commands or payloads | Recursively reject command, shell, script, payload, executable and URL keys |
| Unbounded event types | Enforce an enumerated event-type allowlist |
| Duplicate or ambiguous evidence | Require unique event IDs and timezone-aware timestamps |
| Rule tampering | Validate identifiers, event types and threshold values |
| False confidence | Report expected-vs-actual assertions; do not infer production coverage |
| Accidental response execution | No subprocess, network or response API exists |

## Security invariants
1. The engine generates and evaluates data only; it never runs tools or payloads.
2. Scenario scope must be disposable_synthetic_lab.
3. Execution mode must be synthetic_event_generation.
4. Unknown event types and executable fields fail closed.
5. Assertions are evidence of test behavior only, not proof of real-world detection efficacy.

## Responsible operation
Keep all examples synthetic. Do not add live targets, credentials, real user data, command strings or production telemetry. Any future tool-based red-team emulation must be designed and approved as a separate capability with isolation and authorization controls.
