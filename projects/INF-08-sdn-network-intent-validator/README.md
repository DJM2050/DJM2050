# INF-08 — SDN Network Intent Validator

**Status:** Runnable reference prototype · Python 3.10+ · Standard library

Validates a vendor-neutral SDN intent model for endpoint groups, segments, policy references and permitted communication flows. Detects duplicate identifiers, missing references and prohibited undeclared paths.

## Run
```bash
python -m unittest discover -s projects/INF-08-sdn-network-intent-validator/tests -v
python projects/INF-08-sdn-network-intent-validator/src/intent_validator.py projects/INF-08-sdn-network-intent-validator/examples/fabric_intent.json
```

## Limits
This is a policy-model validator only. It does not connect to an SDN controller, program switches, enforce ACLs or prove packet-level reachability. Sample intent is synthetic.
