"""
lib/db_lock.py — Advisory locking for SQLite multi-writer scenarios.

Provides a file-based advisory lock (separate .lock file) to serialize
writes across processes when SQLite WAL mode alone is insufficient.

Usage:
    from lib.db_lock import locked_db
    from lib.paths import HIVE_CORE_DB

    with locked_db(HIVE_CORE_DB) as conn:
        conn.execute("INSERT INTO ...")
        conn.commit()  # optional — auto-committed on clean exit
"""
from __future__ import annotations

import fcntl
import os
import sqlite3
import time
from collections.abc import Generator
from contextlib import contextmanager
from pathlib import Path


class AdvisoryLock:
    """File-based advisory lock for cross-process serialization.

    Uses ``fcntl.flock`` on a dedicated ``.lock`` sidecar file so that the
    lock lifetime is fully decoupled from the SQLite database file itself.

    Args:
        lock_path: Path to the lock file (created if absent).
        timeout: Maximum seconds to wait before raising ``TimeoutError``.
    """

    def __init__(self, lock_path: Path, timeout: float = 10.0) -> None:
        self.lock_path: Path = lock_path
        self.timeout: float = timeout
        self._fd: int | None = None

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def acquire(self) -> None:
        """Acquire the advisory lock, blocking up to *timeout* seconds.

        Raises:
            TimeoutError: If the lock cannot be obtained within *timeout*.
        """
        self._fd = os.open(str(self.lock_path), os.O_CREAT | os.O_WRONLY, 0o600)
        deadline = time.monotonic() + self.timeout
        while True:
            try:
                fcntl.flock(self._fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return
            except BlockingIOError:
                if time.monotonic() >= deadline:
                    os.close(self._fd)
                    self._fd = None
                    raise TimeoutError(
                        f"Could not acquire lock {self.lock_path} within {self.timeout}s"
                    ) from None
                time.sleep(0.05)

    def release(self) -> None:
        """Release the advisory lock and close the underlying file descriptor."""
        if self._fd is not None:
            fcntl.flock(self._fd, fcntl.LOCK_UN)
            os.close(self._fd)
            self._fd = None

    # ------------------------------------------------------------------
    # Context-manager protocol
    # ------------------------------------------------------------------

    def __enter__(self) -> AdvisoryLock:
        self.acquire()
        return self

    def __exit__(self, *args: object) -> None:
        self.release()


# ---------------------------------------------------------------------------
# Convenience context manager
# ---------------------------------------------------------------------------


@contextmanager
def locked_db(
    db_path: Path,
    timeout: float = 10.0,
) -> Generator[sqlite3.Connection, None, None]:
    """Acquire advisory lock then yield a WAL-mode SQLite connection.

    The connection is automatically **committed** on a clean exit and
    **rolled back** if an exception propagates.  The advisory lock is
    always released in the ``finally`` block regardless of outcome.

    Args:
        db_path: Path to the SQLite database file.
        timeout: Seconds to wait for both the advisory lock and the SQLite
                 connection timeout.

    Yields:
        An open :class:`sqlite3.Connection` configured for WAL mode.

    Example::

        with locked_db(HIVE_CORE_DB) as conn:
            conn.execute("INSERT INTO events VALUES (?)", ("hello",))
            # auto-committed on exit
    """
    lock_path: Path = db_path.with_suffix(".lock")
    with AdvisoryLock(lock_path, timeout=timeout):
        conn = sqlite3.connect(str(db_path), timeout=timeout)
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA synchronous=NORMAL")
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
