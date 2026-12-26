# SEC-03 Architecture

## Logical flow

```mermaid
flowchart LR
  A[Incident JSON / synthetic telemetry] --> B[Input validation]
  B --> C[Evidence normalization]
  C --> D[Deterministic triage engine]
  D --> E[Evidence-linked report]
  D --> F[Analyst recommendations]
  E --> G[Human analyst]
  F --> G
  G --> H[External response process]
```

## Components
- **Input contract:** JSON incident envelope with unique evidence IDs, timezone-aware timestamps, source, event type, severity, entity and summary.
- **Validation:** rejects malformed timestamps, duplicate IDs and unsupported severity values.
- **Triage engine:** computes a transparent heuristic score and derives priority.
- **Evidence binder:** includes stable IDs, source, timestamp and summary for every referenced record.
- **Recommendation engine:** emits contextual next investigative steps, not commands.
- **CLI:** local JSON-in / JSON-out interface.

## Future adapter boundary
A later version may add a provider-neutral LLM interface for local inference first and optional hosted providers. The model may draft summaries and propose questions, but deterministic validators must enforce evidence citations, data handling, tool permissions and human approval. No model provider or live SIEM connector is implemented in v0.1.
