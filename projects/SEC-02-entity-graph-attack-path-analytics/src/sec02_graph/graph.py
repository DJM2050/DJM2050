"""Dependency-free directed entity graph and explainable path scoring."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Any
import json


ALLOWED_TYPES = {"external", "identity", "host", "application", "network", "database", "data"}


@dataclass(frozen=True)
class Node:
    node_id: str
    node_type: str
    label: str
    privileged: bool = False
    sensitive: bool = False


@dataclass(frozen=True)
class Edge:
    source: str
    target: str
    relation: str
    evidence_id: str


class EntityGraph:
    def __init__(self, nodes: list[Node], edges: list[Edge]) -> None:
        self.nodes = {node.node_id: node for node in nodes}
        if len(self.nodes) != len(nodes):
            raise ValueError("Node IDs must be unique")
        self.edges = edges
        self.adjacency: dict[str, list[Edge]] = {node_id: [] for node_id in self.nodes}
        for edge in edges:
            if edge.source not in self.nodes or edge.target not in self.nodes:
                raise ValueError(f"Edge references unknown node: {edge}")
            if not edge.evidence_id:
                raise ValueError("Every edge must reference evidence")
            self.adjacency[edge.source].append(edge)

    @classmethod
    def from_mapping(cls, raw: dict[str, Any]) -> "EntityGraph":
        nodes = []
        for item in raw.get("nodes", []):
            node_type = str(item["node_type"]).lower()
            if node_type not in ALLOWED_TYPES:
                raise ValueError(f"Unsupported node type: {node_type}")
            nodes.append(Node(
                node_id=str(item["node_id"]),
                node_type=node_type,
                label=str(item.get("label", item["node_id"])),
                privileged=bool(item.get("privileged", False)),
                sensitive=bool(item.get("sensitive", False)),
            ))
        edges = [
            Edge(
                source=str(item["source"]),
                target=str(item["target"]),
                relation=str(item["relation"]),
                evidence_id=str(item["evidence_id"]),
            )
            for item in raw.get("edges", [])
        ]
        return cls(nodes, edges)

    @classmethod
    def from_json(cls, text: str) -> "EntityGraph":
        try:
            raw = json.loads(text)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid graph JSON: {exc}") from exc
        if not isinstance(raw, dict):
            raise ValueError("Graph document must be a JSON object")
        return cls.from_mapping(raw)

    def find_paths(self, start: str, target: str, max_depth: int = 8) -> list[list[Edge]]:
        if start not in self.nodes or target not in self.nodes:
            raise ValueError("Start and target must exist in the graph")
        if max_depth < 1:
            raise ValueError("max_depth must be at least 1")
        queue = deque([(start, [])])
        paths: list[list[Edge]] = []
        while queue:
            current, path = queue.popleft()
            if current == target and path:
                paths.append(path)
                continue
            if len(path) >= max_depth:
                continue
            visited = {start}
            visited.update(edge.target for edge in path)
            for edge in self.adjacency[current]:
                if edge.target not in visited:
                    queue.append((edge.target, path + [edge]))
        return paths

    def score_path(self, path: list[Edge]) -> dict[str, Any]:
        if not path:
            raise ValueError("Path must contain at least one edge")
        start = self.nodes[path[0].source]
        end = self.nodes[path[-1].target]
        score = 0
        factors: list[str] = []
        if start.node_type == "external":
            score += 25
            factors.append("external origin (+25)")
        if any(self.nodes[edge.source].privileged for edge in path):
            score += 20
            factors.append("privileged identity in path (+20)")
        if end.sensitive:
            score += 30
            factors.append("sensitive target (+30)")
        edge_points = min(25, len(path) * 5)
        score += edge_points
        factors.append(f"path length ({len(path)} edges, +{edge_points})")
        return {
            "risk_score": min(100, score),
            "score_type": "heuristic_not_probability",
            "factors": factors,
            "nodes": [path[0].source] + [edge.target for edge in path],
            "evidence_ids": [edge.evidence_id for edge in path],
            "relations": [edge.relation for edge in path],
        }
