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


## SEC-03.2 local model adapter threats and controls

| Threat | Control | Residual risk |
|---|---|---|
| Remote endpoint exfiltration | Adapter permits loopback HTTP only; hosted endpoints are rejected | Local malware or a compromised local runtime remains in scope |
| Model invents evidence IDs | Every citation is checked against validated evidence identifiers | A valid citation may still be semantically misused |
| Model adds tool calls or authority | Strict output key allowlist; extra fields rejected; no tool interface exists | Downstream consumers must preserve the non-execution contract |
| Prompt injection in event summaries | Incident content is framed as untrusted data and marker strings are reported | Prompt wording and simple markers do not eliminate injection risk |
| Oversized or malformed model response | Response byte ceiling, JSON parsing and schema validation | Local model quality and resource exhaustion need runtime testing |
| Destructive recommendation | All recommendations are tagged approval-required and execution-disabled | Human reviewer must verify recommendations before operational use |

The adapter has no tool permissions and cannot invoke containment, disable identities, alter firewall rules or change cloud resources. A local provider call is still an external process boundary on the operator's machine and must be treated as untrusted.
