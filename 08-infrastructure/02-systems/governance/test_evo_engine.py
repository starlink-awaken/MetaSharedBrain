import os
import sqlite3
import unittest

from evo_engine import ViolationClusterer


class TestEvoEngine(unittest.TestCase):
    def setUp(self):
        self.db_path = "test_audit.db"
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE violations (
                id TEXT PRIMARY KEY,
                timestamp TEXT NOT NULL,
                actor TEXT NOT NULL,
                action TEXT NOT NULL,
                target TEXT NOT NULL,
                rule_id TEXT NOT NULL,
                severity TEXT NOT NULL,
                description TEXT
            )
        """)

        # Inject pattern: 3 violations by the same agent on the same target
        for i in range(3):
            cursor.execute(
                "INSERT INTO violations (id, timestamp, actor, action, target, rule_id, severity, description) VALUES (?, datetime('now'), ?, ?, ?, ?, ?, ?)",
                (f"v{i}", "@MaliciousAgent", "write_file", "L0_CONFIG", "RULE_001", "CRITICAL", "Unauthorized access")
            )
        conn.commit()
        conn.close()
        self.clusterer = ViolationClusterer(self.db_path)

    def tearDown(self):
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    def test_cluster_detection(self):
        patterns = self.clusterer.get_recent_patterns()
        self.assertEqual(len(patterns), 1)
        self.assertEqual(patterns[0]['actor'], "@MaliciousAgent")
        self.assertEqual(patterns[0]['occurrence_count'], 3)

if __name__ == "__main__":
    unittest.main()
