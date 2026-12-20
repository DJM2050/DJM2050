# INF-05 — Hybrid Cloud Landing Zone Validator

**Status:** Runnable policy-validation prototype · **Runtime:** Python 3.10+ · Standard library

## Purpose
Validate a vendor-neutral hybrid-cloud landing-zone description against baseline governance controls: ownership, environment classification, identity controls, audit logging, network segmentation, encryption, backup and cost ownership.

## Run
```bash
python -m unittest discover -s projects/INF-05-hybrid-cloud-landing-zone-validator/tests -v
python projects/INF-05-hybrid-cloud-landing-zone-validator/src/landing_zone.py projects/INF-05-hybrid-cloud-landing-zone-validator/examples/landing_zone.json
```

## Scope
The validator evaluates declared configuration metadata. It does not connect to AWS, Azure, OCI or private cloud APIs and does not enforce policies in a tenant. Example configuration is synthetic. Provider-specific implementation and security review remain separate activities.
