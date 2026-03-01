import json
import sqlite3
import threading
import time
from pathlib import Path


class L0Auditor(threading.Thread):
    """
    L0 Independent Auditor (RFC-009).
    Monitors the EventBus for sovereign and economic compliance.
    """
    def __init__(self, event_bus=None, economy_ledger=None, db_path="HIVE_CORE.db", root_dir=None):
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
        try:
            from key_manager import SovereignKeyManager
            from zk_poa_v2 import ZKPoA
            self.poa = ZKPoA(root_dir=self.root_dir)
            self.km = SovereignKeyManager(root_dir=self.root_dir)
        except ImportError:
            print("[L0 Auditor] Warning: Sovereign components not found. Running in limited mode.")
            self.poa = None
            self.km = None

        self.init_db()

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
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS activity_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                trace_id TEXT,
                agent_id TEXT,
                action TEXT,
                payload TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
        conn.close()

    def log_activity(self, trace_id, agent_id, action, payload):
        """Persists a standard compliant activity to the audit database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        try:
            payload_str = json.dumps(payload) if isinstance(payload, (dict, list)) else str(payload)
            cursor.execute('''
                INSERT INTO activity_logs (trace_id, agent_id, action, payload)
                VALUES (?, ?, ?, ?)
            ''', (trace_id, agent_id, action, payload_str))
            conn.commit()
        except Exception as e:
            print(f"[L0 Auditor] Error logging activity: {e}")
        finally:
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
            return

        try:
            # Set EU balance to -1.0 (Reserved state for FROZEN) in both tables
            self.economy_ledger.execute_write(
                "UPDATE agents SET eu_balance = -1.0 WHERE agent_id = ?", (agent_id,)
            )
            self.economy_ledger.execute_write(
                "UPDATE agent_balances SET balance = -1.0 WHERE agent_id = ?", (agent_id,)
            )
            print(f"[L0 Auditor] SUCCESS: Economic Freeze applied to {agent_id}")
        except Exception as e:
            print(f"[L0 Auditor] Error applying freeze to {agent_id}: {e}")

    def trigger_cognitive_lock(self, agent_id: str, details: str = "GENE signature mismatch"):
        """Triggers a system-wide cognitive lock for the agent (RFC-014)."""
        print(f"[L0 Auditor] TRIGGERING COGNITIVE LOCK for {agent_id}: {details}")
        self.log_violation(
            trace_id="SYSTEM",
            agent_id=agent_id,
            violation_type="COGNITIVE_TAMPER",
            action_taken="LOCK",
            details=details
        )
        self.execute_economic_freeze(agent_id)

    def get_health_report(self) -> dict:
        """Returns internal metrics for Pulsar synchronization."""
        try:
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
        except Exception:
            return {"status": "ERROR"}

    def validate_event(self, event) -> bool:
        """Performs full spectrum V5 validation on an event (v2 Adaptation)."""
        if not self.poa or not self.km:
            return True

        trace_id = event.get("trace_id", "unknown")
        sender = event.get("sender", "unknown")
        signature = event.get("signature", "")
        payload = event.get("payload", {})
        query = payload.get("query", "")
        proof = event.get("proof") # New in v2

        # 1. ZK-PoA Proof Verification (Non-interactive)
        if proof:
            # v2 Verification: Verify the attached proof
            # Check proof is dict format (v2), reject legacy v1 string format
            if not isinstance(proof, dict):
                self.log_violation(trace_id, sender, "INVALID_PROOF_FORMAT", "FREEZE", "Proof must be dict (v2 format), rejecting legacy v1")
                return False
            if not self.poa.verify_proof(proof):
                self.log_violation(trace_id, sender, "INVALID_PROOF", "FREEZE", "ZK-PoA v2 proof verification failed")
                return False
        else:
            # Fallback: Local regeneration check
            try:
                local_proof = self.poa.generate_proof()
                if not self.poa.verify_proof(local_proof):
                    self.log_violation(trace_id, sender, "PHYSICAL_TAMPER", "FREEZE", "Local environment alignment failed")
                    return False
            except Exception as e:
                print(f"[L0 Auditor] Proof check error: {e}")

        # 2. Sovereign Signature Check
        if not signature:
            self.log_violation(trace_id, sender, "MISSING_SIGNATURE", "FREEZE", "No sovereign signature found")
            return False

        action_data = f"{trace_id}:{query}"
        if not self.km.verify_action(sender, action_data, signature):
            self.log_violation(trace_id, sender, "INVALID_SIGNATURE", "FREEZE", f"Signature mismatch for {sender}")
            return False

        return True

    def handle_event(self, event):
        """Callback for EventBus subscription."""
        event_data = event if isinstance(event, dict) else vars(event)

        if event_data.get("intent") == "TASK_CREATED":
            if self.validate_event(event_data):
                # Log successful activity after validation
                self.log_activity(
                    trace_id=event_data.get("trace_id", "unknown"),
                    agent_id=event_data.get("sender", "unknown"),
                    action="TASK_CREATED",
                    payload=event_data.get("payload", {})
                )

    def run(self):
        self.running = True
        print("[L0 Auditor] Active and monitoring...")
        if self.event_bus:
            # Subscribe to all messages for auditing
            # The receiver 'Engine' catches main tasks
            self.event_bus.subscribe("Engine", self.handle_event)

        while self.running:
            time.sleep(1)

    def stop(self):
        self.running = False
