import json
import sqlite3
import time
from pathlib import Path
from typing import Any


class NeuralBus:
    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.bus_path = self.root_dir / "07-memory/04-sqlite/neural_bus.db"
        self.bus_path.parent.mkdir(parents=True, exist_ok=True)
        self._ensure_table()

    def _ensure_table(self):
        conn = sqlite3.connect(str(self.bus_path))
        conn.execute("CREATE TABLE IF NOT EXISTS signals (id INTEGER PRIMARY KEY, timestamp REAL, source TEXT, topic TEXT, payload TEXT)")
        conn.commit()
        conn.close()

    def broadcast(self, source: str, topic: str, payload: dict[str, Any]):
        """Publish a signal to the bus."""
        # Always ensure table exists before insert
        self._ensure_table()
        conn = sqlite3.connect(str(self.bus_path))
        conn.execute(
            "INSERT INTO signals (timestamp, source, topic, payload) VALUES (?, ?, ?, ?)",
            (time.time(), source, topic, json.dumps(payload))
        )
        conn.commit()
        conn.close()
        print(f"[NeuralBus] Signal Broadcasted: {source} -> {topic}")

    def listen(self, topic: str | None = None, limit: int = 5) -> list[dict[str, Any]]:
        """Fetch latest signals from the bus."""
        self._ensure_table()
        conn = sqlite3.connect(str(self.bus_path))
        cursor = conn.cursor()
        if topic:
            cursor.execute("SELECT source, topic, payload, timestamp FROM signals WHERE topic=? ORDER BY id DESC LIMIT ?", (topic, limit))
        else:
            cursor.execute("SELECT source, topic, payload, timestamp FROM signals ORDER BY id DESC LIMIT ?", (limit,))
        rows = cursor.fetchall()
        conn.close()
        return [{"source": r[0], "topic": r[1], "payload": json.loads(r[2]), "timestamp": r[3]} for r in rows]

if __name__ == "__main__":
    current_path = Path(__file__).resolve()
    for parent in current_path.parents:
        if parent.name == "SharedBrain":
            root = parent
            break
    else:
        root = Path.cwd()
    bus = NeuralBus(root)
    bus.broadcast("HIVE_TEST", "HEARTBEAT", {"status": "ONLINE"})
