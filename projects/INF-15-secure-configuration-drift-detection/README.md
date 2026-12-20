# INF-15 · Secure Configuration & Drift Detection

**Status:** Runnable Python reference prototype · synthetic configuration fixtures · automated tests

Compares declared system configuration against a versioned baseline and reports missing, mismatched and unexpected settings. Supports simple equality checks and required-key controls.

```bash
python -m unittest discover -s projects/INF-15-secure-configuration-drift-detection/tests -v
python projects/INF-15-secure-configuration-drift-detection/src/drift.py projects/INF-15-secure-configuration-drift-detection/examples/configuration.json
```

This is an offline JSON comparison tool. It does not scan hosts, apply remediation, interpret CIS benchmarks, validate operating-system internals or establish compliance certification. Baselines are illustrative and require asset-specific security review.
