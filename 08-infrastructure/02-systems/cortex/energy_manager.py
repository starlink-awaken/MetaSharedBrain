"""
Energy Manager (Affective Governance)
Location: 08-infrastructure/02-systems/cortex/energy_manager.py
Description: Manages system energy budget and operational pacing.
"""

import sqlite3
import time
from pathlib import Path
from typing import Any


class EnergyManager:
    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.db_path = self.root_dir / "07-memory/04-sqlite/system_state.db"
        self._init_db()
        self.max_energy = 100.0
        self.recovery_rate = 5.0  # Units per hour

    def _init_db(self):
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(str(self.db_path)) as conn:
            conn.execute("CREATE TABLE IF NOT EXISTS energy_state (id INTEGER PRIMARY KEY, current_energy REAL, last_update REAL)")
            cursor = conn.execute("SELECT COUNT(*) FROM energy_state")
            if cursor.fetchone()[0] == 0:
                conn.execute("INSERT INTO energy_state (current_energy, last_update) VALUES (?, ?)", (100.0, time.time()))
            conn.commit()

    def consume(self, amount: float) -> bool:
        """Consumes energy. Returns False if insufficient."""
        with sqlite3.connect(str(self.db_path)) as conn:
            conn.row_factory = sqlite3.Row
            state = conn.execute("SELECT * FROM energy_state WHERE id=1").fetchone()

            # Calculate recovery since last update
            elapsed = (time.time() - state['last_update']) / 3600
            recovered = elapsed * self.recovery_rate
            new_energy = min(self.max_energy, state['current_energy'] + recovered)

            if new_energy >= amount:
                new_energy -= amount
                conn.execute("UPDATE energy_state SET current_energy=?, last_update=? WHERE id=1", (new_energy, time.time()))
                conn.commit()
                print(f"[Energy] Consumed {amount} units. Balance: {new_energy:.2f}")
                return True
            else:
                print(f"[Energy] Insufficient! Needed {amount}, Available {new_energy:.2f}. Entering HIBERNATION.")
                return False

    def get_status(self) -> dict[str, Any]:
        with sqlite3.connect(str(self.db_path)) as conn:
            conn.row_factory = sqlite3.Row
            state = conn.execute("SELECT * FROM energy_state WHERE id=1").fetchone()
            return dict(state)

if __name__ == "__main__":
    current_path = Path(__file__).resolve()
    root = current_path.parents[3]
    mgr = EnergyManager(root)
    mgr.consume(10.5)
    print(mgr.get_status())
