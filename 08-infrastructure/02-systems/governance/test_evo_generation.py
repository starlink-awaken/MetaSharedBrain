import sys
from pathlib import Path

# 🎯 Path Alignment
ROOT_DIR = Path(__file__).resolve().parents[3]
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/memory"))
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/cortex"))
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/governance"))

from evo_engine import AutoRfcGenerator, PatternAnalyzer  # noqa: E402
from gene_registry import GeneRegistry  # noqa: E402
from hive_memory import HiveMemory  # noqa: E402


def test_generation_loop():
    print("--- Testing Evo-Loop Generation Loop ---")
    memory = HiveMemory(db_path="evo_test.db")
    memory.init_db()
    registry = GeneRegistry(memory)
    analyzer = PatternAnalyzer()
    generator = AutoRfcGenerator(registry)

    # 1. Simulate a detected pattern
    pattern = {
        "actor": "@RogueAgent",
        "action": "bypass_sandbox",
        "target": "L0_CORE",
        "occurrence_count": 7,
        "rule_id": "SEC_001"
    }

    # 2. Analyze
    threat = analyzer.analyze_pattern(pattern)
    print(f"   Analysis: Level {threat['level']} threat identified.")

    # 3. Generate
    gene_id = generator.generate_defensive_gene(threat)

    # 4. Verify in registry
    fragments = registry.get_gene_content(gene_id)
    print(f"   Verification: Fragments found: {list(fragments.keys())}")

    if "intercept" in fragments:
        print("✅ SUCCESS: Auto-defense logic generated and verified.")
    else:
        print("❌ FAILURE: Fragment missing.")

    import os
    memory.close()
    if os.path.exists("evo_test.db"):
        os.remove("evo_test.db")

if __name__ == "__main__":
    test_generation_loop()
