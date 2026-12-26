# SEC-07 Architecture — AI Agent Security Gateway

## High-level design

SEC-07 inserts a policy decision point between a model/agent proposal and any tool adapter. The prototype validates principal identity, tool allowlist membership, argument shape and risk tier. It returns a decision record but never calls a tool.

~~~mermaid
flowchart LR
  A[Agent tool proposal] --> B[Untrusted request boundary]
  B --> C[Principal and tool allowlist]
  C --> D[Argument schema validation]
  D --> E[Risk tier policy]
  E --> F{Decision}
  F -->|Read only| G[Permit decision record]
  F -->|Write| H[Human approval required]
  F -->|High impact| I[Deny and escalate]
  J[Untrusted context] --> K[Injection marker evaluation]
  K --> L[Warning metadata]
  L --> F
  G --> M[External host-controlled executor]
~~~

## Decision model

| Tool category | Example | Policy outcome |
|---|---|---|
| Read only | Knowledge-base search, incident read | Allow decision after schema validation |
| Controlled write | Draft case note | Human approval required |
| High impact | Endpoint isolation, identity disablement | Deny and escalate outside the agent execution boundary |
| Unknown tool | Arbitrary shell or unregistered plugin | Deny |
| Invalid arguments | Extra keys, missing fields or wrong types | Deny |

## Security contracts

- Principal identities must be explicitly allowlisted.
- Tool names must be registered in a static catalog.
- Arguments are validated against required/optional keys, types and length bounds.
- Model-visible context remains untrusted; prompt-injection markers are reported as evaluation metadata.
- Prompt-injection detection does not grant or revoke permissions by itself.
- Every response has execution_enabled=false and tool_invoked=false.

## Limitations

This reference prototype is a policy decision function, not an MCP proxy, runtime gateway, credential broker or production authorization service. A production deployment requires authenticated principal claims, cryptographic approval records, adapter isolation, audit persistence, replay protection and independent security testing.
