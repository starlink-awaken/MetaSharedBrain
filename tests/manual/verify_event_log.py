"""
Test for EventLogManager
Tests initialization, append_event, SQLite verification, and Git sync attempts.
"""

import json
import os
import sqlite3
import sys
import tempfile
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

# Add system path
sys.path.insert(0, str(Path(__file__).parent.parent / "08-infrastructure/02-systems/memory"))

try:
    from event_log import EventLogManager
except ImportError:
    pytest.skip("EventLogManager not available", allow_module_level=True)


class TestEventLogManager:
    """Test suite for EventLogManager."""

    def test_append_event_and_verification(self):
        """Test appending an event and verifying SQLite and Git sync."""
        with tempfile.TemporaryDirectory() as temp_dir:
            db_path = os.path.join(temp_dir, "test_event_log.db")
            audit_dir = os.path.join(temp_dir, "audit")

            with patch('event_log.subprocess.run') as mock_run:
                # Mock subprocess.run for git operations
                mock_run.return_value = MagicMock(returncode=0, stdout='abcd12345678\n')

                # Initialize manager
                manager = EventLogManager(db_path=db_path, audit_dir=audit_dir)

                # Append event
                event_id = manager.append_event("test_event", {"key": "value"})

                # Verify SQLite has the record
                with sqlite3.connect(db_path) as conn:
                    cursor = conn.execute(
                        "SELECT id, timestamp, type, payload, status, git_status, vector_status FROM events WHERE id = ?",
                        (event_id,)
                    )
                    row = cursor.fetchone()
                    assert row is not None, "Event not found in SQLite"
                    assert row[0] == event_id, "Event ID mismatch"
                    assert row[2] == "test_event", "Event type mismatch"
                    assert json.loads(row[3]) == {"key": "value"}, "Payload mismatch"
                    assert row[4] == "synced", "Overall status not synced"
                    assert row[5] == "synced", "Git status not synced"
                    assert row[6] == "synced", "Vector status not synced"

                # Verify Git sync attempts
                # Check that subprocess.run was called for git operations
                # _init_git_repo: git init, config email, config name (3 calls)
                # _sync_event_to_git: git add, commit, rev-parse (3 calls)
                # Total at least 6 calls
                assert mock_run.call_count >= 6, f"Expected at least 6 subprocess calls, got {mock_run.call_count}"

                # Check for specific git commands
                calls = mock_run.call_args_list
                git_add_calls = [call for call in calls if len(call[0]) > 0 and 'git' in str(call[0][0]) and 'add' in str(call[0][0])]
                assert len(git_add_calls) >= 1, "Git add not called"

                git_commit_calls = [call for call in calls if len(call[0]) > 0 and 'git' in str(call[0][0]) and 'commit' in str(call[0][0])]
                assert len(git_commit_calls) >= 1, "Git commit not called"

                git_rev_parse_calls = [call for call in calls if len(call[0]) > 0 and 'git' in str(call[0][0]) and 'rev-parse' in str(call[0][0])]
                assert len(git_rev_parse_calls) >= 1, "Git rev-parse not called"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
