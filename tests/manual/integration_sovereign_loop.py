#!/usr/bin/env python3
import sys
from pathlib import Path

# Setup Paths
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT_DIR))
sys.path.append(str(ROOT_DIR / "04-governance" / "03-standards"))
sys.path.append(str(ROOT_DIR / "08-infrastructure" / "02-systems" / "matrix"))
sys.path.append(str(ROOT_DIR / "08-infrastructure" / "02-systems" / "evolution"))
sys.path.append(str(ROOT_DIR / "08-infrastructure" / "03-core" / "Cost"))

from ils_core import get_ils  # noqa: E402
from memrl_engine import MEMRLEngine  # noqa: E402
from qmd_store import QMDStore  # noqa: E402


def run_test():
    print("--- 1. Initializing Sovereign Loop ---")
    store = QMDStore()
    engine = MEMRLEngine(qmd_store=store)
    ils = get_ils()

    # Ensure Test-Agent exists in ledger
    ils.ledger.apply_rebate("@Test-Agent", 0, "Init")
    initial_balance = ils.ledger.get_balance("@Test-Agent")
    print(f"Initial Balance: {initial_balance} EU")

    print("\n--- 2. Capturing Intent ---")
    intent_id = engine.capture_intent(
        description="Refactor memory modules for high coherence",
        goal="Refactor Memory",
        constraints=["Symmetry > 0.8", "Minimalism > 0.7"]
    )

    print("\n--- 3. Simulating High-Taste Action ---")
    elegant_code = """
class CognitiveModule:
    def process(self, data):
        return data.strip().lower()

class SemanticSymmetry:
    def align(self, a, b):
        return a == b
"""
    # Force finalize_action to trigger rebate
    ils.finalize_action(
        actor="@Test-Agent",
        target="08-infrastructure/02-systems/memory/cognitive_module.py",
        result="success",
        content=elegant_code
    )

    engine.add_experience(
        intent_id=intent_id,
        action="Created CognitiveModule with symmetry",
        result="Success: Code taste score was high.",
        feedback=1.0
    )

    print("\n--- 4. Distilling & Solidifying Gene ---")
    engine.distill_gene(intent_id)

    print("\n--- 5. Verifying Results ---")
    final_balance = ils.ledger.get_balance("@Test-Agent")
    print(f"Final Balance: {final_balance} EU (Rebate: {final_balance - initial_balance})")

    # Check by common gene tag
    results = store.search_by_tags(["gene"])
    if results:
        print(f"SUCCESS: {len(results)} Gene nodes found in memory!")
    else:
        print("FAILURE: Gene not found in memory.")

if __name__ == "__main__":
    run_test()
