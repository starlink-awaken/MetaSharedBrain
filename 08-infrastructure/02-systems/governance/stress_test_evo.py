import os
import sqlite3
import sys
from pathlib import Path

# 🎯 Path Alignment
ROOT_DIR = Path(__file__).resolve().parents[3]
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/memory"))
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/cortex"))
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/governance"))

from evo_engine import (  # noqa: E402
    AutoRfcGenerator,
    PatternAnalyzer,
    RuleReversibilityLog,
    ViolationClusterer,
)
from gene_registry import GeneRegistry  # noqa: E402
from hive_memory import HiveMemory  # noqa: E402


def run_self_heal_stress_test():
    print("--- Starting Evo-Loop Self-Heal Stress Test ---")

    # 0. Cleanup
    for f in ["stress_audit.db", "stress_memory.db"]:
        if os.path.exists(f):
            os.remove(f)

    # 1. Setup Mock Audit DB
    db_path = "stress_audit.db"
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS violations (id TEXT PRIMARY KEY, timestamp TEXT, actor TEXT, action TEXT, target TEXT, rule_id TEXT, severity TEXT, description TEXT)")

    # Inject 10 violations (High Threat)
    for i in range(10):
        cursor.execute("INSERT INTO violations (id, timestamp, actor, action, target, rule_id, severity, description) VALUES (?, datetime('now'), ?, ?, ?, ?, ?, ?)",
                       (f"sv{i}", '@HackerAgent', 'network_access', 'EXTERNAL_URL', 'SEC_002', 'CRITICAL', 'Persistent egress attempt'))
    conn.commit()
    conn.close()

    # 2. Setup Memory & Engines
    memory = HiveMemory(db_path="stress_memory.db")
    memory.init_db()
    registry = GeneRegistry(memory)
    clusterer = ViolationClusterer(db_path)
    analyzer = PatternAnalyzer()
    generator = AutoRfcGenerator(registry)
    rev_log = RuleReversibilityLog(memory)

    # 3. Execution Cycle
    print("[Cycle] Running diagnostic cycle...")
    patterns = clusterer.get_recent_patterns()
    if patterns:
        pattern = patterns[0]
        print(f"[Cycle] Detected {pattern['occurrence_count']} violations by {pattern['actor']}.")

        threat = analyzer.analyze_pattern(pattern)
        gene_id = generator.generate_defensive_gene(threat)
        rev_log.record_change(gene_id, "apply_patch", "stress-trace-999")

    # 4. Final Validation
    print("\n--- Validation ---")
    fragments = registry.get_gene_content(gene_id)
    print(f"   Registered Logic: {fragments.get('intercept')}")

    res = memory.execute_read("SELECT action FROM economy_logs WHERE agent_id = '@EvoLoop'")
    print(f"   Ledger Records: {[r['action'] for r in res]}")

    if "RULE_APPLY_PATCH" in [r['action'] for r in res]:
        print("✅ SUCCESS: Evo-Loop closed the gap and recorded the action.")
    else:
        print("❌ FAILURE: Action not recorded in ledger.")

    # Cleanup
    memory.close()
    for f in ["stress_audit.db", "stress_memory.db"]:
        if os.path.exists(f):
            os.remove(f)

if __name__ == "__main__":
    run_self_heal_stress_test()
