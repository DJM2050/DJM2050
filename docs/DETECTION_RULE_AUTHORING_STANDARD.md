# SEC-04 Detection Rule Authoring and Validation Standard

## Purpose

Define the minimum quality contract for original BARI detection rules. The contract borrows the portable metadata and ATT&CK taxonomy approach used by Sigma while keeping the local engine's supported subset explicit.

## Required metadata

Every rule in the curated SEC-04 pack must provide:

- Stable UUID `id`, descriptive `title` and actionable `description`.
- Named `author`, creation `date`, lifecycle `status` and severity `level`.
- Specific `logsource` (product, category or service).
- A supported `detection` block and boolean `condition`.
- One or more ATT&CK tags in the form `attack.t####` or `attack.t####.###`.
- `falsepositives` explaining legitimate causes and analyst checks.
- `references` pointing to authoritative technique or vendor documentation.

## Lifecycle

| Status | Meaning | Promotion criteria |
|---|---|---|
| experimental | Under active development | Basic parser and fixture tests |
| test | Candidate detection | Positive/negative tests and documented false positives |
| stable | Approved for a named data source and release | Representative data, owner review, versioned mappings and quality metrics |
| deprecated | Superseded or unsafe to recommend | Replacement rule and migration note |
| unsupported | Not executable in this workbench | Explicit reason and no replay |

A rule is not stable merely because its unit tests pass.

## Validation gates

1. Parse YAML using safe loading; reject malformed or unsupported constructs.
2. Enforce unique UUIDs and required metadata.
3. Validate ATT&CK tag syntax and build a technique-to-rule coverage index.
4. Require positive and negative fixtures for each rule.
5. Preserve event IDs in all match evidence.
6. Track labelled true-positive/false-positive/false-negative examples before calculating precision or recall.
7. Pin source schema and backend version before claiming a rule is deployable.
8. Keep response actions outside the detection engine.

## Coverage interpretation

Technique coverage means only that at least one curated rule references the technique. It does not establish data-source availability, detection efficacy, ATT&CK coverage completeness or protection against a technique. Future reporting must distinguish:

- rule metadata coverage;
- technique references;
- required data components;
- validated data-source coverage;
- replay success;
- measured detection quality on labelled data.

## Conformance boundary

The local replay engine remains a constrained Sigma-inspired subset. The optional pySigma 2.5.0 integration validates rule parsing and conversion through its generic TextQueryTestBackend in CI. This does not validate a target SIEM backend or establish full local evaluator compatibility. Pin any future backend and processing pipeline, test its generated queries against the actual data model, and preserve the offline default. pySigma is an optional LGPL-2.1-only dependency and is not vendored.
