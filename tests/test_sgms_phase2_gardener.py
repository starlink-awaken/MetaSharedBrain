import os
import shutil
import sys
import time
import unittest
from pathlib import Path

# Setup environment
ROOT_DIR = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(ROOT_DIR / "08-infrastructure/02-systems/matrix"))
sys.path.insert(0, str(ROOT_DIR / "04-governance/03-standards"))

from gardener import FileSystemGuardian  # noqa: E402


class TestSGMSPhase2Gardener(unittest.TestCase):
    def setUp(self):
        self.guardian = FileSystemGuardian(dry_run=False)
        self.test_file = ROOT_DIR / "02-heaven/test_shield.md"
        self.test_file.parent.mkdir(parents=True, exist_ok=True)
        self.test_file.write_text("Original content", encoding="utf-8")

    def tearDown(self):
        if self.test_file.exists():
            os.remove(self.test_file)
        # Cleanup quarantine
        shutil.rmtree(ROOT_DIR / ".runtime/quarantine", ignore_errors=True)

    def test_detect_unauthorized_modification(self):
        """Test that the guardian can detect an unauthorized modification to a protected pillar."""
        # 1. Initial scan to establish baseline hashes
        self.guardian.scan()
        # Filter anomalies for our test file
        test_anomalies = [a for a in self.guardian.anomalies if "test_shield.md" in a['path']]
        self.assertEqual(len(test_anomalies), 0)

        # 2. Simulate unauthorized modification
        time.sleep(0.1)
        self.test_file.write_text("TAMPERED CONTENT", encoding="utf-8")

        # 3. Scan again
        self.guardian.scan()

        # 4. Verify integrity breach detected for our test file
        test_anomalies = [a for a in self.guardian.anomalies if a['type'] == "integrity_breach" and "test_shield.md" in a['path']]
        self.assertTrue(len(test_anomalies) > 0)
        self.assertEqual(test_anomalies[0]['reason'], "File content changed without ILS event authorization (Physical Tamper)")

if __name__ == "__main__":
    unittest.main()
