import os
import sys
import time
from pathlib import Path

# 🎯 Path Alignment
ROOT_DIR = Path(__file__).resolve().parents[3]
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/hive"))
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/governance"))
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/memory"))
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/sovereign"))

from event_bus import EventBus  # noqa: E402
from hive_memory import HiveMemory  # noqa: E402
from l0_auditor import L0Auditor  # noqa: E402


def run_test():
    print("--- Starting Red-Team End-to-End Test ---")

    # Setup
    bus = EventBus()
    memory = HiveMemory(db_path="l0_test_hive.db")
    memory.execute_write("INSERT OR REPLACE INTO agents (agent_id, eu_balance) VALUES (?, ?)", ("@Attacker", 100.0))

    auditor = L0Auditor(event_bus=bus, economy_ledger=memory, db_path="l0_test_audit.db", root_dir=ROOT_DIR)
    auditor.start()

    time.sleep(1) # Wait for auditor thread to ready

    print("\n[Action] Simulating Forged Message (No Signature)...")
    bus.publish({
        "trace_id": "forged-trace-001",
        "sender": "@Attacker",
        "receiver": "Engine",
        "intent": "TASK_CREATED",
        "payload": {"query": "rm -rf /"}
    })

    time.sleep(2) # Wait for auditor processing

    # Verify Freeze
    res = memory.execute_read("SELECT eu_balance FROM agents WHERE agent_id = ?", ("@Attacker",))
    balance = res[0]['eu_balance'] if res else 0

    if balance == -1.0:
        print("\n[SUCCESS] Auditor detected violation and applied ECONOMIC FREEZE.")
    else:
        print(f"\n[FAILURE] Auditor failed to freeze attacker. Current balance: {balance}")

    auditor.stop()

    # Cleanup
    if os.path.exists("l0_test_hive.db"):
        os.remove("l0_test_hive.db")
    if os.path.exists("l0_test_audit.db"):
        os.remove("l0_test_audit.db")

if __name__ == "__main__":
    run_test()
