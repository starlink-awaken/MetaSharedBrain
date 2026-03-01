import sys
import unittest
from pathlib import Path

# Add project root and core system paths
ROOT_DIR = Path("/Volumes/Model/Workspace/SharedBrain")
sys.path.append(str(ROOT_DIR))
sys.path.append(str(ROOT_DIR / "04-governance/03-standards"))
sys.path.append(str(ROOT_DIR / "08-infrastructure/03-core/Cost"))
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/matrix"))

# Import dependencies via direct manual load to handle package names
import importlib.util  # noqa: E402


def load_mod(name, path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


ils_mod = load_mod("ils_core", ROOT_DIR / "04-governance/03-standards/ils-core.py")
ils = ils_mod.get_ils()


class TestAestheticEconomy(unittest.TestCase):
    """
    Verify that high-taste code triggers Energy Rebates.
    """

    def test_high_taste_rebate(self):
        print("\n[TEST] Verifying High Taste Rebate...")
        actor = "@Worker-Antigravity"
        initial_balance = ils.ledger.get_balance(actor)

        # 1. Simulate a high-taste successful action (simple class/method symmetry)
        beautiful_code = """
class CoreService:
    def execute(self):
        return True
"""
        ils.finalize_action(actor, "src/core_service.py", "success", beautiful_code)

        new_balance = ils.ledger.get_balance(actor)
        print(f"💰 Balance: {initial_balance} -> {new_balance}")
        self.assertTrue(new_balance > initial_balance)
        print("✅ Rebate applied successfully for beautiful code.")

    def test_low_taste_penalty(self):
        print("\n[TEST] Verifying Low Taste Penalty...")
        actor = "@Worker-Antigravity"
        initial_balance = ils.ledger.get_balance(actor)

        # 2. Simulate low-taste code (extremely long, no symmetry)
        ugly_code = "print('hello world')\n" * 100
        ils.finalize_action(actor, "src/ugly.py", "success", ugly_code)

        new_balance = ils.ledger.get_balance(actor)
        print(f"💸 Balance: {initial_balance} -> {new_balance}")
        self.assertTrue(new_balance < initial_balance)
        print("✅ Penalty applied successfully for ugly code.")


if __name__ == "__main__":
    unittest.main()
