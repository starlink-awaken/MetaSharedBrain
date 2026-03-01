import json
import os
import sys
import time
from pathlib import Path
from typing import Any

# 🎯 Path Alignment
ROOT_DIR = Path(__file__).resolve().parents[3]
for p in ["04-governance/03-standards", "08-infrastructure/02-systems/core", "08-infrastructure/02-systems/governance", "08-infrastructure/02-systems/memory"]:
    path = ROOT_DIR / p
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

try:
    from economy import NectarLedger, ResonanceBucket
    from hive_memory import HiveMemory
    from zk_poa_v2 import ZKPoA
except ImportError:
    # Fallback/Stubs for testing if modules not in path
    class HiveMemory:
        pass
    class NectarLedger:
        pass
    class ZKPoA:
        pass

class VisualDataAggregator:
    """
    Centralized Aggregator for Systematic Visualization (RFC-008).
    Extracts real-time state from Pulsar (L3), Hive (L4), and Economy (L4).
    """

    def __init__(self):
        self.root_dir = ROOT_DIR
        self.memory = HiveMemory(db_path=str(ROOT_DIR / "07-memory/04-sqlite/hive_memory.db"))
        self.event_db = str(ROOT_DIR / "07-memory/02-state/event_log.db")
        self.ledger = NectarLedger(memory=self.memory)
        self.resonance = ResonanceBucket(memory=self.memory)
        self.poa = ZKPoA(root_dir=ROOT_DIR)

        self.cache_file = ROOT_DIR / "09-output/04-visuals/system_live_state.json"
        self.cache_file.parent.mkdir(parents=True, exist_ok=True)

    def collect_pulsar_state(self) -> dict[str, Any]:
        """Reads latest Pulsar heartbeat from event log."""
        import sqlite3
        try:
            # Connect to separate event_log db
            conn = sqlite3.connect(self.event_db)
            cursor = conn.cursor()
            cursor.execute(
                "SELECT payload FROM events WHERE type = 'system_sense' ORDER BY timestamp DESC LIMIT 1"
            )
            res = cursor.fetchone()
            conn.close()
            if res:
                return json.loads(res[0])
            return {"status": "OFFLINE", "context_load": 0.0}
        except Exception as e:
            return {"status": "ERROR", "msg": str(e)}

    def collect_economy_state(self, agent_id: str = "@Worker-GeminiCLI") -> dict[str, Any]:
        """Aggregates EU balance and resonance mode."""
        try:
            res = self.memory.execute_read("SELECT * FROM agents WHERE agent_id = ?", (agent_id,))
            economy = res[0] if res else {"eu_balance": 0.0, "reputation": 0.0}
            resonance = self.resonance.get_status(agent_id)
            return {
                "agent_id": agent_id,
                "eu_balance": economy['eu_balance'],
                "resonance_mode": resonance['mode'],
                "tokens": resonance['tokens']
            }
        except Exception:
            return {"error": "ECONOMY_UNAVAILABLE"}

    def collect_sovereignty_state(self) -> dict[str, Any]:
        """Calculates current ZK-PoA health and Auditor alerts."""
        try:
            proof = self.poa.generate_proof()
            verified = self.poa.verify_proof(proof)

            # RFC-009: Get Auditor health
            auditor_db = str(ROOT_DIR / "08-infrastructure/02-systems/governance/l0_audit.db")
            alerts = []
            if os.path.exists(auditor_db):
                import sqlite3
                conn = sqlite3.connect(auditor_db)
                cursor = conn.cursor()
                cursor.execute("SELECT violation_type, agent_id, timestamp FROM audit_logs ORDER BY timestamp DESC LIMIT 5")
                alerts = [{"type": row[0], "agent": row[1], "at": row[2]} for row in cursor.fetchall()]
                conn.close()

            return {
                "verified": verified,
                "fingerprint": self.poa.get_device_fingerprint()[:12],
                "auditor_status": "ACTIVE",
                "recent_alerts": alerts,
                "timestamp": time.time()
            }
        except Exception:
            return {"verified": False, "auditor_status": "ERROR"}

    def aggregate_all(self) -> dict[str, Any]:
        """Combines all streams into a unified visual state object."""
        state = {
            "timestamp": time.time(),
            "realms": {
                "god": {
                    "sovereignty": self.collect_sovereignty_state(),
                    "compliance_score": 1.0 # Mock for now
                },
                "system": {
                    "pulsar": self.collect_pulsar_state(),
                    "hive": {"event_bus": "ACTIVE"} # Integration hook
                },
                "user": {
                    "economy": self.collect_economy_state()
                }
            }
        }

        # Persist for UI consumption
        with open(self.cache_file, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2, ensure_ascii=False)

        return state

if __name__ == "__main__":
    aggregator = VisualDataAggregator()
    print(json.dumps(aggregator.aggregate_all(), indent=2))
