"""
🧪 SharedBrain RFC-015: Full Economic Loop Simulation
Purpose: Validates the entire nectar reward cycle including inflation, royalties, and safety penalties.
"""

import os
import sys
from pathlib import Path

# Add system paths
ROOT_DIR = Path('.').resolve()
sys.path.insert(0, str(ROOT_DIR / '08-infrastructure/02-systems/core'))
sys.path.insert(0, str(ROOT_DIR / '08-infrastructure/02-systems/hive'))
sys.path.insert(0, str(ROOT_DIR / '08-infrastructure/02-systems/memory'))
sys.path.insert(0, str(ROOT_DIR / '08-infrastructure/02-systems/governance'))
sys.path.insert(0, str(ROOT_DIR / '08-infrastructure/02-systems/cortex'))

from economy import NectarLedger, UtilityScoringEngine, WelfareManager  # noqa: E402
from gene_master import GeneRegistry  # noqa: E402
from hive_memory import HiveMemory  # noqa: E402

os.environ['SHAREDBRAIN_S4_SECRET'] = 'test_secret_key_for_development_only_32chars'

def run_economic_simulation():
    print("--- Starting RFC-015 Full Cycle Simulation ---")

    db_path = 'sim_economy.db'
    if os.path.exists(db_path):
        os.remove(db_path)

    memory = HiveMemory(db_path=db_path)
    ledger = NectarLedger(memory)
    scoring = UtilityScoringEngine()
    WelfareManager(ledger)
    GeneRegistry(memory)

    creator = "@Architect"
    worker = "@WorkerAgent"

    # 1. Setup ecosystem
    memory.create_agent(creator, 100.0)
    memory.create_agent(worker, 10.0)

    # Register a GENE with an author
    memory.execute_write("INSERT INTO genes (gene_id, name, author) VALUES (?, ?, ?)",
                       ("core_logic", "Core Logic", creator))

    print(f"Initial State: {worker} balance = 10.0, {creator} balance = 100.0")

    # 2. Execute Tasks
    tasks = [
        {"id": "t1", "feedback": "accept", "warn": 0, "desc": "Perfect Task"},
        {"id": "t2", "feedback": "accept", "warn": 1, "desc": "Risky Task (50% penalty)"},
        {"id": "t3", "feedback": "reject", "warn": 0, "desc": "Failed Task"}
    ]

    for t in tasks:
        print(f"\n[Task {t['id']}] {t['desc']}")
        # Score utility
        utility = scoring.calculate_utility(t['feedback'], 1.0, True, security_warnings=t['warn'])
        print(f"   Utility Score: {utility}")

        # Mint reward
        balance_before = memory.execute_read("SELECT eu_balance FROM agents WHERE agent_id = ?", (worker,))[0]['eu_balance']
        ledger.mint_reward(worker, utility, t['id'])
        balance_after = memory.execute_read("SELECT eu_balance FROM agents WHERE agent_id = ?", (worker,))[0]['eu_balance']
        reward = balance_after - balance_before

        # Distribute Royalty
        ledger.distribute_royalty(t['id'], reward, gene_authors=[creator])

    # 3. Final Balances
    w_final = memory.execute_read("SELECT eu_balance, status FROM agents WHERE agent_id = ?", (worker,))[0]
    c_final = memory.execute_read("SELECT eu_balance, status FROM agents WHERE agent_id = ?", (creator,))[0]

    print("\nFinal State:")
    print(f"   Worker: {w_final['eu_balance']:.4f} EU (Status: {w_final['status']})")
    print(f"   Creator: {c_final['eu_balance']:.4f} EU (Dividends received)")

    # 4. Cleanup
    if os.path.exists(db_path):
        os.remove(db_path)
    print("\n✅ Simulation Complete.")

if __name__ == "__main__":
    run_economic_simulation()
