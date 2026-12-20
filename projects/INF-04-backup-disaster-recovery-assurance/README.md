# INF-04 — Backup & Disaster Recovery Assurance Lab

**Status:** Runnable reference prototype · **Runtime:** Python 3.10+ · Standard library

## Purpose
Assess a synthetic backup inventory against workload recovery objectives. The evaluator checks whether backup age and restore-test evidence meet configured RPO and RTO targets, then produces a workload-level assurance report.

## Run
```bash
python -m unittest discover -s projects/INF-04-backup-disaster-recovery-assurance/tests -v
python projects/INF-04-backup-disaster-recovery-assurance/src/dr_assurance.py projects/INF-04-backup-disaster-recovery-assurance/examples/recovery_plan.json
```

## Scope and limits
This evaluates declared metadata only. It does not connect to backup products, verify backup contents, execute restores, measure actual recovery time or certify a disaster recovery site. A recorded restore test is treated as supplied evidence, not independently verified evidence. Sample records are synthetic.
