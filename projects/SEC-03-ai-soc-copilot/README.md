# SEC-03 — AI SOC Copilot

> **Personal engineering portfolio · Defensive security research and reference implementation**

A local-first, evidence-grounded SOC investigation assistant prototype. It validates incident evidence, produces traceable triage reports and recommends analyst follow-up without executing response actions.

**Status:** v0.1 prototype. CI workflow: `.github/workflows/sec03-ai-soc-copilot.yml`. Synthetic JSON only. No LLM inference, live SIEM/EDR connector or automated response is implemented.

## Capabilities

| Capability | v0.1 evidence |
|---|---|
| Incident intake | Validated JSON contract; unique evidence IDs and timezone-aware timestamps |
| Evidence-grounded assessment | Stable evidence references, source/entity inventory and observed time window |
| Triage prioritization | Transparent heuristic score and explicit non-probability disclaimer |
| Analyst guidance | Context-aware investigation recommendations |
| Response governance | Recommend-only mode; execution disabled; human approval required |
| Local operation | Python standard library runtime; no external API or credentials |

## Architecture

![SEC-03 solution architecture](docs/architecture.svg)\n\nSee [high-level and low-level architecture](docs/ARCHITECTURE.md) and [threat model](docs/THREAT_MODEL.md).

`Incident JSON → Validation → Evidence normalization → Deterministic triage → Cited report + recommendations → Human analyst`

## Quick start

Requires Python 3.11+.

```bash
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows PowerShell
.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python -m sec03_copilot.cli --input data/sample-incident.json
python -m unittest discover -s tests -v
```

Or install the package and run `sec03-copilot --input data/sample-incident.json`.

## Example output

The sample scenario contains three synthetic records from identity and network telemetry. The engine assigns a **high** triage priority, identifies the affected test identity and host, cites all three evidence IDs and suggests investigation steps. The score is a heuristic, not a probability or confirmed compromise verdict.

## Security boundaries

- Imported event content is untrusted data, never executable instruction.
- The v0.1 engine does not call an LLM, execute shell commands or access external services.
- Recommendations are not actions. Response execution is disabled by design.
- Human approval is mandatory for any future high-impact response integration.
- Do not commit production logs, credentials or personal data.
- Synthetic test coverage is not production assurance.

## Roadmap

1. Add versioned source adapters and Sigma/ATT&CK metadata.
2. Add local LLM inference behind a provider-neutral interface, with citation validation and prompt-injection tests.
3. Add read-only Wazuh/SIEM connector behind explicit configuration and least-privilege credentials.
4. Add analyst feedback, evaluation datasets and calibration metrics.
5. Add approval workflow integration; keep execution outside the model boundary.

## Upstream ecosystem

This original project is designed to interoperate in later increments with defensive ecosystems such as [Wazuh](https://github.com/wazuh/wazuh), [Sigma](https://github.com/SigmaHQ/sigma), [TheHive](https://github.com/TheHive-Project/TheHive) and [OpenCTI](https://github.com/OpenCTI-Platform/opencti). No upstream integration is claimed in v0.1.

## Responsible use

For defensive investigation and education using synthetic or explicitly authorized data. See [SEC-03 threat model](docs/THREAT_MODEL.md).
