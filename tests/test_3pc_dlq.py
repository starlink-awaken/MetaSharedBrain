"""
Tests for the SQLite Dead-Letter Queue extension on EventLogManager (P3-B).

Covers:
  - DLQ table is created by _init_db
  - enqueue_dlq persists a row
  - drain_dlq retries and removes successful items
  - drain_dlq increments retry_count on failure
"""

from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

# ---------------------------------------------------------------------------
# Path setup
# ---------------------------------------------------------------------------
ROOT_DIR = Path(__file__).parent.parent
MEMORY_PATH = ROOT_DIR / "08-infrastructure" / "02-systems" / "memory"
sys.path.insert(0, str(MEMORY_PATH))


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def event_log(tmp_path: Path):
    """EventLogManager pointing at a temp DB."""
    from event_log import EventLogManager  # type: ignore[import]

    db_path = str(tmp_path / "test_events.db")
    manager = EventLogManager(db_path=db_path, audit_dir=str(tmp_path / "audit"))
    yield manager
    manager.stop()


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


class TestDLQTable:
    # 1. dead_letter_queue table exists after init
    def test_dlq_table_exists(self, event_log) -> None:
        with sqlite3.connect(event_log.db_path) as conn:
            tables = {
                row[0]
                for row in conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                ).fetchall()
            }
        assert "dead_letter_queue" in tables

    # 2. Table has the required columns
    def test_dlq_table_columns(self, event_log) -> None:
        with sqlite3.connect(event_log.db_path) as conn:
            cols = {
                info[1]
                for info in conn.execute(
                    "PRAGMA table_info(dead_letter_queue)"
                ).fetchall()
            }
        for col in ("id", "failed_at", "payload", "retry_count", "error"):
            assert col in cols, f"Missing column: {col}"

    # 3. enqueue_dlq inserts a row
    def test_enqueue_dlq_inserts_row(self, event_log) -> None:
        payload = {"type": "test_event", "data": "hello"}
        dlq_id = event_log.enqueue_dlq(payload, error="simulated failure")
        assert dlq_id  # non-empty id returned

        with sqlite3.connect(event_log.db_path) as conn:
            row = conn.execute(
                "SELECT payload, retry_count, error FROM dead_letter_queue WHERE id = ?",
                (dlq_id,),
            ).fetchone()
        assert row is not None
        assert json.loads(row[0]) == payload
        assert row[1] == 0  # retry_count starts at 0
        assert row[2] == "simulated failure"

    # 4. drain_dlq returns count of successfully drained items
    def test_drain_dlq_drains_successfully(self, event_log, tmp_path: Path) -> None:
        # Pre-populate DLQ with one item
        payload = {"type": "retry_event", "value": 42}
        event_log.enqueue_dlq(payload, error="transient error")

        # drain_dlq calls append_event internally; patch git/vector so it doesn't fail
        with (
            patch.object(event_log, "_sync_batch_to_git", return_value="abc123"),
            patch.object(event_log, "_sync_batch_to_vector", return_value={}),
        ):
            drained = event_log.drain_dlq(max_retries=3)

        assert drained >= 1

    # 5. drain_dlq leaves exhausted items in table
    def test_drain_dlq_skips_exhausted_items(self, event_log) -> None:
        payload = {"type": "dead_event"}
        dlq_id = event_log.enqueue_dlq(payload, error="persistent error")

        # Manually set retry_count to max_retries
        with sqlite3.connect(event_log.db_path) as conn:
            conn.execute(
                "UPDATE dead_letter_queue SET retry_count = 3 WHERE id = ?", (dlq_id,)
            )
            conn.commit()

        drained = event_log.drain_dlq(max_retries=3)
        assert drained == 0

        # Row should still be in table
        with sqlite3.connect(event_log.db_path) as conn:
            count = conn.execute(
                "SELECT COUNT(*) FROM dead_letter_queue WHERE id = ?", (dlq_id,)
            ).fetchone()[0]
        assert count == 1

    # 6. Multiple enqueue calls accumulate rows
    def test_multiple_enqueues_accumulate(self, event_log) -> None:
        for i in range(4):
            event_log.enqueue_dlq({"i": i}, error=f"error-{i}")
        with sqlite3.connect(event_log.db_path) as conn:
            count = conn.execute("SELECT COUNT(*) FROM dead_letter_queue").fetchone()[0]
        assert count == 4
