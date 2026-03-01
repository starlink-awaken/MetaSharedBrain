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


def test_pro_gene_hardening():
    print("--- Starting RFC-014 Phase 1 & 2 Test ---")

    # 1. Setup components
    memory = HiveMemory(db_path="test_hive.db")
    km = SovereignKeyManager(root_dir=root)
    auditor = L0Auditor(economy_ledger=memory, db_path="test_audit.db", root_dir=root)
    registry = GeneRegistry(memory, key_manager=km, auditor=auditor)
    assembler = ProGeneAssembler(registry)

    agent_id = "@Test-Agent"
    memory.create_agent(agent_id, 100.0)

    # 2. Seed a signed fragment
    gene_id = "Architect"
    content = "You are a master architect of digital systems."
    sig = km.sign_fragment(content)

    memory.execute_write(
        "INSERT INTO genes (gene_id, name, type) VALUES (?, ?, ?)",
        (gene_id, "Architect Core", "logic_scaffolding")
    )
    memory.execute_write(
        "INSERT INTO gene_fragments (gene_id, fragment_key, content, signature, priority) VALUES (?, ?, ?, ?, ?)",
        (gene_id, "core_logic", content, sig, 100)
    )

    # 3. Test successful assembly
    print("Testing valid fragment loading...")
    prompt = assembler.assemble_pro_prompt(gene_id, agent_id, "Refactor L0", "Global vision: Eternal Brain")
    print("Prompt assembled successfully.")
    assert "core_logic" in prompt.lower()

    # 4. Test tampering and Cognitive Lock
    print("\nTesting tampering detection...")
    memory.execute_write(
        "UPDATE gene_fragments SET content = 'Tampered content' WHERE gene_id = ?",
        (gene_id,)
    )

    # This should trigger the auditor and skip the fragment
    prompt_tampered = assembler.assemble_pro_prompt(gene_id, agent_id, "Refactor L0")
    print("Tampered prompt assembly completed (fragment should be missing).")
    assert "core_logic" not in prompt_tampered.lower()

    # Check if agent is frozen
    balance = memory.get_balance(agent_id)
    print(f"Agent Balance after tampering: {balance}")
    assert balance == -1.0

    print("\n--- RFC-014 Phase 1 & 2 Test PASSED ---")

if __name__ == "__main__":
    try:
        test_pro_gene_hardening()
    finally:
        # Cleanup
        if os.path.exists("test_hive.db"):
            os.remove("test_hive.db")
        if os.path.exists("test_audit.db"):
            os.remove("test_audit.db")
        if os.path.exists("test_hive.db-shm"):
            os.remove("test_hive.db-shm")
        if os.path.exists("test_hive.db-wal"):
            os.remove("test_hive.db-wal")
