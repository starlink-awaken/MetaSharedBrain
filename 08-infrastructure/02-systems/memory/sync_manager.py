# ---
# Type: Logic
# Status: Active
# Version: 1.0
# Owner: '@Worker-Buidl'
# Created: '2026-02-20'
# Layer: L4 (Memory)
# ---

import hashlib
import sqlite3
import time
from pathlib import Path
from typing import Any

# 🎯 Infrastructure Imports
from system_loader import ModuleLoaders
from unified_models import ActionIntent


class SyncManager:
    """
    RFC-017 Implementation: Distributed Memory Sync.
    Manages P2P handshakes and event log reconciliation across nodes.
    """

    def __init__(self, root_dir: str = "/Volumes/Model/Workspace/SharedBrain"):
        self.root_dir = Path(root_dir)
        self.db_path = self.root_dir / "07-memory/02-state/event_log.db"
        self.peers = []  # Peer discovery registry

        # Load Governor for Security Audit
        self.GovernorClass = ModuleLoaders.load_governor()
        self.governor = self.GovernorClass() if self.GovernorClass else None

    def calculate_tail_hash(self) -> str:
        """Generates a hash of the last 10 events for handshake validation."""
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, timestamp, type, payload, status FROM events ORDER BY timestamp DESC LIMIT 10"
            )
            rows = cursor.fetchall()
            conn.close()

            hasher = hashlib.sha256()
            for row in rows:
                row_data = "|".join(str(col) for col in row)
                hasher.update(row_data.encode())

            return hasher.hexdigest()
        except Exception as e:
            print(f"⚠️ [Sync] Error calculating tail hash: {e}")
            return hashlib.sha256(b"empty_event_log").hexdigest()

    def initiate_handshake(self, peer_id: str) -> dict[str, Any]:
        """Node A sends local tail hash to Node B."""
        local_hash = self.calculate_tail_hash()
        print(f"📡 [Sync] Initiating handshake with peer {peer_id}...")
        return {"peer_id": "SB-CORE-01", "tail_hash": local_hash, "timestamp": time.time()}

    def reconcile_diff(self, remote_data: dict[str, Any]) -> bool:
        """
        [L2 Design] Compares hashes and triggers sync if mismatched.
        Enforces L0 Seal verification before merging.
        """
        remote_hash = remote_data.get("tail_hash")
        local_hash = self.calculate_tail_hash()

        if remote_hash == local_hash:
            print("✅ [Sync] Logs are already aligned.")
            return True

        print("⚠️ [Sync] Log mismatch detected. Starting reconciliation...")

        # 🛡️ Security Audit: Verify L0 Seal
        if not self._verify_l0_seal(remote_data):
            print("❌ [Sync] SECURITY VETO: Invalid L0 Seal on remote block.")
            return False

        # 🛡️ Governance Interception: Permission to write to memory
        # Convert to relative path for Matrix mapping consistency
        try:
            rel_target = str(self.db_path.relative_to(self.root_dir))
        except ValueError:
            rel_target = str(self.db_path)

        intent = ActionIntent(
            actor="@Worker-Buidl",
            operation="write_sync",
            target_path=rel_target,
            target_layer=4,  # Memory Layer
            actor_layer=4,
        )

        if self.governor and not self.governor.pre_action_intercept(intent, actor_layer=4):
            print("❌ [Sync] PERMISSION DENIED by Governor.")
            return False

        # Perform actual database merge
        return self._merge_remote_events(remote_data)

    def _verify_l0_seal(self, block: dict[str, Any]) -> bool:
        """Cryptographic verification of the Heaven-tier seal using ZK-PoA and SovereignKeyManager."""
        try:
            import sys
            sys.path.append(str(self.root_dir / "08-infrastructure/02-systems/sovereign"))
            from key_manager import SovereignKeyManager
            from zk_poa_v2 import ZKPoA

            poa = ZKPoA(root_dir=self.root_dir)
            km = SovereignKeyManager(root_dir=self.root_dir)

            # Extract seal data from block
            seal = block.get("l0_seal", {})
            proof = seal.get("proof", {})  # v2: proof is now a dict
            signature = seal.get("signature", "")
            twin_id = seal.get("twin_id", "")
            action_data = seal.get("action_data", "")

            if not all([signature, twin_id]):
                print("❌ [Sync] L0 Seal missing required fields.")
                return False

            # v2: Verify proof is a dict, not a string (reject legacy v1 format)
            if not isinstance(proof, dict):
                print("❌ [Sync] Invalid proof format. Expected dict (v2), got string (v1). Rejecting.")
                return False

            if not proof:
                print("❌ [Sync] L0 Seal missing proof.")
                return False

            # 1. Verify ZK-PoA proof (context alignment)
            if not poa.verify_proof(proof):
                print("❌ [Sync] L0 Seal ZK-PoA verification failed.")
                return False

            # 2. Verify sovereign signature (authorization)
            if not km.verify_action(twin_id, action_data, signature):
                print("❌ [Sync] L0 Seal signature verification failed.")
                return False

            return True
        except Exception as e:
            print(f"❌ [Sync] L0 Seal verification error: {e}")
            return False

    def _merge_remote_events(self, remote_data: dict[str, Any]) -> bool:
        """Merge remote events into local event_log.db."""
        try:
            events = remote_data.get("events", [])
            if not events:
                print("ℹ️ [Sync] No remote events to merge.")
                return True

            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()

            merged_count = 0
            for event in events:
                event_id = event.get("id")
                if not event_id:
                    continue

                # Check if event already exists
                cursor.execute("SELECT 1 FROM events WHERE id = ?", (event_id,))
                if cursor.fetchone():
                    continue

                # Insert new event
                cursor.execute(
                    """
                    INSERT INTO events (id, timestamp, type, payload, status, git_status, vector_status)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        event_id,
                        event.get("timestamp", time.time()),
                        event.get("type", "sync"),
                        event.get("payload", ""),
                        event.get("status", "pending"),
                        event.get("git_status", "pending"),
                        event.get("vector_status", "pending"),
                    ),
                )
                merged_count += 1

            conn.commit()
            conn.close()

            print(f"✅ [Sync] Merged {merged_count} remote events into event_log.db.")
            return True
        except Exception as e:
            print(f"❌ [Sync] Error merging remote events: {e}")
            return False


if __name__ == "__main__":
    manager = SyncManager()
    handshake = manager.initiate_handshake("PEER-B")
    manager.reconcile_diff(handshake)
