import os
import sys
import unittest

# Add project root to path
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../"))
sys.path.append(ROOT_DIR)

# Import dependencies directly
import importlib.util  # noqa: E402

# Load Allocator
alloc_spec = importlib.util.spec_from_file_location(
    "allocator", os.path.join(ROOT_DIR, "06-context/30-areas/automation/allocator.py")
)
allocator_module = importlib.util.module_from_spec(alloc_spec)
alloc_spec.loader.exec_module(allocator_module)
WorkerAllocator = allocator_module.WorkerAllocator


class TestWorkerAllocator(unittest.TestCase):
    """
    Verify Worker Allocator dynamic assignment.
    """

    def setUp(self):
        self.hive_path = os.path.join(ROOT_DIR, "08-infrastructure/01-hive")
        self.allocator = WorkerAllocator(self.hive_path)

    def test_allocate_rfc_specialist(self):
        """
        Scenario: Allocating an RFC task.
        Expected: Prefers RFC specialists (claude, open-code, trae).
        """
        print("\n[TEST] Verifying RFC Specialist Allocation...")
        # Mock available workers to include one specialist
        with unittest.mock.patch.object(
            self.allocator, "get_available_workers", return_value=["claude", "bot-1"]
        ):
            worker = self.allocator.allocate("rfc-update")
            self.assertEqual(worker, "claude")
            print(f"✅ RFC task allocated to specialist: {worker}")

    def test_allocate_code_specialist(self):
        """
        Scenario: Allocating a code task.
        Expected: Prefers code specialists (antigravity, codex, qwen).
        """
        print("\n[TEST] Verifying Code Specialist Allocation...")
        with unittest.mock.patch.object(
            self.allocator, "get_available_workers", return_value=["antigravity", "bot-1"]
        ):
            worker = self.allocator.allocate("fix-bug")
            self.assertEqual(worker, "antigravity")
            print(f"✅ Code task allocated to specialist: {worker}")

    def test_fallback_to_general_pool(self):
        """
        Scenario: No specialists available.
        Expected: Falls back to general pool.
        """
        print("\n[TEST] Verifying Fallback Allocation...")
        with unittest.mock.patch.object(
            self.allocator, "get_available_workers", return_value=["bot-1", "bot-2"]
        ):
            worker = self.allocator.allocate("unknown-task")
            self.assertIn(worker, ["bot-1", "bot-2"])
            print(f"✅ General task allocated to pool worker: {worker}")


if __name__ == "__main__":
    unittest.main()
