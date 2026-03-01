"""
Conflict Arbiter (Phase 18: Collective Resonance)
Location: 08-infrastructure/02-systems/hive/conflict_arbiter.py
Description: Arbitrates concurrent modification requests from different agents.

@semantic-binding-layer: TriadicStructure
@binding-type: orchestrator
@binding-confidence: 1.0
"""

import sqlite3
import time
from pathlib import Path


class ConflictArbiter:
    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.db_path = self.root_dir / "07-memory/04-sqlite/consensus.db"
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(str(self.db_path)) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS lock_registry (
                    resource_id TEXT PRIMARY KEY,
                    owner_id TEXT,
                    timestamp REAL,
                    expires REAL
                )
            """)
            conn.commit()

    def request_access(self, agent_id: str, resource: str, duration: int = 60) -> bool:
        """Attempts to lock a resource for an agent."""
        print(f"[Arbiter] {agent_id} requesting access to {resource}...")
        now = time.time()

        with sqlite3.connect(str(self.db_path)) as conn:
            cursor = conn.cursor()
            # 1. Check existing lock
            cursor.execute("SELECT owner_id, expires FROM lock_registry WHERE resource_id=?", (resource,))
            row = cursor.fetchone()

            if row:
                owner, expires = row
                if now < expires and owner != agent_id:
                    print(f"  [Conflict] Resource {resource} locked by {owner} until {expires}")
                    return False

            # 2. Grant or Renew lock
            cursor.execute(
                "INSERT OR REPLACE INTO lock_registry (resource_id, owner_id, timestamp, expires) VALUES (?, ?, ?, ?)",
                (resource, agent_id, now, now + duration)
            )
            conn.commit()
            print(f"  [Granted] Access given to {agent_id}")
            return True

    def release_access(self, agent_id: str, resource: str):
        """Releases a lock if held by the agent."""
        with sqlite3.connect(str(self.db_path)) as conn:
            conn.execute("DELETE FROM lock_registry WHERE resource_id=? AND owner_id=?", (resource, agent_id))
            conn.commit()
        print(f"[Arbiter] Resource {resource} released by {agent_id}")

if __name__ == "__main__":
    current_path = Path(__file__).resolve()
    root = current_path.parents[3]
    arbiter = ConflictArbiter(root)
    if arbiter.request_access("@Worker-Antigravity", "matrix.py"):
        arbiter.release_access("@Worker-Antigravity", "matrix.py")
