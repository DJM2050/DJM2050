"""CLI for the SEC-02 synthetic attack-path scenario."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .graph import EntityGraph


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze a synthetic entity graph.")
    parser.add_argument("--input", required=True, help="Path to graph JSON.")
    parser.add_argument("--start", default="external:198.51.100.24")
    parser.add_argument("--target", default="data:subscriber-db")
    parser.add_argument("--max-depth", type=int, default=8)
    args = parser.parse_args()

    graph = EntityGraph.from_json(Path(args.input).read_text(encoding="utf-8"))
    paths = graph.find_paths(args.start, args.target, max_depth=args.max_depth)
    results = [graph.score_path(path) for path in paths]
    print(json.dumps({
        "path_count": len(results),
        "paths": sorted(results, key=lambda item: item["risk_score"], reverse=True),
        "risk_interpretation": "Heuristic prioritization only; not a probability of compromise.",
    }, indent=2))


if __name__ == "__main__":
    main()
