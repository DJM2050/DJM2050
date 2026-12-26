# SEC-03 — AI SOC Copilot

> **Personal engineering portfolio · Defensive security research and reference implementation**

A local-first, evidence-grounded SOC investigation assistant prototype. It validates incident evidence, produces traceable triage reports and recommends analyst follow-up without executing response actions.

**Status:** v0.2 reference prototype. The deterministic engine remains the default. An optional Ollama-compatible adapter accepts only loopback HTTP endpoints and validates structured model drafts against incident evidence IDs. A local model runtime must be installed and started by the operator. No hosted inference, live SIEM/EDR connector or automated response is implemented.

## Capabilities

| Capability | v0.1 evidence |
|---|---|
| Incident intake | Validated JSON contract; unique evidence IDs and timezone-aware timestamps |
| Evidence-grounded assessment | Stable evidence references, source/entity inventory and observed time window |
| Triage prioritization | Transparent heuristic score and explicit non-probability disclaimer |
| Analyst guidance | Context-aware investigation recommendations |
| Response governance | Recommend-only mode; execution disabled; human approval required |
| Local operation | Python standard library runtime; no external API or credentials |
| Optional local-model assist | Loopback-only HTTP adapter; structured output and evidence citation validation |
| Injection and authority controls | Untrusted-event prompt framing; model cannot invoke tools or enable response |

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
pytest -q
```

Or install the package and run `sec03-copilot --input data/sample-incident.json`.

### Optional local model assist

The optional drafting command uses an Ollama-compatible local model endpoint and requires a model already installed locally. It rejects non-loopback endpoints and validates every evidence citation before returning an analyst draft:

~~~bash
sec03-copilot-assist --input data/sample-incident.json --model YOUR_LOCAL_MODEL
~~~

No LLM inference is performed by the standard CI workflow. Model-generated text remains untrusted and citation validation confirms reference integrity, not semantic truth.

## Example output

The sample scenario contains three synthetic records from identity and network telemetry. The engine assigns a **high** triage priority, identifies the affected test identity and host, cites all three evidence IDs and suggests investigation steps. The score is a heuristic, not a probability or confirmed compromise verdict.

## Security boundaries

- Imported event content is untrusted data, never executable instruction.
- The deterministic engine does not call an LLM, execute shell commands or access external services.
- The optional adapter can call only a configured loopback endpoint; it cannot reach hosted model APIs.
- Model output is parsed as a strict JSON schema and every evidence ID must exist in the validated incident.
- The adapter has no tool interface; model output cannot authorize endpoint isolation, identity changes or any response action.
- Recommendations are not actions. Response execution is disabled by design.
- Human approval is mandatory for any future high-impact response integration.
- Do not commit production logs, credentials or personal data.
- Synthetic test coverage is not production assurance.

## Roadmap

1. Add versioned source adapters and Sigma/ATT&CK metadata.
2. Add read-only Wazuh/SIEM connector behind explicit configuration and least-privilege credentials.
3. Add analyst feedback, evaluation datasets and calibration metrics.
4. Add approval workflow integration; keep execution outside the model boundary.

## Upstream ecosystem

This original project is designed to interoperate in later increments with defensive ecosystems such as [Wazuh](https://github.com/wazuh/wazuh), [Sigma](https://github.com/SigmaHQ/sigma), [TheHive](https://github.com/TheHive-Project/TheHive) and [OpenCTI](https://github.com/OpenCTI-Platform/opencti). No upstream integration is claimed in v0.1.

## Responsible use

For defensive investigation and education using synthetic or explicitly authorized data. See [SEC-03 threat model](docs/THREAT_MODEL.md).
