# INF-03 — Virtualization Capacity Simulator

**Status:** Runnable reference prototype · **Runtime:** Python 3.10+ · Standard library

## Purpose
Simulate placement of virtual machine workloads onto a small set of hypervisor hosts using CPU and memory constraints. The planner uses deterministic best-fit placement and reports per-host allocation and unplaced workloads.

## Run
```bash
python -m unittest discover -s projects/INF-03-virtualization-capacity-simulator/tests -v
python projects/INF-03-virtualization-capacity-simulator/src/placement.py projects/INF-03-virtualization-capacity-simulator/examples/cluster.json
```

## Assumptions and limits
This is a simplified bin-packing simulation using vCPU and memory reservations. It does not model NUMA, CPU ready time, HA admission control, storage IOPS, live migration, licensing, hypervisor APIs or vendor-specific scheduling. Example data is synthetic.

## Evidence
Unit tests cover deterministic placement, resource constraints, unplaced workloads and invalid input. This prototype does not demonstrate a production hypervisor deployment.
