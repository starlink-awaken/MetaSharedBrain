import sys
from pathlib import Path

# 🎯 Path Alignment
ROOT_DIR = Path(__file__).resolve().parents[3]
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/governance"))

from evo_engine import DynamicInterceptor  # noqa: E402


def test_autonomy_judgement():
    print("--- Testing Evo-Loop Autonomy Judgement ---")
    interceptor = DynamicInterceptor(ROOT_DIR)

    # Scenario 1: Delegated authority
    res1 = interceptor.judge_autonomy("GENE_PATCH", "MEDIUM", is_delegated=True)
    print(f"   Scenario 1 (Delegated): Result = {res1}")
    assert res1 == "AUTO_APPLY"

    # Scenario 2: Critical survival threat (No delegation)
    res2 = interceptor.judge_autonomy("SECURITY_PATCH", "CRITICAL", is_delegated=False)
    print(f"   Scenario 2 (Survival): Result = {res2}")
    assert res2 == "AUTO_PATCH"

    # Scenario 3: Standard refactor
    res3 = interceptor.judge_autonomy("OPTIMIZATION", "LOW", is_delegated=False)
    print(f"   Scenario 3 (Standard): Result = {res3}")
    assert res3 == "WAIT_APPROVAL"

    print("✅ SUCCESS: Autonomy protocols verified.")

if __name__ == "__main__":
    test_autonomy_judgement()
