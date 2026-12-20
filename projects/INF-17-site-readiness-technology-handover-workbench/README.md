# INF-17 · Site Readiness & Technology Handover Workbench

**Status:** Runnable Python reference prototype · synthetic site/BOQ data · automated tests

Validates site readiness evidence and reconciles planned bill-of-quantity (BOQ) line items to declared installed assets. Checks unique IDs, required readiness gates, quantity variances and unmatched planned/installed records.

```bash
python -m unittest discover -s projects/INF-17-site-readiness-technology-handover-workbench/tests -v
python projects/INF-17-site-readiness-technology-handover-workbench/src/handover.py projects/INF-17-site-readiness-technology-handover-workbench/examples/site_handover.json
```

This is an offline handover evidence validator. It does not connect to ERP, procurement, inventory, field systems or network management tools. Example data is synthetic; it does not represent actual site acceptance or completed deployment.
