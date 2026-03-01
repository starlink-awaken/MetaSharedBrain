"""
tests/test_db_lock.py — Tests for lib/db_lock.py advisory locking.

Covers:
  - AdvisoryLock basic acquire/release
  - AdvisoryLock context-manager protocol
  - locked_db yields a valid sqlite3.Connection
  - Two sequential locked_db calls on the same DB
  - TimeoutError when lock is already held (threaded)
  - Auto-commit on clean exit from locked_db
  - Auto-rollback on exception inside locked_db
  - WAL mode is configured by locked_db
"""
from __future__ import annotations

import importlib.util
import sqlite3
import sys
import threading
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parent.parent

# Load lib/db_lock.py directly to avoid package-resolution shadowing by
# 10-support/01-scripts/lib/ (which shadows the repo-root lib/ package).
_spec = importlib.util.spec_from_file_location("lib.db_lock", _ROOT / "lib" / "db_lock.py")
_db_lock_mod = importlib.util.module_from_spec(_spec)
sys.modules.setdefault("lib.db_lock", _db_lock_mod)
_spec.loader.exec_module(_db_lock_mod)  # type: ignore[union-attr]

AdvisoryLock = _db_lock_mod.AdvisoryLock
locked_db = _db_lock_mod.locked_db

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _lock_path(tmp_path: Path, name: str = "test.lock") -> Path:
    return tmp_path / name


def _db_path(tmp_path: Path, name: str = "test.db") -> Path:
    return tmp_path / name


# ---------------------------------------------------------------------------
# AdvisoryLock tests
# ---------------------------------------------------------------------------


class TestAdvisoryLockBasic:
    def test_acquire_creates_lock_file(self, tmp_path: Path) -> None:
        """acquire() creates the .lock file if it doesn't exist."""
        lp = _lock_path(tmp_path)
        lock = AdvisoryLock(lp)
        try:
            lock.acquire()
            assert lp.exists(), "Lock file should be created on acquire()"
        finally:
            lock.release()

    def test_acquire_release_cycle(self, tmp_path: Path) -> None:
        """Lock can be acquired and released without error."""
        lock = AdvisoryLock(_lock_path(tmp_path))
        lock.acquire()          # should not raise
        lock.release()          # should not raise
        # fd should be None after release
        assert lock._fd is None

    def test_release_idempotent(self, tmp_path: Path) -> None:
        """Calling release() twice does not raise."""
        lock = AdvisoryLock(_lock_path(tmp_path))
        lock.acquire()
        lock.release()
        lock.release()          # second release — no error

    def test_context_manager_acquires_and_releases(self, tmp_path: Path) -> None:
        """Context-manager protocol acquires on enter and releases on exit."""
        lp = _lock_path(tmp_path)
        lock = AdvisoryLock(lp)
        with lock:
            assert lock._fd is not None, "fd should be open inside context"
        assert lock._fd is None, "fd should be closed after context exit"

    def test_context_manager_releases_on_exception(self, tmp_path: Path) -> None:
        """Lock is released even when an exception propagates."""
        lp = _lock_path(tmp_path)
        lock = AdvisoryLock(lp)
        with pytest.raises(ValueError):
            with lock:
                raise ValueError("intentional error")
        assert lock._fd is None

    def test_sequential_locks_same_path(self, tmp_path: Path) -> None:
        """Two sequential acquire/release cycles on the same path both succeed."""
        lp = _lock_path(tmp_path)
        for _ in range(2):
            lock = AdvisoryLock(lp)
            lock.acquire()
            lock.release()

    def test_timeout_when_lock_held_by_thread(self, tmp_path: Path) -> None:
        """TimeoutError is raised when a separate thread holds the lock."""
        lp = _lock_path(tmp_path)

        holder = AdvisoryLock(lp)
        holder.acquire()

        acquired = threading.Event()
        timed_out = threading.Event()

        def try_acquire() -> None:
            try:
                AdvisoryLock(lp, timeout=0.3).acquire()
                acquired.set()
            except TimeoutError:
                timed_out.set()

        t = threading.Thread(target=try_acquire, daemon=True)
        t.start()
        t.join(timeout=2.0)

        holder.release()

        assert timed_out.is_set(), "Should have raised TimeoutError"
        assert not acquired.is_set(), "Lock should NOT have been acquired"


# ---------------------------------------------------------------------------
# locked_db tests
# ---------------------------------------------------------------------------


class TestLockedDb:
    def test_yields_sqlite_connection(self, tmp_path: Path) -> None:
        """locked_db yields a valid sqlite3.Connection object."""
        db = _db_path(tmp_path)
        with locked_db(db) as conn:
            assert isinstance(conn, sqlite3.Connection)

    def test_wal_mode_is_set(self, tmp_path: Path) -> None:
        """locked_db configures WAL journal mode on the connection."""
        db = _db_path(tmp_path)
        with locked_db(db) as conn:
            row = conn.execute("PRAGMA journal_mode").fetchone()
            assert row[0] == "wal", f"Expected WAL, got {row[0]}"

    def test_auto_commit_on_clean_exit(self, tmp_path: Path) -> None:
        """Data written inside locked_db is committed after the block exits."""
        db = _db_path(tmp_path)
        # Write data
        with locked_db(db) as conn:
            conn.execute("CREATE TABLE t (x INTEGER)")
            conn.execute("INSERT INTO t VALUES (42)")
            # No explicit commit — auto-commit on exit

        # Verify data persists in a new connection
        verify = sqlite3.connect(str(db))
        row = verify.execute("SELECT x FROM t").fetchone()
        verify.close()
        assert row is not None and row[0] == 42

    def test_auto_rollback_on_exception(self, tmp_path: Path) -> None:
        """Exception inside locked_db rolls back the transaction."""
        db = _db_path(tmp_path)
        # Pre-create the table
        setup = sqlite3.connect(str(db))
        setup.execute("CREATE TABLE t (x INTEGER)")
        setup.commit()
        setup.close()

        with pytest.raises(RuntimeError):
            with locked_db(db) as conn:
                conn.execute("INSERT INTO t VALUES (99)")
                raise RuntimeError("simulated failure")

        verify = sqlite3.connect(str(db))
        row = verify.execute("SELECT x FROM t WHERE x=99").fetchone()
        verify.close()
        assert row is None, "Rolled-back INSERT should not persist"

    def test_sequential_locked_db_calls(self, tmp_path: Path) -> None:
        """Two sequential locked_db context managers on the same DB both work."""
        db = _db_path(tmp_path)
        with locked_db(db) as conn:
            conn.execute("CREATE TABLE t (x INTEGER)")
            conn.execute("INSERT INTO t VALUES (1)")

        with locked_db(db) as conn:
            conn.execute("INSERT INTO t VALUES (2)")

        verify = sqlite3.connect(str(db))
        rows = verify.execute("SELECT x FROM t ORDER BY x").fetchall()
        verify.close()
        assert [r[0] for r in rows] == [1, 2]

    def test_lock_file_created_alongside_db(self, tmp_path: Path) -> None:
        """locked_db creates a sidecar .lock file next to the DB."""
        db = _db_path(tmp_path, "mydb.db")
        with locked_db(db):
            # The lock file should exist while the lock is held
            lock_file = db.with_suffix(".lock")
            assert lock_file.exists(), ".lock sidecar file should exist during lock"

    def test_connection_closed_after_context(self, tmp_path: Path) -> None:
        """The connection object is unusable (closed) after locked_db exits."""
        db = _db_path(tmp_path)
        with locked_db(db) as conn:
            conn.execute("CREATE TABLE t (x INTEGER)")

        with pytest.raises(sqlite3.ProgrammingError):
            # Accessing a closed connection should raise ProgrammingError
            conn.execute("SELECT 1")
