# INF-16 · Infrastructure Operations Intelligence

**Status:** Runnable Python reference prototype · synthetic events · automated tests

Groups operational events by service and correlation key, applies a configurable time window and reports severity and affected-component summaries. Preserves event IDs in each correlation group for traceability.

```bash
python -m unittest discover -s projects/INF-16-infrastructure-operations-intelligence/tests -v
python projects/INF-16-infrastructure-operations-intelligence/src/correlate.py projects/INF-16-infrastructure-operations-intelligence/examples/events.json
```

This is deterministic batch correlation over local JSON records. It does not consume a live event bus, use machine learning, infer causal root cause, create tickets or execute remediation. Correlation is a triage aid, not a definitive diagnosis.
