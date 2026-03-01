import shutil
import sys
import unittest
from pathlib import Path

# Setup environment
ROOT_DIR = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(ROOT_DIR / "10-support/01-scripts"))

# We will create the engine class soon
try:
    from auto_repair_engine import AutoRepairEngine
except ImportError:
    # Placeholder for TDD
    AutoRepairEngine = None

class TestSGMSPhase3Repair(unittest.TestCase):
    def setUp(self):
        self.test_area = ROOT_DIR / "tests/repair_sandbox"
        self.test_area.mkdir(parents=True, exist_ok=True)

        # 1. Create a file with naming violation
        self.bad_file = self.test_area / "Bad_Naming_File.md"
        self.bad_file.write_text("# Bad Naming Content", encoding="utf-8")

        # 2. Create a file that refers to it
        self.referring_file = self.test_area / "referring.md"
        self.referring_file.write_text("[Link](Bad_Naming_File.md)", encoding="utf-8")

        # 3. Create a broken link
        self.broken_file = self.test_area / "broken.md"
        self.broken_file.write_text("[Broken](non_existent.md)", encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.test_area, ignore_errors=True)

    def test_rename_and_update_references(self):
        """Test that the engine renames files to kebab-case and updates all links."""
        engine = AutoRepairEngine(root_dir=self.test_area)

        # Execute naming repair
        engine.repair_naming()

        # Check if file was renamed
        expected_path = self.test_area / "bad-naming-file.md"
        self.assertTrue(expected_path.exists())
        self.assertFalse(self.bad_file.exists())

        # Check if reference was updated
        updated_content = self.referring_file.read_text(encoding="utf-8")
        self.assertIn("(bad-naming-file.md)", updated_content)

    def test_heal_broken_links(self):
        """Test that the engine heals broken links when the file exists elsewhere."""
        # Create the missing file in a different subfolder
        other_dir = self.test_area / "subdir"
        other_dir.mkdir()
        target_file = other_dir / "non_existent.md"
        target_file.write_text("Found me!", encoding="utf-8")

        engine = AutoRepairEngine(root_dir=self.test_area)
        engine.repair_links()

        # Check if broken link was fixed to use relative path
        updated_content = self.broken_file.read_text(encoding="utf-8")
        self.assertIn("(subdir/non_existent.md)", updated_content)

if __name__ == "__main__":
    unittest.main()
