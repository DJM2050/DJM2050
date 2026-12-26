# SEC-05 Architecture — Purple-Team Validation Lab

## High-level design

SEC-05 converts a scenario description into synthetic event records and checks those records against declarative detection thresholds. It does not execute adversary techniques, launch tools, connect to infrastructure or contact targets.

~~~mermaid
flowchart LR
  A[Scenario JSON] --> B[Scope and schema validation]
  B --> C[Synthetic event records]
  D[Declarative detection rules] --> E[Rule validation]
  C --> F[Offline evaluator]
  E --> F
  F --> G[Detection assertions]
  G --> H[Coverage report]
  H --> I[Analyst review]
  J[CI tests] --> B
  J --> F
~~~

## Low-level contracts

- Scenario scope is fixed to disposable_synthetic_lab.
- Execution mode is fixed to synthetic_event_generation.
- Event IDs must be unique; technique identifiers must follow the ATT&CK identifier shape.
- Event types are enumerated. Each event contains a timezone-aware timestamp and scalar attributes.
- Detection rules specify a technique identifier, event type and minimum event count.
- Assertions identify the expected detection outcome by rule ID.
- Output includes event IDs, match counts, assertion status and a non-execution policy.

## Boundaries

The v0.1 engine is a synthetic telemetry validation harness, not an Atomic Red Team or CALDERA runner. It does not issue commands or reproduce operating-system behavior. Future integration with executable emulation frameworks would require a separate isolated-lab architecture, explicit authorization and additional safety review.
