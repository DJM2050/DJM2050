# SEC-10 Threat Model

## Assets
- Validation result provenance and test identifiers.
- Technique catalog and coverage interpretation.
- Finding severity, lifecycle state and remediation evidence.

## Threats and controls

| Threat | Control |
|---|---|
| Inflated detection success | Derive pass rate from explicit expected/observed booleans |
| Missing technique tests | Report catalog entries with no test |
| False-positive/negative omission | Calculate the full confusion-matrix counts |
| Manipulated remediation dates | Require timezone-aware timestamps and valid lifecycle ordering |
| Severity SLA ambiguity | Publish the illustrative thresholds in architecture documentation |
| Metrics treated as production assurance | Embed a machine-readable production_assurance_claim=false policy |
| Sensitive operational data leakage | Synthetic sample data and local JSON interface |

## Security invariants
1. Every metric is derived from caller-supplied records.
2. Inputs have unique IDs and controlled types.
3. The report includes its as_of timestamp.
4. No response actions or external data retrieval occur.
5. The output cannot establish organization-wide control effectiveness.

## Responsible use
Use controlled, authorized datasets. Agree metric definitions, severity mapping, SLA targets and data ownership before comparing teams or reporting operational performance. Do not use synthetic examples as actual performance results.
