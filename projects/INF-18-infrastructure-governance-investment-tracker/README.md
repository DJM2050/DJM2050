# INF-18 · Infrastructure Governance & Investment Tracker

**Status:** Runnable Python reference prototype · synthetic portfolio records · automated tests

Evaluates infrastructure investment proposals for ownership, architecture/security review gates, lifecycle risk, CAPEX/OPEX classification and approval traceability. Produces a transparent readiness decision and exception list.

```bash
python -m unittest discover -s projects/INF-18-infrastructure-governance-investment-tracker/tests -v
python projects/INF-18-infrastructure-governance-investment-tracker/src/governance.py projects/INF-18-infrastructure-governance-investment-tracker/examples/investments.json
```

This is a portfolio metadata assessment, not a financial system, procurement workflow, budget authorization or substitute for delegated financial authority. Amounts and proposals are synthetic. A READY result means only that declared metadata gates are satisfied.
