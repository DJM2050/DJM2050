# INF-06 — Cloud Workload Placement & FinOps Analyzer

**Status:** Runnable reference prototype · Python 3.10+ · Standard library

Ranks candidate cloud placements using declared region availability, required capabilities, monthly cost, latency score and data-residency constraints. Produces a transparent weighted score and cost comparison.

## Run
```bash
python -m unittest discover -s projects/INF-06-cloud-workload-placement-finops-analyzer/tests -v
python projects/INF-06-cloud-workload-placement-finops-analyzer/src/placement_finops.py projects/INF-06-cloud-workload-placement-finops-analyzer/examples/workloads.json
```

## Limits
Costs and latency scores are illustrative inputs, not live provider prices or measured latency. No cloud API, billing export, placement or provisioning integration is included.
