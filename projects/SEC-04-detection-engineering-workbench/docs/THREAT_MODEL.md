# SEC-04 Threat Model

## Assets
- Rule integrity and provenance.
- Synthetic or explicitly authorized event data.
- Reproducible replay output and analyst review notes.

## Trust boundaries and threats

| Threat | Example | Control |
|---|---|---|
| Malformed rule input | Invalid YAML or missing fields | Safe parser and schema validation |
| Parser abuse | YAML object constructors or tagged payloads | yaml.safe_load; no arbitrary object construction |
| Expression injection | Python or shell text inside condition | Strict boolean grammar; no eval |
| Unsafe matching | Catastrophic regular expressions | Regex modifier unsupported |
| False-positive overreach | One match treated as confirmed compromise | Report identifies match as evidence, not verdict |
| Unauthorized telemetry | Sensitive production logs committed | Synthetic data by default; data minimization guidance |
| Scope expansion | Rule replay triggers response action | Offline evaluator; actions_executed=false |

## Security invariants
1. A rule is data, never executable code.
2. Unsupported syntax fails closed.
3. No network connection, shell invocation or response API is present.
4. Every result includes a stable event index and event identifier.
5. Human review remains necessary before operational use.

## Operational boundary
Use synthetic records or explicitly authorized, minimized exports. Do not commit real credentials, customer data, production telemetry or personal information. The project is an offline reference prototype and has not been validated against a production SIEM.
