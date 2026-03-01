import os
import sys
from pathlib import Path

# Add project root and governance directories to sys.path
root_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root_dir))
sys.path.insert(0, str(root_dir / "04-governance" / "02-standards"))

# Mock some infrastructure for testing
os.environ["SHAREDBRAIN_INTERRUPT_INT0"] = "0"

from ils_core import get_ils  # noqa: E402


def test_ils_realization():
    ils = get_ils()
    print(f"ILS Version: {ils.version}")

    # 1. God Mode Bypass
    print("\n[Test 1] God Mode Bypass")
    decision = ils.apply_governance("write", {"actor": "@Prime", "target_path": "SOUL.md"})
    print(f"Result: {'PASS' if decision.permitted else 'FAIL'}")
    assert decision.permitted

    # 2. Layer Alignment Enforcement (Worker L3 -> L0 SOUL.md)
    print("\n[Test 2] Layer Alignment Enforcement")
    decision = ils.apply_governance("write", {
        "actor": "@worker-gemini",
        "actor_layer": 3,
        "target_path": str(root_dir / "SOUL.md"),
        "rfc_id": "RFC-TEST-001"
    })
    print(f"Result: {'PASS (Blocked)' if not decision.permitted else 'FAIL (Allowed)'}")
    print(f"Violations: {decision.constraints_violated}")
    assert "S4_layer_violation" in decision.constraints_violated

    # 3. Axiom Trace Enforcement (Missing RFC/Task ID)
    print("\n[Test 3] Axiom Trace Enforcement")
    decision = ils.apply_governance("write", {
        "actor": "@worker-gemini",
        "actor_layer": 4,
        "target_path": str(root_dir / "10-support/temp.log")
    })
    print(f"Result: {'PASS (Blocked)' if not decision.permitted else 'FAIL (Allowed)'}")
    print(f"Violations: {decision.constraints_violated}")
    assert "S1_axiom_violation" in decision.constraints_violated

    # 4. S5 Precedent Warning (Deletion Pattern)
    print("\n[Test 4] S5 Precedent Warning")
    context = {
        "actor": "@worker-gemini",
        "actor_layer": 4,
        "target_path": str(root_dir / "10-support/temp.log"),
        "rfc_id": "RFC-DELETE-TEST",
        "warnings": []
    }
    decision = ils.apply_governance("delete", context)
    print(f"Result: {'PASS (Warned)' if context.get('warnings') else 'FAIL (No Warning)'}")
    if context.get("warnings"):
        for w in context["warnings"]:
            print(f"  Warning: {w}")
    assert any("PRECEDENT_WARNING" in w for w in context.get("warnings", []))

    print("\nAll realization tests completed successfully.")

if __name__ == "__main__":
    try:
        test_ils_realization()
    except Exception as e:
        print(f"Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
