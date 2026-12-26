# SEC-08 — Network Detection & Response

> Network defence · Zeek and Suricata-style event normalization · Offline correlation

SEC-08 normalizes local Zeek conn-style and Suricata EVE-style JSON records into a common event model. It identifies selected IDS alerts and batch-level source fan-out indicators, retaining event IDs for analyst review.

**Status:** v0.1 prototype. No packet capture, network interface, live sensor or automated response is implemented.

![SEC-08 architecture](docs/architecture.svg)

## Capabilities

| Capability | v0.1 evidence |
|---|---|
| Zeek-style adapter | Origin/responder address and port normalization |
| Suricata-style adapter | Source/destination and alert metadata normalization |
| Input validation | IP, port, event ID and timestamp validation |
| Detection | High-severity IDS alerts and distinct-destination fan-out |
| Traceability | Findings retain contributing source event IDs |
| Safety | No packet capture, socket or response action |

## Quick start

Requires Python 3.11+.

~~~bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
sec08-ndr --input data/events.json --output artifacts/ndr-report.json
pytest -q
~~~

## Architecture and security

See [HLD/LLD architecture](docs/ARCHITECTURE.md) and [threat model](docs/THREAT_MODEL.md). The engine is an offline batch processor. It does not connect to a network, sniff packets or run host commands.

## Limitations

The event fixtures are normalized examples, not a guarantee of compatibility with every Zeek or Suricata version. Correlation uses the supplied batch and a simple fan-out threshold; there is no rolling time window, streaming state, packet inspection, TLS analysis or production SIEM connector.

## Responsible use

Use synthetic or explicitly authorized telemetry. Review network context and event provenance before treating a finding as an incident.
