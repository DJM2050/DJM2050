# INF-09 · Network Configuration Automation Validator

**Status:** Runnable Python reference prototype · synthetic fixtures · automated tests

## Purpose
Validate a proposed network automation change before an operator considers execution. The prototype checks inventory integrity and a constrained task plan, including change approval, target references, task allowlists and explicit approval gates.

## Run
```bash
python -m unittest discover -s projects/INF-09-network-configuration-automation-validator/tests -v
python projects/INF-09-network-configuration-automation-validator/src/automation_validator.py projects/INF-09-network-configuration-automation-validator/examples/change_plan.json
```

## Safety boundary
This is a pre-flight metadata validator. It does not parse arbitrary Ansible YAML, invoke Ansible, connect to network devices, retrieve secrets, or apply configurations. The JSON plan is a deliberately narrow, auditable contract. Production use would require signed change records, identity integration, secret management, device-specific validation, staged rollout, rollback and independent approval.

## Evidence
Synthetic example; standard-library implementation; six unit-test scenarios. No live network integration or production deployment is claimed.
