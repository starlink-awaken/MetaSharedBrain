import collections

try:
    from .graph_db import MatrixGraphDB
except ImportError:
    from graph_db import MatrixGraphDB

class SpreadingActivation:
    def __init__(self, db: MatrixGraphDB, decay_factor: float = 0.7, threshold: float = 0.15, max_hops: int = 3, max_nodes: int = 20):
        self.db = db
        self.decay_factor = decay_factor
        self.threshold = threshold
        self.max_hops = max_hops
        self.max_nodes = max_nodes

    def activate(self, seed_nodes: list[tuple[str, float]]) -> list[dict]:
        """
        seed_nodes: List of (node_id, initial_energy)
        Returns: List of nodes with their final energy levels, sorted by energy.
        """
        # Node ID -> Current Energy
        active_nodes: dict[str, float] = {}
        # Queue for BFS: (node_id, current_energy, current_hop)
        queue = collections.deque()

        # Initialize with seeds
        for node_id, energy in seed_nodes:
            active_nodes[node_id] = max(active_nodes.get(node_id, 0.0), energy)
            queue.append((node_id, energy, 0))

        while queue:
            # Lateral Inhibition: Stop spreading if we've already activated too many nodes
            if len(active_nodes) >= self.max_nodes:
                break

            node_id, energy, hop = queue.popleft()

            if hop >= self.max_hops:
                continue

            # Spread to neighbors
            neighbors = self.db.get_neighbors(node_id)
            for neighbor in neighbors:
                target_id = neighbor['id']
                # neighbor['weight'] is edge weight
                new_energy = energy * neighbor['weight'] * self.decay_factor

                if new_energy >= self.threshold:
                    if target_id not in active_nodes or new_energy > active_nodes[target_id]:
                        active_nodes[target_id] = new_energy
                        queue.append((target_id, new_energy, hop + 1))

        # Retrieve full node data for activated nodes
        results = []
        for node_id, final_energy in active_nodes.items():
            node_data = self.db.get_node(node_id)
            if node_data:
                node_data['activated_energy'] = final_energy
                results.append(node_data)

        # Sort by energy descending
        results.sort(key=lambda x: x['activated_energy'], reverse=True)
        return results

class SpreadingActivationEngine:
    """High-level knowledge-graph search engine backed by spreading activation.

    Wraps :class:`SpreadingActivation` and :class:`MatrixGraphDB` with
    sensible defaults so callers only need ``search_knowledge(query)``.

    This is the concrete synapse engine that :class:`GeneMaster` auto-instantiates
    when no ``synapse_engine`` is provided (RFC-016-B Synapse-Matrix wiring).
    """

    def __init__(
        self,
        db_path: str | None = None,
        decay_factor: float = 0.7,
        threshold: float = 0.15,
        max_hops: int = 3,
        max_nodes: int = 20,
    ) -> None:
        self.db = MatrixGraphDB(db_path=db_path)
        self._activation = SpreadingActivation(
            self.db,
            decay_factor=decay_factor,
            threshold=threshold,
            max_hops=max_hops,
            max_nodes=max_nodes,
        )

    def search_knowledge(self, query: str) -> dict:
        """Search the knowledge graph for nodes relevant to *query*.

        Performs a keyword-based seed search (SQLite LIKE) then fans out via
        spreading activation to surface semantically-related nodes.

        Returns::

            {
                "results": [
                    {"path": <node_id>, "score": <float>, "title": <str>},
                    ...
                ]
            }
        """
        try:
            seed_nodes = self._find_seed_nodes(query)
            if not seed_nodes:
                return {"results": []}

            activated = self._activation.activate(seed_nodes)
            results = [
                {
                    "path": node["id"],
                    "score": node["activated_energy"],
                    "title": (node.get("content") or "")[:80],
                }
                for node in activated[:10]
            ]
            return {"results": results}
        except Exception as exc:  # noqa: BLE001
            import logging
            logging.getLogger(__name__).warning("search_knowledge failed: %s", exc)
            return {"results": []}

    def _find_seed_nodes(self, query: str) -> list[tuple[str, float]]:
        """Return (node_id, initial_energy) pairs for content matching *query*."""
        import sqlite3

        try:
            terms = [t.strip() for t in query.split() if len(t.strip()) > 2]
            if not terms:
                return []

            conditions = " OR ".join("content LIKE ?" for _ in terms)
            params = [f"%{t}%" for t in terms]

            with sqlite3.connect(self.db.db_path) as conn:
                conn.row_factory = sqlite3.Row
                rows = conn.execute(
                    f"SELECT id FROM nodes WHERE {conditions} LIMIT 10",
                    params,
                ).fetchall()

            return [(row["id"], 1.0) for row in rows]
        except Exception:  # noqa: BLE001
            return []


if __name__ == "__main__":
    # Test logic
    db = MatrixGraphDB()
    # Create a small chain
    id1 = db.add_node("episodic", "Task A")
    id2 = db.add_node("semantic", "Concept B")
    id3 = db.add_node("theme", "Domain C")
    db.add_edge(id1, id2, "CAUSAL_OF", weight=1.0)
    db.add_edge(id2, id3, "PART_OF", weight=0.8)

    engine = SpreadingActivation(db)
    print("Activating from Task A...")
    activated = engine.activate([(id1, 1.0)])
    for node in activated:
        print(f"Node: {node['content']} | Energy: {node['activated_energy']:.4f}")
