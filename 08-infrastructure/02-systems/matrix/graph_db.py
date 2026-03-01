import json
import os
import sqlite3
import uuid


class MatrixGraphDB:
    def __init__(self, db_path: str = None):
        if db_path is None:
            # Use path relative to the script file
            base_dir = os.path.dirname(os.path.abspath(__file__))
            self.db_path = os.path.join(base_dir, "db/matrix_graph.db")
        else:
            self.db_path = db_path

        # Ensure directory exists
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._init_db()

    def _init_db(self):
        """Initialize the SQLite database with nodes and edges tables."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()

            # Nodes table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS nodes (
                    id TEXT PRIMARY KEY,
                    type TEXT CHECK(type IN ('episodic', 'semantic', 'theme', 'gene')),
                    content TEXT NOT NULL,
                    embedding_id TEXT,
                    utility_q REAL DEFAULT 0.5,
                    metadata TEXT, -- JSON string
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Edges table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS edges (
                    source_id TEXT,
                    target_id TEXT,
                    predicate TEXT CHECK(predicate IN ('CAUSAL_OF', 'PART_OF', 'ASSOCIATED_WITH', 'SEQUENTIAL')),
                    weight REAL DEFAULT 1.0,
                    PRIMARY KEY (source_id, target_id, predicate),
                    FOREIGN KEY (source_id) REFERENCES nodes(id),
                    FOREIGN KEY (target_id) REFERENCES nodes(id)
                )
            """)

            # Indexing for performance
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_nodes_type ON nodes(type)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_edges_source ON edges(source_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_edges_target ON edges(target_id)")

            conn.commit()

    def add_node(self, node_type: str, content: str, embedding_id: str | None = None,
                 utility_q: float = 0.5, metadata: dict | None = None) -> str:
        node_id = str(uuid.uuid4())
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO nodes (id, type, content, embedding_id, utility_q, metadata) VALUES (?, ?, ?, ?, ?, ?)",
                (node_id, node_type, content, embedding_id, utility_q, json.dumps(metadata or {}))
            )
            conn.commit()
        return node_id

    def add_edge(self, source_id: str, target_id: str, predicate: str, weight: float = 1.0):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT OR REPLACE INTO edges (source_id, target_id, predicate, weight) VALUES (?, ?, ?, ?)",
                (source_id, target_id, predicate, weight)
            )
            conn.commit()

    def get_node(self, node_id: str) -> dict | None:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM nodes WHERE id = ?", (node_id,))
            row = cursor.fetchone()
            if row:
                res = dict(row)
                res['metadata'] = json.loads(res['metadata'])
                return res
        return None

    def get_neighbors(self, node_id: str) -> list[dict]:
        """Get all adjacent nodes and their edge properties."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("""
                SELECT n.*, e.predicate, e.weight
                FROM nodes n
                JOIN edges e ON n.id = e.target_id
                WHERE e.source_id = ?
            """, (node_id,))
            return [dict(row) for row in cursor.fetchall()]

if __name__ == "__main__":
    # Smoke test
    db = MatrixGraphDB()
    n1 = db.add_node("episodic", "Task: Implement Graph DB", metadata={"status": "started"})
    n2 = db.add_node("semantic", "Concept: Relational Graph Memory")
    db.add_edge(n1, n2, "ASSOCIATED_WITH")
    print(f"Added nodes: {n1}, {n2}")
    print(f"Neighbors of {n1}: {db.get_neighbors(n1)}")
