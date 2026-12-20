FROM python:3.12-slim
WORKDIR /workspace
COPY projects/INF-12-itsm-workflow-reference-platform/src/itsm.py projects/INF-12-itsm-workflow-reference-platform/src/itsm.py
COPY projects/INF-16-infrastructure-operations-intelligence/src/correlate.py projects/INF-16-infrastructure-operations-intelligence/src/correlate.py
COPY projects/INF-18-infrastructure-governance-investment-tracker/src/governance.py projects/INF-18-infrastructure-governance-investment-tracker/src/governance.py
COPY labs/enterprise-infrastructure-operations-lab/ labs/enterprise-infrastructure-operations-lab/
CMD ["python", "labs/enterprise-infrastructure-operations-lab/src/operations_lab.py"]
