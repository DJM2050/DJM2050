from __future__ import annotations

import unittest
from pathlib import Path

from sec02_graph.graph import EntityGraph


SAMPLE = Path(__file__).parents[1] / "data" / "isp-attack-path.json"


class EntityGraphTests(unittest.TestCase):
    def setUp(self) -> None:
        self.graph = EntityGraph.from_json(SAMPLE.read_text(encoding="utf-8"))

    def test_finds_external_to_sensitive_data_path(self) -> None:
        paths = self.graph.find_paths("external:198.51.100.24", "data:subscriber-db")
        self.assertEqual(1, len(paths))
        self.assertEqual(4, len(paths[0]))

    def test_path_score_is_explainable(self) -> None:
        path = self.graph.find_paths("external:198.51.100.24", "data:subscriber-db")[0]
        result = self.graph.score_path(path)
        self.assertEqual(95, result["risk_score"])
        self.assertEqual("heuristic_not_probability", result["score_type"])
        self.assertEqual(4, len(result["evidence_ids"]))

    def test_depth_limit_blocks_long_path(self) -> None:
        paths = self.graph.find_paths(
            "external:198.51.100.24", "data:subscriber-db", max_depth=2
        )
        self.assertEqual([], paths)

    def test_unknown_edge_endpoint_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            EntityGraph.from_mapping({
                "nodes": [{"node_id": "a", "node_type": "host"}],
                "edges": [{"source": "a", "target": "missing",
                           "relation": "connects", "evidence_id": "evt-1"}],
            })


if __name__ == "__main__":
    unittest.main()
