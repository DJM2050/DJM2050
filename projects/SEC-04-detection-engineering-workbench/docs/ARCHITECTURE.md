# SEC-04 Architecture — Detection Engineering Workbench

## High-level design

The workbench receives a human-authored YAML rule and a JSON array of normalized event records. It validates a deliberately constrained Sigma-style subset, compiles the boolean condition into an internal expression tree, replays records offline and emits evidence references for each match.

~~~mermaid
flowchart LR
  A[Rule author] --> B[YAML safe parser]
  B --> C[Schema and operator validation]
  C --> D[Boolean expression parser]
  E[Synthetic or authorized JSON events] --> F[Normalized field lookup]
  D --> G[Deterministic evaluator]
  F --> G
  G --> H[Matched event references]
  H --> I[JSON report]
  J[Human review] --> A
  K[CI tests] --> C
  K --> G
~~~

## Component responsibilities

| Component | Responsibility | Trust boundary |
|---|---|---|
| YAML parser | Safe parsing with PyYAML safe_load | Rule document is untrusted input |
| Schema validator | Required metadata, UUID, level, selection schema, supported operators | Unsupported constructs fail closed |
| Condition parser | Parse identifiers, parentheses, AND / OR / NOT | No Python eval or dynamic code |
| Matcher | Case-insensitive string comparison and scalar/list matching | No regex or shell execution |
| Replay engine | Evaluate normalized JSON records | Offline; no connector or write action |
| Report | Rule identity, event indexes, synthetic IDs, execution policy | Analyst validates alert meaning |

## Low-level contracts

- Rule input: YAML mapping with id, title, status, logsource, detection and level.
- Detection: one or more named field mappings plus a condition expression.
- Supported conditions: named selectors, parentheses, AND, OR and NOT.
- Supported modifiers: contains, startswith, endswith and all.
- Event input: array of JSON objects; field names are matched case-insensitively.
- Output: rule metadata, event count, matched record indexes/IDs and an immutable non-execution policy.

## Current limitations

This is not the official Sigma CLI, pySigma backend or a complete Sigma specification implementation. It does not implement time aggregation, correlation rules, pipelines, field mapping profiles, regular expressions, wildcards or every Sigma modifier. A match is a rule result on the supplied records, not proof of malicious activity.
