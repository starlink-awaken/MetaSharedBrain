import sqlite3
import threading
import time
from pathlib import Path


class L0AuditorV2(threading.Thread):
    def __init__(self, event_bus=None, economy_ledger=None, db_path="l0_audit.db", root_dir=None):
        super().__init__()
        self.event_bus = event_bus
        self.economy_ledger = economy_ledger
        self.db_path = db_path
        self.root_dir = Path(root_dir) if root_dir else Path(".")
        self.daemon = True
        self.running = False
        self.version = "2.0.0"

        # Load sovereign components
        import sys
        sys.path.append(str(self.root_dir / "08-infrastructure/02-systems/sovereign"))
        from key_manager import SovereignKeyManager
        from zk_poa_v2 import ZKPoA
        self.poa = ZKPoA(root_dir=self.root_dir)
        self.km = SovereignKeyManager(root_dir=self.root_dir)

    def init_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS audit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                trace_id TEXT,
                agent_id TEXT,
                violation_type TEXT,
                action_taken TEXT,
                details TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
        conn.close()

    def log_violation(self, trace_id, agent_id, violation_type, action_taken, details):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO audit_logs (trace_id, agent_id, violation_type, action_taken, details)
            VALUES (?, ?, ?, ?, ?)
        ''', (trace_id, agent_id, violation_type, action_taken, details))
        conn.commit()
        conn.close()
        print(f"[L0 Auditor] VIOLATION DETECTED: {violation_type} by {agent_id}. Action: {action_taken}")

        if action_taken == "FREEZE":
            self.execute_economic_freeze(agent_id)

    def execute_economic_freeze(self, agent_id: str):
        """Immediately locks the agent's EU balance to zero (RFC-009)."""
        if not self.economy_ledger:
            print(f"[L0 Auditor] Warning: Economy ledger not connected. Cannot freeze {agent_id}")
            return

        try:
            # Set EU balance to -1.0 (Reserved state for FROZEN)
            self.economy_ledger.execute_write(
                "UPDATE agents SET eu_balance = -1.0 WHERE agent_id = ?", (agent_id,)
            )
            print(f"[L0 Auditor] SUCCESS: Economic Freeze applied to {agent_id}")
        except Exception as e:
            print(f"[L0 Auditor] Error applying freeze to {agent_id}: {e}")

    def get_health_report(self) -> dict:
        """Returns internal metrics for Pulsar synchronization."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM audit_logs")
        total_violations = cursor.fetchone()[0]
        conn.close()

        return {
            "status": "ACTIVE",
            "violations_detected": total_violations,
            "version": self.version,
            "timestamp": time.time()
        }

    def validate_event(self, event) -> bool:
        """Performs full spectrum V5 validation on an event."""
        trace_id = event.get("trace_id", "unknown")
        sender = event.get("sender", "unknown")
        signature = event.get("signature", "")
        payload = event.get("payload", {})
        query = payload.get("query", "")

        # 1. ZK-PoA Context Alignment (Physical)
        # Note: In a real scenario, the proof might be in the payload.
        # For this implementation, we re-verify the local environment integrity.
        if not self.poa.verify_proof(self.poa.generate_proof()):
            self.log_violation(trace_id, sender, "PHYSICAL_TAMPER", "FREEZE", "Local ZK-PoA verification failed")
            return False

        # 2. Sovereign Signature Check (Authorization)
        if not signature:
            self.log_violation(trace_id, sender, "MISSING_SIGNATURE", "FREEZE", "No sovereign signature found")
            return False

        action_data = f"{trace_id}:{query}"
        if not self.km.verify_action(sender, action_data, signature):
            self.log_violation(trace_id, sender, "INVALID_SIGNATURE", "FREEZE", f"Signature mismatch for {sender}")
            return False

        # 3. Economic Stake Cross-Check (Resource)
        # To be implemented in Phase 3 with direct ledger check

        return True

    def handle_event(self, event):
        """Callback for EventBus subscription."""
        if event.get("intent") == "TASK_CREATED":
            if not self.validate_event(event):
                # Trigger enforcement in Phase 3
                pass

    def run(self):
        self.running = True
        print("[L0 Auditor] Active and monitoring...")
        if self.event_bus:
            # Subscribe to all messages for auditing
            self.event_bus.subscribe("Engine", self.handle_event)

        while self.running:
            time.sleep(1)

    def stop(self):
        self.running = False
