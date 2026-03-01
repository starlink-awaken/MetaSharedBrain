import os
import sqlite3
import time
from pathlib import Path
from typing import Any

# ABSOLUTE TRUTH PATH
TRUE_DB_PATH = "/Users/xiamingxing/Library/Mobile Documents/com~apple~CloudDocs/SharedBrain/07-memory/04-sqlite/hive_nodes.db"

class NodeManager:
    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.db_path = TRUE_DB_PATH
        self._bootstrap()

    def _bootstrap(self):
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        conn.execute("PRAGMA journal_mode=DELETE;") # Fallback to standard atomic mode
        conn.execute("CREATE TABLE IF NOT EXISTS nodes (node_id TEXT PRIMARY KEY, address TEXT, status TEXT, last_seen REAL, coherence REAL)")
        conn.commit()
        conn.close()

    def register_node(self, node_id: str, address: str, coherence: float):
        conn = sqlite3.connect(self.db_path)
        conn.execute("INSERT OR REPLACE INTO nodes (node_id, address, status, last_seen, coherence) VALUES (?, ?, ?, ?, ?)",
                     (node_id, address, "ACTIVE", time.time(), coherence))
        conn.commit()
        conn.close()
        # Verify immediately
        v_conn = sqlite3.connect(self.db_path)
        res = v_conn.execute("SELECT COUNT(*) FROM nodes").fetchone()
        v_conn.close()
        print(f"[NodeManager] VERIFIED: {res[0]} nodes in {self.db_path}")

    def get_active_nodes(self) -> list[dict[str, Any]]:
        if not os.path.exists(self.db_path):
            return []
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT * FROM nodes WHERE status='ACTIVE'").fetchall()
        data = [dict(r) for r in rows]
        conn.close()
        return data

if __name__ == "__main__":
    mgr = NodeManager(Path.cwd())
    mgr.register_node("STANDALONE_TEST", "localhost", 1.0)
