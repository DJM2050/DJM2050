# SEC-11 Threat Model

## Scope

SEC-11 parses a user-supplied JSON endpoint snapshot and generates local triage findings and hashes. It does not query the host, contact remote systems or change endpoint state.

## Assets

- Snapshot content and host identifiers.
- Process, service, autorun and network evidence.
- Collector identity/version and collection timestamp.
- Snapshot digest, evidence hashes and analyst report.

## Trust boundaries and threats

| Boundary | Threat | Control |
|---|---|---|
| Snapshot ingestion | Malformed or adversarial JSON, duplicate IDs, invalid addresses | Strict schema checks, duplicate detection, IP/port validation |
| Evidence provenance | Fabricated collector or altered timestamps | Report collector metadata; explicitly state hashes do not authenticate source |
| Rule evaluation | Untrusted values causing code execution | Data-only evaluation; no eval, shell, regex, imports or dynamic plugins |
| Evidence integrity | Accidental or malicious record alteration after triage | SHA-256 per-record and canonical snapshot digest |
| Analyst interpretation | Heuristic finding treated as proof of compromise | Clear rationale, severity and mandatory human validation |
| Operational boundary | Tool accidentally performs collection or remediation | No host API, network client, subprocess or mutation code |

## Abuse cases

1. Attacker supplies oversized or malformed JSON. The current prototype validates shape but does not yet enforce an input byte ceiling; deploy behind a trusted file-size limit until this is added.
2. Attacker fabricates a snapshot and collector identity. The report must not imply authenticity; signed collector attestations are a future requirement.
3. Analyst treats an unsigned autorun or writable path as conclusive malware. Findings remain triage signals and require independent validation.
4. Sensitive host metadata is committed to a public repository. Only synthetic data belongs in fixtures; real endpoint snapshots must remain in approved secure storage.

## Security requirements

- Never execute commands from snapshot fields.
- Do not fetch remote URLs or pull remote artifacts.
- Do not collect data beyond the supplied file.
- Do not store credentials or raw customer/employee telemetry in the repository.
- Preserve stable record IDs and evidence hashes.
- Require explicit authorization before any future live collection adapter.
- Require a separate approval boundary for any future response integration.

## Residual risk

The prototype does not cryptographically authenticate the collector or endpoint, sign the report, enforce a file-size ceiling or provide immutable chain-of-custody storage. It is suitable for synthetic demonstrations and controlled local triage experiments, not forensic certification or production DFIR.
