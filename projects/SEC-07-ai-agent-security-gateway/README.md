# SEC-07 — AI Agent Security Gateway

> AI security · Tool authorization · Prompt-injection evaluation · Human approval

SEC-07 provides a policy-first authorization layer for model-originated tool proposals. It checks principal identity, registered tool names, argument schemas and risk tiers. It identifies common prompt-injection markers in untrusted context but never treats retrieved text as instructions or as a source of permission.

**Status:** v0.1 reference prototype. It does not execute tools or act as a production MCP gateway.

![SEC-07 architecture](docs/architecture.svg)

## Capabilities

| Capability | v0.1 evidence |
|---|---|
| Principal allowlist | analyst and security_automation |
| Tool allowlist | Explicit read, write and high-impact catalogs |
| Argument validation | Required/optional fields, type checks and length limits |
| Risk-based decisions | Read-only allow, human approval, deny-and-escalate |
| Prompt injection | Untrusted content marker evaluation |
| Execution boundary | tool_invoked=false and execution_enabled=false |

## Quick start

Requires Python 3.11+.

~~~bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
sec07-gateway --request data/sample-requests.json --output artifacts/decision.json
pytest -q
~~~

Note: the sample file contains an array of requests. The CLI accepts one request object; select one object into a standalone JSON file before running it.

## Architecture and security

See [HLD/LLD architecture](docs/ARCHITECTURE.md) and [threat model](docs/THREAT_MODEL.md). Model output, retrieved documents and user-provided context are untrusted. All permissions come from the static policy catalog.

## Limitations

Prompt-injection marker scanning is a small evaluation aid, not a complete classifier or substitute for robust isolation. The project does not implement verified identity, a credential vault, MCP transport, approval signatures, audit database or actual tool execution. The external host must independently enforce the decision.

## Responsible use

Use synthetic requests and test identities. Do not put credentials, production incident data or actual endpoint identifiers in public examples.
