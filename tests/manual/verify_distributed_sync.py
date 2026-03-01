import sys
from pathlib import Path

# Add system paths
ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/core"))
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/memory"))
sys.path.append(str(ROOT_DIR / "04-governance/03-standards"))
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/governance"))

from sync_manager import SyncManager  # noqa: E402


def verify_rfc017():
    print("🚀 [Verify] Starting RFC-017 Distributed Sync Validation...")

    # 1. Instantiate as @Worker-Buidl
    manager = SyncManager(root_dir=str(ROOT_DIR))

    # 2. Simulate Handshake (Peer A -> Peer B)
    handshake = manager.initiate_handshake("SB-REMOTE-NODE-B")
    print(f"📡 [Verify] Handshake packet generated: {handshake}")

    # 3. Simulate Reconciliation (Peer B processing Peer A)
    # Case A: Matching Hashes
    print("\n--- Testing: Logs Aligned ---")
    success_aligned = manager.reconcile_diff(handshake)

    # Case B: Mismatch (Simulated by modifying hash)
    print("\n--- Testing: Log Mismatch & Reconciliation ---")
    tampered_handshake = handshake.copy()
    tampered_handshake["tail_hash"] = "DIFF_HASH_999"
    success_reconcile = manager.reconcile_diff(tampered_handshake)

    if success_aligned and success_reconcile:
        print("\n✅ [Verify] RFC-017 Implementation PASSED cross-role audit.")
    else:
        print("\n❌ [Verify] RFC-017 Implementation FAILED.")


if __name__ == "__main__":
    verify_rfc017()
