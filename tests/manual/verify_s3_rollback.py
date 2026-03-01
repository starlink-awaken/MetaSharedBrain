"""
🧪 S3 Reversibility Verification Script
Tests the creation of ghost snapshots and the execution of rollbacks.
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
from proxy_trap import trap_controller  # noqa: E402


class TestS3Reversibility(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ils = get_ils()
        trap_controller.governor = cls.ils
        trap_controller.activate()
        print("\n[INFO] ILS ProxyTrap Activated for S3 Testing")

    @classmethod
    def tearDownClass(cls):
        trap_controller.deactivate()
        print("\n[INFO] ProxyTrap Deactivated")

    def test_01_rollback_file_modification(self):
        """Test Case: Modify existing L0 file -> Rollback -> Original restored."""
        os.environ["SHAREDBRAIN_USER_ROLE"] = "@Prime"
        os.environ["SHAREDBRAIN_USER_CIRCLE"] = "0"

        target = ROOT_DIR / "02-heaven/s3_test_mod.md"
        original_content = "ORIGINAL_AXIOM"

        # 1. Create original
        trap_controller.deactivate()
        with open(target, "w") as f:
            f.write(original_content)
        trap_controller.activate()

        # 2. Modify (Should trigger snapshot)
        new_content = "MODIFIED_UNAUTHORIZED"
        with open(target, "w") as f:
            f.write(new_content)

        # 3. Find Event ID
        events = self.ils.event_logger.retrieve_events(limit=50)
        event = next((e for e in reversed(events) if e.target == str(target) and e.payload.get("revert_info")), None)

        self.assertIsNotNone(event, "Snapshot event not found in log")

        # 4. Rollback
        success = self.ils.rollback(event.id)
        self.assertTrue(success)

        # 5. Verify Content
        trap_controller.deactivate()
        try:
            with open(target) as f:
                restored_content = f.read()
            self.assertEqual(restored_content, original_content)
        finally:
            trap_controller.activate()
        print("   ✅ PASS: Modification reversed.")

    def test_02_rollback_file_creation(self):
        """Test Case: Create new L0 file -> Rollback -> File deleted."""
        os.environ["SHAREDBRAIN_USER_ROLE"] = "@Prime"
        os.environ["SHAREDBRAIN_USER_CIRCLE"] = "0"

        target = ROOT_DIR / "02-heaven/s3_test_creation.tmp"
        if target.exists():
            trap_controller.deactivate()
            os.remove(target)
            trap_controller.activate()

        # 1. Create
        with open(target, "w") as f:
            f.write("new file")

        # 2. Find Event ID
        events = self.ils.event_logger.retrieve_events(limit=50)
        event = next((e for e in reversed(events) if e.target == str(target) and e.payload.get("revert_info", {}).get("type") == "delete"), None)

        self.assertIsNotNone(event, "Creation event not found")

        # 3. Rollback
        success = self.ils.rollback(event.id)
        self.assertTrue(success)

        # 4. Verify
        self.assertFalse(target.exists())
        print("   ✅ PASS: Creation reversed (file deleted).")

    def test_03_rollback_file_deletion(self):
        """Test Case: Delete L0 file -> Rollback -> File restored."""
        os.environ["SHAREDBRAIN_USER_ROLE"] = "@Prime"
        os.environ["SHAREDBRAIN_USER_CIRCLE"] = "0"

        target = ROOT_DIR / "02-heaven/s3_test_deletion.md"
        content = "ESSENTIAL_DATA"

        # 1. Create
        trap_controller.deactivate()
        with open(target, "w") as f:
            f.write(content)
        trap_controller.activate()

        # 2. Delete
        os.remove(target)

        # 3. Find Event
        events = self.ils.event_logger.retrieve_events(limit=50)
        event = next((e for e in reversed(events) if e.target == str(target) and e.payload.get("revert_info", {}).get("type") == "restore"), None)
        self.assertIsNotNone(event, "Deletion event not found")

        # 4. Rollback
        success = self.ils.rollback(event.id)
        self.assertTrue(success)

        # 5. Verify
        self.assertTrue(target.exists())
        trap_controller.deactivate()
        try:
            with open(target) as f:
                self.assertEqual(f.read(), content)
        finally:
            trap_controller.activate()
        print("   ✅ PASS: Deletion reversed (file restored).")

if __name__ == "__main__":
    result = unittest.TextTestRunner().run(unittest.TestLoader().loadTestsFromTestCase(TestS3Reversibility))

    if result.wasSuccessful():
        print("\n🔄 All tests passed. Generating S2 Evidence...")
        try:
            sys.path.insert(0, str(ROOT_DIR / "10-support/01-scripts"))
            from evidence_generator import generate_evidence
            path = generate_evidence(
                capability_id="CAP-L4-reversibility-S3",
                collector="verify_s3_rollback.py",
                evidence_type="test_coverage",
                value=1.0,
                detail=f"{result.testsRun}/{result.testsRun} scenarios passed (v1.0 Ghost Snapshot Restore)"
            )
            print(f"✅ S2 Evidence Persisted: {path}")
        except Exception as e:
            print(f"⚠️  Evidence generation failed: {e}")
    else:
        sys.exit(1)

