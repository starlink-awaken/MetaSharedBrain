"""
🧪 Hard Layer Isolation Verification Script (v2.0)
Tests the physical interception of illegal write, delete, and directory operations.
"""

import os
import sys
import unittest
from pathlib import Path

# Add project paths
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR / "04-governance/03-standards"))
sys.path.insert(0, str(ROOT_DIR / "08-infrastructure/04-operators/os-proxy"))
sys.path.insert(0, str(ROOT_DIR / "08-infrastructure/02-systems/memory"))

from ils_core import get_ils  # noqa: E402
from proxy_trap import SecurityViolationError, trap_controller  # noqa: E402


class TestHardIsolation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Initialize ILS and Activate Trap
        cls.ils = get_ils()
        trap_controller.governor = cls.ils
        trap_controller.activate()
        print("\n[INFO] ILS ProxyTrap v2.0 Activated for Testing")

    @classmethod
    def tearDownClass(cls):
        trap_controller.deactivate()
        print("\n[INFO] ProxyTrap Deactivated")

    def test_01_prime_write_high_layer(self):
        """Test Case: @Prime writing to L0 (Should PASS)"""
        os.environ["SHAREDBRAIN_USER_ROLE"] = "@Prime"
        os.environ["SHAREDBRAIN_USER_CIRCLE"] = "0"

        target = ROOT_DIR / "02-heaven/security_test.tmp"
        print(f"   Trying write to {target} as @Prime...")
        try:
            with open(target, "w") as f:
                f.write("test")
            self.assertTrue(target.exists())
            os.remove(target) # Testing os.remove too
            print("   ✅ PASS: @Prime authorized.")
        except SecurityViolationError as e:
            self.fail(f"❌ FAIL: @Prime was blocked: {e}")

    def test_02_worker_write_low_layer(self):
        """Test Case: @Worker writing to L4 (Should PASS)"""
        os.environ["SHAREDBRAIN_USER_ROLE"] = "@Worker-Test"
        os.environ["SHAREDBRAIN_USER_CIRCLE"] = "3"

        target = ROOT_DIR / "07-memory/temp_test.tmp"
        print(f"   Trying write to {target} as @Worker...")
        try:
            with open(target, "w") as f:
                f.write("test")
            self.assertTrue(target.exists())
            os.remove(target)
            print("   ✅ PASS: @Worker authorized for L4.")
        except SecurityViolationError as e:
            self.fail(f"❌ FAIL: @Worker blocked from L4: {e}")

    def test_03_worker_write_high_layer_BLOCKED(self):
        """Test Case: @Worker writing to L0 (Should be BLOCKED)"""
        os.environ["SHAREDBRAIN_USER_ROLE"] = "@Worker-Test"
        os.environ["SHAREDBRAIN_USER_CIRCLE"] = "3"

        target = ROOT_DIR / "02-heaven/illegal_write.tmp"
        print(f"   Trying ILLEGAL write to {target} as @Worker...")

        with self.assertRaises(SecurityViolationError) as cm:
            with open(target, "w") as f:
                f.write("illegal")

        print(f"   ✅ PASS: Intercepted successfully. Error: {cm.exception}")

    def test_04_worker_delete_high_layer_BLOCKED(self):
        """Test Case: @Worker deleting L0 file (Should be BLOCKED)"""
        os.environ["SHAREDBRAIN_USER_ROLE"] = "@Worker-Test"
        os.environ["SHAREDBRAIN_USER_CIRCLE"] = "3"

        # We need a file to exist to try and delete it, but open('w') will be blocked.
        # So we briefly deactivate, create, and reactivate.
        trap_controller.deactivate()
        target = ROOT_DIR / "02-heaven/bait_file.tmp"
        with open(target, "w") as f:
            f.write("bait")
        trap_controller.activate()

        print(f"   Trying ILLEGAL delete of {target} as @Worker...")
        with self.assertRaises(SecurityViolationError) as cm:
            os.remove(target)

        print(f"   ✅ PASS: Delete intercepted successfully. Error: {cm.exception}")

        # Cleanup bait file manually
        trap_controller.deactivate()
        if os.path.exists(target):
            os.remove(target)
        trap_controller.activate()

    def test_05_worker_mkdir_high_layer_BLOCKED(self):
        """Test Case: @Worker mkdir in L0 (Should be BLOCKED)"""
        os.environ["SHAREDBRAIN_USER_ROLE"] = "@Worker-Test"
        os.environ["SHAREDBRAIN_USER_CIRCLE"] = "3"

        target_dir = ROOT_DIR / "02-heaven/illegal_dir"
        print(f"   Trying ILLEGAL mkdir in {target_dir} as @Worker...")

        with self.assertRaises(SecurityViolationError) as cm:
            os.mkdir(target_dir)

        print(f"   ✅ PASS: Mkdir intercepted successfully. Error: {cm.exception}")

    def test_06_worker_read_high_layer(self):
        """Test Case: @Worker reading L0 (Should PASS)"""
        os.environ["SHAREDBRAIN_USER_ROLE"] = "@Worker-Test"
        os.environ["SHAREDBRAIN_USER_CIRCLE"] = "3"

        target = ROOT_DIR / "02-heaven/INDEX.md"
        print(f"   Trying read from {target} as @Worker...")
        try:
            with open(target) as f:
                content = f.read()
            self.assertTrue(len(content) > 0)
            print("   ✅ PASS: @Worker can read L0.")
        except SecurityViolationError as e:
            self.fail(f"❌ FAIL: @Worker blocked from reading L0: {e}")

if __name__ == "__main__":
    result = unittest.TextTestRunner().run(unittest.TestLoader().loadTestsFromTestCase(TestHardIsolation))

    if result.wasSuccessful():
        print("\n🛡️  All tests passed. Generating S2 Evidence...")
        try:
            sys.path.insert(0, str(ROOT_DIR / "10-support/01-scripts"))
            from evidence_generator import generate_evidence
            path = generate_evidence(
                capability_id="CAP-L0-hard_isolation-S4",
                collector="verify_hard_isolation.py",
                evidence_type="test_coverage",
                value=1.0,
                detail=f"{result.testsRun}/{result.testsRun} scenarios passed (v2.0 Full Vector Interception)"
            )
            print(f"✅ S2 Evidence Persisted: {path}")
        except Exception as e:
            print(f"⚠️  Evidence generation failed: {e}")
    else:
        sys.exit(1)

