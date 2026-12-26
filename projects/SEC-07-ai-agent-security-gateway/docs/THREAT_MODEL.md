# SEC-07 Threat Model

## Assets
- Tool permissions and principal identity.
- Approval workflow integrity.
- Sensitive incident, endpoint and identity data.
- Auditability of agent-originated requests.

## Threats and controls

| Threat | Control |
|---|---|
| Agent requests arbitrary tool | Static tool allowlist; default deny |
| Principal spoofing | Principal allowlist in prototype; production requires verified identity claims |
| Argument smuggling | Strict allowlisted keys, types and length limits |
| Prompt injection in retrieved content | Untrusted-content marker evaluation; content never changes the permission catalog |
| Excessive agency | High-impact tools are denied and escalated; no execution capability |
| Approval bypass | Approval is not accepted as a model-supplied boolean or token |
| Audit ambiguity | Structured decision output with policy version and reason |

## Security invariants
1. The gateway does not execute a requested tool.
2. Unknown principals and tools are denied.
3. High-impact response remains outside the agent execution boundary.
4. Retrieved text and model output are untrusted data.
5. A prompt-injection marker does not create permissions.
6. No credentials or external connector are included.

## Production hardening backlog
Verified identity federation, immutable audit records, per-tenant policy, cryptographic approval attestations, rate limits, replay protection, secret isolation and adversarial test corpus are not implemented in v0.1.
