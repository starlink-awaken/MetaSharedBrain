"""
Consensus Engine (Swarm Consensus)
Location: 08-infrastructure/02-systems/hive/consensus_engine.py
Description: Implements Majority Voting protocol for swarm decision making.

@semantic-binding-layer: TriadicStructure
@binding-type: orchestrator
@binding-confidence: 1.0
"""

import sqlite3
import time
from pathlib import Path
from typing import Any


class ConsensusEngine:
    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.db_path = self.root_dir / "07-memory/04-sqlite/consensus.db"
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(str(self.db_path)) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS votes (
                    id INTEGER PRIMARY KEY,
                    task_id INTEGER,
                    voter TEXT,
                    decision TEXT,
                    weight REAL,
                    timestamp REAL
                )
            """)
            conn.commit()

    def cast_vote(self, task_id: int, voter: str, decision: str, weight: float = 1.0):
        """Cast a vote (YES/NO/ABSTAIN) for a specific task."""
        with sqlite3.connect(str(self.db_path)) as conn:
            conn.execute(
                "INSERT INTO votes (task_id, voter, decision, weight, timestamp) VALUES (?, ?, ?, ?, ?)",
                (task_id, voter, decision, weight, time.time())
            )
            conn.commit()
        print(f"[Consensus] Vote Cast: {voter} voted {decision} on Task #{task_id}")

    def get_仲裁_result(self, task_id: int) -> dict[str, Any]:
        """Calculates if the majority consensus is reached."""
        with sqlite3.connect(str(self.db_path)) as conn:
            cursor = conn.execute("SELECT decision, COUNT(*) as count FROM votes WHERE task_id=? GROUP BY decision", (task_id,))
            results = {row[0]: row[1] for row in cursor.fetchall()}

        yes_votes = results.get("YES", 0)
        no_votes = results.get("NO", 0)

        total = yes_votes + no_votes
        if total >= 2 and yes_votes > no_votes:
            return {"status": "APPROVED", "yes": yes_votes, "no": no_votes}
        elif total >= 2:
            return {"status": "REJECTED", "yes": yes_votes, "no": no_votes}
        else:
            return {"status": "PENDING", "yes": yes_votes, "no": no_votes}

if __name__ == "__main__":
    current_path = Path(__file__).resolve()
    root = current_path.parents[3]
    engine = ConsensusEngine(root)
    engine.cast_vote(101, "Matrix", "YES")
    engine.cast_vote(101, "SkillForge", "YES")
    print(f"Result for #101: {engine.get_仲裁_result(101)}")
