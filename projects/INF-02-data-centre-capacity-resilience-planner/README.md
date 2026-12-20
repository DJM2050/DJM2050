# INF-02 — Data Centre Capacity & Resilience Planner

**Status:** Runnable reference prototype  
**Runtime:** Python 3.10+ · Standard library only

## Purpose

Calculate resource utilization and headroom for a simplified data-centre capacity model. The planner evaluates compute, memory, storage and power against configured thresholds and identifies resource pressure before a proposed workload is accepted.

## Run

```bash
python -m unittest discover -s projects/INF-02-data-centre-capacity-resilience-planner/tests -v
python projects/INF-02-data-centre-capacity-resilience-planner/src/capacity_planner.py examples/site_capacity.json
```

## Model and assumptions

The example is synthetic and uses aggregate capacity values. Compute is expressed as vCPU-equivalent units, memory/storage in GiB, and power in kW. It does not model rack-level electrical phases, cooling, failure domains, vendor-specific oversubscription, live hypervisor telemetry or facility certification.

## Decision logic

- **PASS:** all utilization values are below the warning threshold.
- **WARNING:** at least one resource is at or above the warning threshold but below the hard limit.
- **FAIL:** any resource exceeds its hard limit or the input is invalid.

## Evidence boundary

The planner is a capacity arithmetic prototype, not a data-centre design certification or production capacity-management system. The sample data is illustrative.
