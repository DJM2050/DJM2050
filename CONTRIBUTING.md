# Contributing to the BARI Security Engineering Portfolio

Thank you for considering a contribution. The portfolio is a set of independently versioned defensive engineering prototypes and integration references. Contributions should improve correctness, interoperability, security, evidence quality or operator usability.

## Before opening a change

1. Review the project README, architecture, threat model and current limitations.
2. Check upstream project documentation and licensing before adding dependencies, copied rules, fixtures or code.
3. Keep changes within the existing project's scope. Propose new product scope separately.
4. Use synthetic or explicitly authorized data. Never commit credentials, customer telemetry, endpoint snapshots, private keys or production identifiers.

## Engineering requirements

- Python projects target Python 3.11+ unless the project says otherwise.
- Use type hints and clear, bounded interfaces for new Python modules.
- Parse untrusted structured data safely. Do not use eval, shell execution, dynamic code loading or unbounded regular expressions for detections.
- Keep network access, privileged actions and response capabilities out of offline prototypes.
- Preserve event identity, timestamps, source provenance and evidence references.
- Document supported upstream versions, field mappings and conformance limits.
- Add positive and negative fixtures for detection changes.
- Add tests for malformed input, duplicate IDs, authorization boundaries and failure paths where applicable.
- Update the README, HLD/LLD, threat model and roadmap when behavior or maturity changes.

## Local validation

Run the tests from the relevant project directory. For example:

~~~bash
cd projects/SEC-04-detection-engineering-workbench
python -m pip install -e ".[dev,sigma]"
pytest -q
sec04-catalog --rules-dir rules
sec04-sigma-conformance --rules-dir rules
~~~

~~~bash
cd projects/SEC-06-cloud-kubernetes-threat-detection
python -m pip install -e . pytest
pytest -q
~~~

~~~bash
cd projects/SEC-11-endpoint-threat-hunting-dfir
python -m pip install -e ".[dev]"
pytest -q
~~~

## Pull request checklist

- [ ] Scope and intended behavior are clear.
- [ ] Tests include positive, negative and malformed-input cases as applicable.
- [ ] No secrets, personal data or production telemetry are included.
- [ ] Security and failure modes are documented.
- [ ] Upstream versions and licences are checked.
- [ ] Documentation and maturity claims match the implementation.
- [ ] CI passes and evidence artifacts are reviewed.

## Contribution status

A pull request or passing CI run does not imply production readiness. Maintainer review is required before a capability is marked stable or operationally supported.
