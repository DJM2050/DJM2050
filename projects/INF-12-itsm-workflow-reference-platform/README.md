# INF-12 · ITSM Workflow Reference Platform

**Status:** Runnable Python reference prototype · synthetic tickets · automated tests

## Purpose
Demonstrate controlled lifecycle transitions for incident, change and service-request records. The model enforces allowed state transitions, role-based transition permissions, required fields and an append-only event history.

## Run
```bash
python -m unittest discover -s projects/INF-12-itsm-workflow-reference-platform/tests -v
python projects/INF-12-itsm-workflow-reference-platform/src/itsm.py projects/INF-12-itsm-workflow-reference-platform/examples/ticket.json
```

## Workflow
New → Assigned → In Progress → Resolved → Closed. Rejected transitions are denied. The sample includes a priority and target response/resolution durations as metadata; this prototype does not run a wall-clock SLA timer.

## Limitations
No web UI, database persistence, email/notification, identity provider, ITIL process certification, service desk integration or production SLA engine is included. Audit events are in-memory output for the current execution.
