# SEC-04 — Detection Engineering Workbench

> Defensive detection engineering · ATT&CK-aware rule catalogue · Offline replay · Synthetic event data

SEC-04 provides a safe, deterministic workbench for validating a deliberately constrained Sigma-inspired rule subset, linting ATT&CK metadata, measuring technique coverage and replaying rules against synthetic or explicitly authorized event records.

**Status:** tested reference prototype. It is not the official Sigma CLI, not a full Sigma backend, and not connected to a live SIEM. The catalogue explicitly reports that full Sigma and pySigma backend conformance are not yet established.

## Competitive engineering direction

The design borrows proven patterns from [SigmaHQ](https://github.com/SigmaHQ/sigma): portable rule metadata, ATT&CK tags, false-positive notes, references and reusable rule packs. The optional [pySigma](https://github.com/SigmaHQ/pySigma) extra provides an official parser and generic test backend; pySigma is an LGPL-2.1-only dependency and is not vendored. It does not copy upstream rules or imply compatibility beyond the documented supported subset. See the [portfolio competitive benchmark](../../../docs/CYBERSECURITY_COMPETITIVE_BENCHMARK_2026.md).

## Capabilities and evidence

| Capability | Current implementation |
|---|---|
| Rule parsing | YAML safe parsing and strict required-field checks |
| Rule identity | UUID validation and duplicate-ID rejection across the catalogue |
| Detection logic | Fixed boolean grammar; AND, OR, NOT and parentheses |
| Field operators | Exact, contains, startswith, endswith and all |
| ATT&CK mapping | Validated `attack.t####` tags and technique coverage report |
| Rule quality | Required description, author, date, logsource, references and false-positive notes |
| Replay | Deterministic event-level matching against JSON fixtures |
| Safety | No eval, shell, regex execution, network access or response actions |

## Quick start

Requires Python 3.11+.

~~~bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev,sigma]"
sec04-workbench --rule rules/failed-network-logon.yml --events data/events.json --output artifacts/replay.json
sec04-catalog --rules-dir rules --output artifacts/catalogue.json
pytest -q
~~~

On Windows PowerShell, activate with `.venv\\Scripts\\Activate.ps1`.

## Rule catalogue

The starter pack includes three defensive rules:

- Failed network logon from a reserved documentation IP range — ATT&CK T1110.
- PowerShell encoded-command process creation — ATT&CK T1059.001.
- Windows service installation referencing a user-writable path — ATT&CK T1543.003.

The rule catalogue fails closed for invalid YAML, missing metadata, duplicate UUIDs, missing ATT&CK tags, invalid references and unsupported detection syntax. The generated report lists rule IDs, severity/status, technique coverage and explicit conformance boundaries.

## Replay semantics

The sample authentication rule detects an individual matching event. It does **not** perform burst aggregation or time-window correlation. The title and description are deliberately event-level to avoid overstating detection logic. Correlation and threshold logic will be implemented as a separate, explicitly tested capability.

The supplied fixtures use reserved documentation IP ranges and synthetic event identifiers. Positive and negative cases are included for each rule. Replay output retains event IDs and states that no actions or external connections were executed.

## Supported subset and limitations

- Required detection metadata: `id`, `title`, `description`, `author`, `date`, `status`, `logsource`, `detection`, `falsepositives`, `references`, `level`, and ATT&CK tags.
- Conditions support named selectors, parentheses, AND, OR and NOT.
- String modifiers: contains, startswith, endswith and all.
- Field lookup is case-insensitive.
- Unsupported constructs fail closed.

The curated rules now pass the official pySigma 2.5.0 parser and generic TextQueryTestBackend conversion in CI. This does not mean the local evaluator implements the full Sigma specification. Full local Sigma matcher compatibility, target-SIEM backend conversion, field mapping profiles and live SIEM execution are not included. Use the appropriate pinned pySigma backend and processing pipeline before deployment.

## Security and responsible use

The engine treats YAML as untrusted data and uses `yaml.safe_load`; it does not evaluate arbitrary Python, regex, shell commands or rule-provided code. Run only against synthetic or explicitly authorized records. Review matches and false-positive notes before operational decisions. This prototype cannot block, quarantine, isolate or remediate endpoints.

## Roadmap

1. Add official pySigma parser/backend conformance as an optional integration with pinned versions.
2. Add explicit event-time threshold/correlation rules with deterministic late-event and duplicate handling.
3. Add labelled validation corpora and report precision/recall only where ground truth exists.
4. Add ATT&CK data-source coverage and versioned technique catalogue.
5. Add read-only Wazuh/SIEM export adapters after exact lab versions are approved.


## Standards reference

- [Sigma rule repository](https://github.com/SigmaHQ/sigma)
- [pySigma getting started and validation](https://sigmahq-pysigma.readthedocs.io/en/latest/getting_started.html)
- [pySigma architecture: parser, pipeline, backend, matcher and validator](https://sigmahq-pysigma.readthedocs.io/en/stable/architecture.html)
