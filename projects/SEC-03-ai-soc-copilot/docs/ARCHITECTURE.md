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

## High-level design (HLD)

| Layer | Responsibility | Trust boundary |
|---|---|---|
| Intake | Receive incident JSON and evidence records | All incoming fields are untrusted |
| Validation | Enforce required fields, uniqueness, timezone and severity constraints | Reject invalid records before analysis |
| Analysis | Compute transparent heuristic priority and investigation context | Deterministic code; no model authority |
| Evidence/report | Preserve stable evidence references and explain score limitations | Output must remain traceable to input |
| Analyst interface | Present findings and recommendations for review | Human analyst owns decisions |
| Response systems | Future external systems may carry out approved actions | Outside SEC-03; not implemented |

## Low-level design (LLD)

1. `load_incident(payload)` validates the envelope and each evidence record, rejects duplicate IDs and timezone-naive timestamps, then sorts records by event time.
2. `assess(incident)` calculates a capped severity-weighted heuristic, derives a priority band, inventories sources/entities and builds stable evidence references.
3. Recommendation rules inspect normalized event types and return investigation steps. Each recommendation is marked `approval_required=true` and `execution_enabled=false`.
4. `cli.main()` reads local JSON, invokes the engine and emits a JSON report. It does not make network calls or spawn subprocesses.
5. Tests validate the priority path, evidence references, duplicate rejection, timestamp validation and the non-executable response invariant.

## Interface contracts

- **Input:** one JSON incident object containing `incident_id`, `title`, `description` and a non-empty `evidence` array.
- **Output:** one JSON report containing priority, heuristic score/disclaimer, evidence references, entity/source inventories, recommendations and response policy.
- **Exit behavior:** invalid input raises a validation error; valid input emits a report. There is no automatic retry or external side effect.


## SEC-03.2 local model adapter

An optional Ollama-compatible adapter accepts a locally hosted model through HTTP on localhost or a loopback IP only. It uses a bounded timeout and response size, sends the incident as explicitly untrusted data, and requests a strict JSON draft. A provider protocol keeps model transport separate from the validation layer.

The output validator requires a summary, observations and recommendations with evidence ID arrays. Every reference must resolve to the validated intake set. Unknown citations, additional top-level fields and malformed content are rejected. The returned draft hard-codes human approval and non-execution flags. Citation validation guarantees reference integrity; it does not prove that the cited evidence semantically supports the model's wording.

The local endpoint is optional and not exercised by CI. No hosted endpoint, external model credential, tool adapter or response executor is implemented.
