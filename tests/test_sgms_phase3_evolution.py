import os
import sqlite3
import sys
import unittest
from pathlib import Path

# Setup environment
ROOT_DIR = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(ROOT_DIR / "10-support/01-scripts"))

from gov_feedback_learner import GovernanceFeedbackLearner  # noqa: E402


class MockHiveMemory:
    def __init__(self):
        self.writes = []
    def execute_write(self, query, params):
        self.writes.append((query, params))

class TestSGMSPhase3Evolution(unittest.TestCase):
    def setUp(self):
        self.db_path = "test_audit_evo.db"
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("CREATE TABLE audit_logs (details TEXT, violation_type TEXT)")
        # Insert high-risk pattern: same file tampered 3 times
        cursor.execute("INSERT INTO audit_logs (details, violation_type) VALUES ('SOUL.md', 'TAMPER')")
        cursor.execute("INSERT INTO audit_logs (details, violation_type) VALUES ('SOUL.md', 'TAMPER')")
        cursor.execute("INSERT INTO audit_logs (details, violation_type) VALUES ('SOUL.md', 'TAMPER')")
        conn.commit()
        conn.close()

        self.memory = MockHiveMemory()
        self.learner = GovernanceFeedbackLearner(audit_db=self.db_path, hive_memory=self.memory)

    def tearDown(self):
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    def test_learn_from_violations(self):
        """Test that frequent violations trigger GENE generation."""
        genes = self.learner.generate_defensive_genes()

        self.assertEqual(len(genes), 1)
        self.assertIn("SOUL.md", genes[0]['content'])
        self.assertEqual(len(self.memory.writes), 1)
        self.assertEqual(self.memory.writes[0][1][0], "System_Governance")

if __name__ == "__main__":
    unittest.main()
