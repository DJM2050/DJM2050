# SEC-02 — Entity Graph & Attack-Path Analytics

> Defensive security analytics prototype · [DJM2050](https://github.com/DJM2050)

SEC-02 converts normalized security relationships into a directed entity graph and identifies explainable paths from an external origin or identity to sensitive resources.

**Status:** Prototype. Synthetic graph data only. No live network discovery, scanning or response actions.

## Problem

A single alert rarely explains the full blast radius of an intrusion. Analysts need to understand which identities, workloads, hosts, applications and data stores are connected, and how an attacker could traverse those relationships.

SEC-02 demonstrates a small, inspectable graph-analysis core that complements [SEC-01 XDR detection](../SEC-01-ai-native-xdr-threat-detection/).

## Capabilities

- Typed nodes for identities, hosts, applications, networks and data stores.
- Directed, evidence-linked relationships.
- Breadth-first path discovery with bounded depth.
- Sensitive-resource and privileged-identity annotations.
- Explainable path risk scoring.
- JSON input/output and synthetic scenario.
- Unit tests for path discovery, depth limits and risk scoring.

## Quick start

Requires Python 3.11+. No runtime dependencies.

```bash
cd projects/SEC-02-entity-graph-attack-path-analytics
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\Activate.ps1
python -m pip install -e .
python -m sec02_graph.cli --input data/isp-attack-path.json
python -m unittest discover -s tests -v
```

## Example graph

`External source → Workload identity → Web host → Application tier → Sensitive subscriber database`

The demo returns the discovered path, edge evidence IDs, node classifications and a transparent heuristic risk score.

## Risk model

The initial score is intentionally explainable and is not a probability of compromise:

- +25 for an external-origin node.
- +20 for a privileged identity.
- +30 for a sensitive data target.
- +5 per traversed edge, capped at 25.
- Final score capped at 100.

The score is a prioritization heuristic. It must not be represented as calibrated likelihood or used alone to trigger containment.

## Architecture and boundaries

- Graph data is supplied as a local JSON file.
- Paths are computed using breadth-first search.
- The graph is directed; reverse reachability is not inferred.
- No exploitability, vulnerability severity or real-world trust is inferred from a relationship alone.
- The project does not query cloud APIs, scan networks or execute changes.

## Roadmap

1. Import entity and relationship evidence from SEC-01.
2. Add temporal edges and relationship confidence.
3. Add graph centrality and blast-radius analysis.
4. Add ATT&CK technique annotations.
5. Evaluate graph results against labeled synthetic attack paths.
6. Consider a graph database adapter only when scale and operational requirements justify it.

## Responsible use

Use only synthetic or explicitly authorized security data. This project is for defensive architecture, investigation and education.
