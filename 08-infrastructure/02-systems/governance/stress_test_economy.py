import os
import sys
from pathlib import Path

# 🎯 Path Alignment
ROOT_DIR = Path(__file__).resolve().parents[3]
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/governance"))
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/memory"))

from economy import NectarLedger, WelfareManager  # noqa: E402
from hive_memory import HiveMemory  # noqa: E402


def run_stress_test():
    print("--- Starting Economy Metabolic Stress Test ---")

    # Setup
    memory = HiveMemory(db_path="metabolic_test.db")
    ledger = NectarLedger(memory=memory)
    welfare = WelfareManager(ledger=ledger)

    agent_id = "@BurnerAgent"

    # 1. Initialize
    print("\n[1] Initializing Agent...")
    ledger._ensure_agent(agent_id)
    res = memory.execute_read("SELECT eu_balance FROM agents WHERE agent_id = ?", (agent_id,))
    balance = res[0]['eu_balance']
    print(f"    Balance: {balance} EU")

    # 2. Burn EU
    print("\n[2] Burning EU to zero...")
    memory.execute_write("UPDATE agents SET eu_balance = 0.0 WHERE agent_id = ?", (agent_id,))

    # 3. Trigger Auto-Refill (via _ensure_agent)
    print("\n[3] Triggering Auto-Refill check...")
    ledger._ensure_agent(agent_id)
    res = memory.execute_read("SELECT eu_balance FROM agents WHERE agent_id = ?", (agent_id,))
    new_balance = res[0]['eu_balance']
    print(f"    New Balance (Welfare): {new_balance} EU")

    if new_balance == 10.0:
        print("    SUCCESS: Auto-Refill to baseline detected.")
    else:
        print(f"    FAILURE: Unexpected balance {new_balance}")

    # 4. Daily Grant
    print("\n[4] Simulating Daily Grant pulse...")
    welfare.process_daily_grants()
    res = memory.execute_read("SELECT eu_balance FROM agents WHERE agent_id = ?", (agent_id,))
    after_grant = res[0]['eu_balance']
    print(f"    New Balance (After Grant): {after_grant} EU")

    if after_grant == 12.0:
        print("    SUCCESS: Daily grant added.")

    # Cleanup
    memory.close()
    if os.path.exists("metabolic_test.db"):
        os.remove("metabolic_test.db")

if __name__ == "__main__":
    run_stress_test()
