import os
import sqlite3
import unittest

from l0_auditor_v2 import L0AuditorV2


class TestL0Auditor(unittest.TestCase):
    def setUp(self):
        self.db_path = "test_l0_audit.db"
        self.auditor = L0AuditorV2(db_path=self.db_path)
        self.auditor.init_db()

    def tearDown(self):
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    def test_db_initialization(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='audit_logs'")
        self.assertIsNotNone(cursor.fetchone())
        conn.close()

    def test_log_violation(self):
        self.auditor.log_violation(
            trace_id="test-trace",
            agent_id="@TestAgent",
            violation_type="SIGNATURE_FAIL",
            action_taken="FREEZE",
            details="Invalid hmac"
        )

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT agent_id, violation_type FROM audit_logs")
        row = cursor.fetchone()
        self.assertEqual(row[0], "@TestAgent")
        self.assertEqual(row[1], "SIGNATURE_FAIL")
        conn.close()

    def test_validate_event_missing_signature(self):
        event = {
            "trace_id": "test-trace-123",
            "sender": "@TestAgent",
            "intent": "TASK_CREATED",
            "payload": {"query": "test query"}
        }
        # Should fail due to missing signature
        self.assertFalse(self.auditor.validate_event(event))

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT violation_type FROM audit_logs WHERE trace_id='test-trace-123'")
        self.assertEqual(cursor.fetchone()[0], "MISSING_SIGNATURE")
        conn.close()

if __name__ == "__main__":
    unittest.main()
