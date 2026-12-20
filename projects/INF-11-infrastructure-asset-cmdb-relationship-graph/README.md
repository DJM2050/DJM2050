# INF-11 · Infrastructure Asset & CMDB Relationship Graph

**Status:** Runnable Python reference prototype · synthetic CMDB · automated tests

## Purpose
Model configuration items (CIs) and directed dependency relationships. Validate identifiers and references, detect dependency cycles and identify services with no declared dependency path.

## Run
```bash
python -m unittest discover -s projects/INF-11-infrastructure-asset-cmdb-relationship-graph/tests -v
python projects/INF-11-infrastructure-asset-cmdb-relationship-graph/src/cmdb_graph.py projects/INF-11-infrastructure-asset-cmdb-relationship-graph/examples/cmdb.json
```

## Model
Each CI has an ID, name, type and owner. Relationships are directed from a dependent CI to the CI it depends on. The graph is intentionally vendor-neutral.

## Limitations
This is an offline data-quality prototype, not a live CMDB, discovery agent, service-mapping product or authoritative asset register. It does not connect to ServiceNow, Jira Service Management, cloud APIs or network devices.
