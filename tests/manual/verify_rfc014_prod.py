import os
import sys
from pathlib import Path

# Add paths for imports
root = Path(os.getcwd())
sys.path.append(str(root / "08-infrastructure/02-systems/memory"))
sys.path.append(str(root / "08-infrastructure/02-systems/sovereign"))
sys.path.append(str(root / "08-infrastructure/02-systems/cortex"))
sys.path.append(str(root / "08-infrastructure/02-systems/governance"))

from gene_master import GeneRegistry, ProGeneAssembler  # noqa: E402
from hive_memory import HiveMemory  # noqa: E402
from key_manager import SovereignKeyManager  # noqa: E402
from l0_auditor import L0Auditor  # noqa: E402


def test_production_hardening():
    print("--- Verifying RFC-014 on Production DB ---")
    db_path = "07-memory/04-sqlite/hive_memory.db"

    # 1. Setup components
    memory = HiveMemory(db_path=db_path)
    km = SovereignKeyManager(root_dir=root)
    auditor = L0Auditor(economy_ledger=memory, db_path="test_audit.db", root_dir=root)
    registry = GeneRegistry(memory, key_manager=km, auditor=auditor)
    ProGeneAssembler(registry)

    agent_id = "@Architect"
    gene_id = "Architect_Hardener"

    # 2. Check current state (should be tampered if I updated it via sqlite3)
    print("Loading fragments (should detect tamper)...")
    registry.load_fragments(gene_id, agent_id)

    # Check if agent is frozen
    balance = memory.get_balance(agent_id)
    print(f"Agent Balance: {balance}")

    if balance == -1.0:
        print("✅ SUCCESS: Tamper detected and Agent locked.")
    else:
        print("❌ FAILURE: Tamper not detected or Agent not locked.")

if __name__ == "__main__":
    try:
        test_production_hardening()
    finally:
        if os.path.exists("test_audit.db"):
            os.remove("test_audit.db")
