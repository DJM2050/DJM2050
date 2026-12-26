# SEC-05 — Purple-Team Validation Lab

> Defensive validation · Synthetic-only adversary scenarios · Detection assertions

SEC-05 provides a controlled, offline method to test whether declarative detections respond to synthetic event scenarios. It is designed to close the feedback loop between detection engineering and validation without running attack tools or contacting real systems.

**Status:** v0.1 prototype. This is not an Atomic Red Team or CALDERA execution wrapper.

![SEC-05 architecture](docs/architecture.svg)

## Capabilities

| Capability | v0.1 implementation |
|---|---|
| Lab boundary | Exact synthetic-only scope and execution mode |
| Scenario validation | Unique event IDs, technique identifier shape, event-type allowlist and timezone-aware timestamps |
| Detection rules | Declarative technique, event type and minimum-count conditions |
| Purple-team assertions | Expected detection true/false assertions by rule ID |
| Evidence | Matched synthetic event IDs and observed counts |
| Safety | No subprocess, shell, payload execution, network or target access |

## Quick start

Requires Python 3.11+.

~~~bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
sec05-purple-lab --scenario data/scenario.json --rules data/detection-rules.json --output artifacts/validation.json
pytest -q
~~~

## Expected sample result

The sample scenario contains four synthetic authentication-failure records associated with a test technique identifier, followed by one successful authentication record. The detection catalog expects the authentication-failure threshold to match and a separate privilege-change rule not to match. Both assertions should pass.

## Architecture and controls

See [HLD/LLD architecture](docs/ARCHITECTURE.md) and [threat model](docs/THREAT_MODEL.md). The implementation rejects non-synthetic scopes and executable/payload fields. It evaluates declared event records only.

## Limitations

This prototype does not execute Atomic Red Team tests, CALDERA operations, shell commands, malware, exploit code or cloud actions. It does not establish that an endpoint or SIEM would emit the same telemetry as the synthetic scenario. Detection quality must be validated separately in an authorized lab before operational use.

## Responsible use

Use synthetic scenarios only. Any future integration with executable adversary emulation must be isolated, disposable, explicitly authorized and reviewed as a separate project increment.
