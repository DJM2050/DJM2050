# SEC-11 — Endpoint Threat Hunting & DFIR

> Read-only endpoint snapshot triage · Evidence provenance · Synthetic fixtures

SEC-11 adds a local-first endpoint investigation layer inspired by the query-pack and artifact-driven approaches of osquery and Velociraptor. It accepts a JSON snapshot supplied by an authorized operator and produces deterministic triage findings plus a SHA-256 evidence manifest.

**Status:** CI-tested offline prototype. It does not install an endpoint agent, query the local operating system, collect remotely, execute shell commands, scan files, or perform response actions.

## Architecture

~~~mermaid
flowchart LR
  A[Authorized endpoint snapshot] --> V[Schema and provenance validation]
  V --> H[Canonical snapshot hash]
  V --> R[Read-only triage rules]
  R --> F[Evidence-linked findings]
  H --> M[SHA-256 evidence manifest]
  F --> O[JSON analyst report]
  M --> O
~~~

## Current capabilities

| Capability | Implementation |
|---|---|
| Snapshot contract | Host, collector, process, service, autorun and network-connection records |
| Input validation | Required fields, stable record IDs, timezone-aware collection time, IP/port and SHA-256 validation |
| Endpoint triage | Web process spawning interpreter, process/service in writable temporary paths, unsigned autorun |
| Evidence integrity | Deterministic snapshot digest and per-record evidence hashes |
| Repeatability | Stable finding IDs and deterministic JSON output |
| Safety | Offline input only; no host queries, command execution, network action, file mutation or automated response |

## Quick start

Requires Python 3.11+ and pytest for tests.

~~~bash
python -m pip install -e ".[dev]"
sec11-triage data/endpoint_snapshot.json --output artifacts/triage-report.json
pytest -q
~~~

From repository root, run with the project as working directory:

~~~bash
cd projects/SEC-11-endpoint-threat-hunting-dfir
python -m pip install -e ".[dev]"
sec11-triage data/endpoint_snapshot.json --output artifacts/triage-report.json
~~~

## Integration strategy

- **osquery:** future adapter for authorized, read-only query result exports. SQL packs must be reviewed, platform-scoped and versioned.
- **Velociraptor:** future adapter for approved artifact collection exports. Artifact definitions, collection authorization and source provenance must be retained.
- **Wazuh:** future cross-reference through canonical host identity and event IDs; do not install duplicate agents without an endpoint-overlap and performance review.
- **SEC-01/02/03/09/10:** future consumers of validated endpoint evidence and findings through versioned contracts.

No upstream code or artifacts are bundled. This prototype is an original local parser and triage engine, not an osquery or Velociraptor replacement.

## Evidence and trust boundary

Evidence hashes prove that the supplied records have not changed relative to the generated report. They do not prove that the collector, host, timestamps or source records are authentic. Production chain of custody requires signed collection manifests, trusted collector identity, clock integrity, immutable storage and documented analyst handling.

## Known limitations

- No live endpoint collection or fleet management.
- No operating-system API calls or process inspection.
- No YARA scanning, memory acquisition, registry collection or forensic image analysis.
- Rules are deterministic triage heuristics and require analyst review.
- No precision/recall claim without labelled ground-truth data.

## Roadmap

1. Add schema-versioned osquery result and Velociraptor artifact import adapters.
2. Add signed manifest verification and evidence retention metadata.
3. Add platform-specific read-only query packs with explicit authorization and query budgets.
4. Add ATT&CK technique mapping and detection validation against labelled snapshots.
5. Add optional integration with SEC-03 analyst assistance and SEC-10 assurance metrics.
