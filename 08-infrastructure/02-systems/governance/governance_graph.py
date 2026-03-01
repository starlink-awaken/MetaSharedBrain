"""
governance_graph.py — Matrix graph traversal utilities for SharedBrain governance.

Extracted from in_situ_governor.py to keep the main module under 800 lines.
Provides pure utility functions (no shared state) for matrix node mapping
and BFS graph path detection used by the axiom trace.
"""
from __future__ import annotations

from typing import Any


def map_target_nodes(target_path: str, matrix_data: dict[str, Any]) -> list[str]:
    """Map a filesystem target path to matching matrix node IDs."""
    nodes = matrix_data.get("nodes", [])
    if not target_path or not isinstance(nodes, list):
        return []

    first = target_path.split("/", 1)[0]
    pillar = int(first[:2]) if len(first) >= 2 and first[:2].isdigit() else None

    matched: list[str] = []
    lower_first = first.lower()
    lower_path = target_path.lower()

    for node in nodes:
        node_id = str(node.get("id", ""))
        node_name = str(node.get("name", ""))
        node_pillar = node.get("pillar")

        if pillar is not None and isinstance(node_pillar, int) and node_pillar == pillar:
            matched.append(node_id)
            continue
        if lower_first and lower_first in node_id.lower():
            matched.append(node_id)
            continue
        if lower_path in node_name.lower():
            matched.append(node_id)

    return [node_id for node_id in dict.fromkeys(matched) if node_id]


def has_graph_path(
    start: str,
    targets: set[str],
    adjacency: dict[str, set[str]],
) -> bool:
    """BFS: return True if there is any path from start to any node in targets."""
    if start in targets:
        return True
    visited: set[str] = set()
    queue = [start]
    while queue:
        current = queue.pop(0)
        if current in visited:
            continue
        visited.add(current)
        for nxt in adjacency.get(current, set()):
            if nxt in targets:
                return True
            if nxt not in visited:
                queue.append(nxt)
    return False
