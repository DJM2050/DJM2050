# SEC-03 Threat Model

## Assets
- Incident evidence, analyst notes and investigation reports.
- Identity and asset references in security telemetry.
- Model/provider credentials if an optional inference adapter is added in a later increment.
- Integrity of response approval and audit boundaries.

## Trust boundaries
1. Incident JSON and imported telemetry are untrusted input.
2. The deterministic assessment engine transforms validated input into structured output.
3. Any future LLM provider is an untrusted probabilistic component; it must not define authorization or response policy.
4. External SIEM/EDR connectors are future integrations and are not present in this prototype.

## Principal threats and controls

| Threat | Control in this increment | Remaining limitation |
|---|---|---|
| Malformed or duplicate evidence | Required fields, unique evidence IDs, timezone-aware timestamps and severity allowlist | No schema registry or source signature validation |
| Prompt injection in event text | Event summaries are treated as data; deterministic core does not interpret instructions | No LLM is connected or prompt-injection evaluation performed |
| Unsupported conclusions | Every evidence item is cited by stable evidence ID; score is labeled heuristic | No calibrated model or analyst adjudication dataset |
| Unauthorized response | Recommendations only; execution is disabled in output contract | No external enforcement point exists yet |
| Sensitive data disclosure | Synthetic sample data; local file processing | No production data-loss prevention or secrets scanner in this prototype |
| Evidence tampering | Evidence references retained in report | No cryptographic signing or immutable remote storage |

## Security invariants
- No shell, network, SIEM, EDR or identity-management action is executed.
- No model output can grant permissions.
- All recommendations require human approval.
- A score is a triage heuristic, not a probability of compromise.
- Real security logs and credentials must not be committed to the repository.
