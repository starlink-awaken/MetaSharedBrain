import os
import sqlite3
import sys
import unittest
from pathlib import Path

# Setup environment
ROOT_DIR = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(ROOT_DIR / "08-infrastructure/02-systems/governance"))

from l0_auditor import L0Auditor  # noqa: E402


class TestL0AuditorLogging(unittest.TestCase):
    def setUp(self):
        self.db_path = "test_l0_audit.db"
        self.auditor = L0Auditor(db_path=self.db_path, root_dir=ROOT_DIR)

    def tearDown(self):
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    def test_activity_logs_table_exists(self):
        """Test that activity_logs table is created."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='activity_logs'")
        table = cursor.fetchone()
        conn.close()
        self.assertIsNotNone(table)

    def test_log_activity_persists_data(self):
        """Test that log_activity method persists activity data to the database."""
        trace_id = "trace-123"
        agent_id = "@TestAgent"
        action = "TEST_ACTION"
        payload = {"key": "value"}

        self.auditor.log_activity(trace_id, agent_id, action, payload)

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM activity_logs WHERE trace_id = ?", (trace_id,))
        row = cursor.fetchone()
        conn.close()

        self.assertIsNotNone(row)
        self.assertEqual(row[1], trace_id)
        self.assertEqual(row[2], agent_id)
        self.assertEqual(row[3], action)
        self.assertIn("value", row[4])

if __name__ == "__main__":
    unittest.main()
