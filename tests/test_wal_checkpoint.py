"""
Unit tests: WAL Checkpoint Utility — wal_checkpoint.py
Tests checkpoint_all() against real temp SQLite databases with WAL mode.
"""

import sqlite3
import sys
from pathlib import Path
from unittest.mock import patch

# Add 10-support/01-scripts to path
sys.path.insert(0, str(Path(__file__).parent.parent / "10-support/01-scripts"))

import wal_checkpoint
from wal_checkpoint import checkpoint_all

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_wal_db(directory: Path, name: str = "test.db") -> Path:
    """Create a real SQLite database with WAL mode enabled in *directory*.

    Returns the Path to the .db file.  A .db-wal sidecar is created by
    opening the database in WAL mode and leaving a write pending so that
    the WAL file is non-empty before the checkpoint runs.
    """
    db_path = directory / name
    con = sqlite3.connect(str(db_path))
    con.execute("PRAGMA journal_mode=WAL")
    con.execute("CREATE TABLE IF NOT EXISTS t (v TEXT)")
    con.execute("INSERT INTO t VALUES ('hello')")
    # Flush to WAL (don't checkpoint yet)
    con.commit()
    con.close()

    # Ensure the -wal sidecar exists by re-opening and leaving a dirty page
    con2 = sqlite3.connect(str(db_path))
    con2.execute("PRAGMA journal_mode=WAL")
    con2.execute("INSERT INTO t VALUES ('world')")
    con2.commit()
    con2.close()

    # Force creation of .db-wal if not already present (SQLite may auto-checkpoint)
    wal_path = db_path.with_suffix(".db-wal")
    if not wal_path.exists():
        wal_path.touch()          # create sentinel so checkpoint_all picks it up

    return db_path


# ---------------------------------------------------------------------------
# Tests for checkpoint_all() with a real temporary ROOT
# ---------------------------------------------------------------------------

class TestCheckpointAllBasic:
    """Tests that checkpoint_all correctly handles WAL files in a temp dir."""

    def test_checkpoint_ok_for_wal_db(self, tmp_path):
        """A WAL-mode database should be successfully checkpointed."""
        _make_wal_db(tmp_path)

        with patch.object(wal_checkpoint, "ROOT", tmp_path):
            results = checkpoint_all(verbose=False)

        assert len(results["ok"]) >= 1
        assert len(results["error"]) == 0

    def test_checkpoint_returns_dict_with_ok_and_error(self, tmp_path):
        """checkpoint_all return value must have 'ok' and 'error' keys."""
        _make_wal_db(tmp_path)

        with patch.object(wal_checkpoint, "ROOT", tmp_path):
            results = checkpoint_all(verbose=False)

        assert "ok" in results
        assert "error" in results

    def test_no_wal_files_means_no_ok(self, tmp_path):
        """A database without a WAL sidecar should not appear in ok list."""
        # Create a plain db (no WAL)
        db_path = tmp_path / "plain.db"
        con = sqlite3.connect(str(db_path))
        con.execute("CREATE TABLE t (v TEXT)")
        con.commit()
        con.close()

        with patch.object(wal_checkpoint, "ROOT", tmp_path):
            results = checkpoint_all(verbose=False)

        assert len(results["ok"]) == 0

    def test_checkpoint_multiple_dbs(self, tmp_path):
        """Multiple WAL databases in the same dir should all be checkpointed."""
        _make_wal_db(tmp_path, "alpha.db")
        _make_wal_db(tmp_path, "beta.db")

        with patch.object(wal_checkpoint, "ROOT", tmp_path):
            results = checkpoint_all(verbose=False)

        assert len(results["ok"]) >= 2

    def test_checkpoint_verbose_prints_output(self, tmp_path, capsys):
        """verbose=True should print a confirmation line per database."""
        _make_wal_db(tmp_path)

        with patch.object(wal_checkpoint, "ROOT", tmp_path):
            checkpoint_all(verbose=True)

        captured = capsys.readouterr()
        assert "✓" in captured.out or ".db" in captured.out

    def test_checkpoint_mode_passive(self, tmp_path):
        """PASSIVE mode should succeed without errors."""
        _make_wal_db(tmp_path)

        with patch.object(wal_checkpoint, "ROOT", tmp_path):
            results = checkpoint_all(mode="PASSIVE", verbose=False)

        assert isinstance(results, dict)

    def test_checkpoint_mode_full(self, tmp_path):
        """FULL mode should succeed without errors."""
        _make_wal_db(tmp_path)

        with patch.object(wal_checkpoint, "ROOT", tmp_path):
            results = checkpoint_all(mode="FULL", verbose=False)

        assert isinstance(results, dict)
        assert len(results["error"]) == 0

    def test_excluded_paths_are_skipped(self, tmp_path):
        """Databases inside excluded directories should not be checkpointed."""
        excluded_dir = tmp_path / "node_modules"
        excluded_dir.mkdir()
        _make_wal_db(excluded_dir, "excluded.db")

        with patch.object(wal_checkpoint, "ROOT", tmp_path):
            results = checkpoint_all(verbose=False)

        ok_names = " ".join(results["ok"])
        assert "excluded" not in ok_names


class TestCheckpointAllErrors:
    """Tests that cover the error path (verbose + silent) in checkpoint_all."""

    def test_checkpoint_error_recorded_on_corrupt_db(self, tmp_path):
        """A corrupt database file should appear in error list, not ok."""
        db_path = tmp_path / "bad.db"
        # Write non-SQLite content so sqlite3 rejects it
        db_path.write_bytes(b"not a sqlite database!")
        wal_path = db_path.with_suffix(".db-wal")
        wal_path.touch()

        with patch.object(wal_checkpoint, "ROOT", tmp_path):
            results = checkpoint_all(verbose=False)

        assert len(results["error"]) >= 1
        assert len(results["ok"]) == 0

    def test_checkpoint_error_verbose_prints_to_stderr(self, tmp_path, capsys):
        """verbose=True should print ✗ to stderr when checkpoint fails."""
        db_path = tmp_path / "bad.db"
        db_path.write_bytes(b"garbage")
        db_path.with_suffix(".db-wal").touch()

        with patch.object(wal_checkpoint, "ROOT", tmp_path):
            checkpoint_all(verbose=True)

        captured = capsys.readouterr()
        assert "✗" in captured.err or "bad.db" in captured.err
