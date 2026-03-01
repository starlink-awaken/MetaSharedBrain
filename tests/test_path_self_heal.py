"""
Tests for 10-support/01-scripts/path_self_heal.py

Covers: PathSelfHealer init, _process_file (match / no-match),
        dry_run mode (no writes), stats tracking, heal() integration.
"""

import sys
from pathlib import Path
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "10-support" / "01-scripts"))

import path_self_heal  # noqa: E402
from path_self_heal import PathSelfHealer  # noqa: E402

# ---------------------------------------------------------------------------
# Tests: constructor / initial state
# ---------------------------------------------------------------------------

class TestPathSelfHealerInit:
    def test_default_dry_run_is_true(self):
        h = PathSelfHealer()
        assert h.dry_run is True

    def test_dry_run_false(self):
        h = PathSelfHealer(dry_run=False)
        assert h.dry_run is False

    def test_initial_stats(self):
        h = PathSelfHealer()
        assert h.stats == {"scanned": 0, "fixed": 0, "errors": 0}


# ---------------------------------------------------------------------------
# Tests: _process_file — no match
# ---------------------------------------------------------------------------

class TestProcessFileNoMatch:
    def test_increments_scanned(self, tmp_path):
        f = tmp_path / "clean.md"
        f.write_text("No legacy paths here.")
        h = PathSelfHealer(dry_run=True)
        h._process_file(f)
        assert h.stats["scanned"] == 1

    def test_fixed_stays_zero_when_no_match(self, tmp_path):
        f = tmp_path / "clean.md"
        f.write_text("Nothing to replace.")
        h = PathSelfHealer(dry_run=True)
        h._process_file(f)
        assert h.stats["fixed"] == 0

    def test_file_unchanged_when_no_match(self, tmp_path):
        original = "No paths to heal."
        f = tmp_path / "no_change.md"
        f.write_text(original)
        h = PathSelfHealer(dry_run=False)
        h._process_file(f)
        assert f.read_text() == original


# ---------------------------------------------------------------------------
# Tests: _process_file — match found, dry_run=True
# ---------------------------------------------------------------------------

class TestProcessFileDryRun:
    def _file_with_old_path(self, tmp_path: Path) -> Path:
        """Create a file referencing a known legacy path."""
        # Use a path that exists in PATH_MAP; surround with whitespace so the
        # healer's word-boundary regex ((['\"\s]|^)...) matches correctly.
        old_key = next(iter(path_self_heal.PATH_MAP.keys()))
        content = f'see {old_key} for details'
        f = tmp_path / "has_legacy.md"
        f.write_text(content)
        return f, old_key

    def test_dry_run_does_not_write_file(self, tmp_path):
        f, _ = self._file_with_old_path(tmp_path)
        original = f.read_text()
        h = PathSelfHealer(dry_run=True)
        with patch.object(path_self_heal, "ROOT_DIR", tmp_path):
            h._process_file(f)
        assert f.read_text() == original, "dry_run must not write changes"

    def test_dry_run_still_increments_fixed(self, tmp_path):
        f, _ = self._file_with_old_path(tmp_path)
        h = PathSelfHealer(dry_run=True)
        with patch.object(path_self_heal, "ROOT_DIR", tmp_path):
            h._process_file(f)
        assert h.stats["fixed"] == 1

    def test_dry_run_increments_scanned(self, tmp_path):
        f, _ = self._file_with_old_path(tmp_path)
        h = PathSelfHealer(dry_run=True)
        with patch.object(path_self_heal, "ROOT_DIR", tmp_path):
            h._process_file(f)
        assert h.stats["scanned"] == 1


# ---------------------------------------------------------------------------
# Tests: _process_file — match found, dry_run=False
# ---------------------------------------------------------------------------

class TestProcessFileLive:
    def test_live_run_writes_replacement(self, tmp_path):
        old_key = next(iter(path_self_heal.PATH_MAP.keys()))
        new_val = path_self_heal.PATH_MAP[old_key]
        content = f' {old_key} is the path'
        f = tmp_path / "to_fix.md"
        f.write_text(content)
        h = PathSelfHealer(dry_run=False)
        with patch.object(path_self_heal, "ROOT_DIR", tmp_path):
            h._process_file(f)
        result = f.read_text()
        assert new_val in result

    def test_live_run_increments_fixed(self, tmp_path):
        old_key = next(iter(path_self_heal.PATH_MAP.keys()))
        f = tmp_path / "fix_me.md"
        f.write_text(f' {old_key} here')
        h = PathSelfHealer(dry_run=False)
        with patch.object(path_self_heal, "ROOT_DIR", tmp_path):
            h._process_file(f)
        assert h.stats["fixed"] == 1


# ---------------------------------------------------------------------------
# Tests: error handling
# ---------------------------------------------------------------------------

class TestProcessFileErrors:
    def test_unreadable_file_increments_errors(self, tmp_path):
        f = tmp_path / "ghost.md"
        # Don't create the file — reading it will raise
        h = PathSelfHealer(dry_run=True)
        h._process_file(f)
        assert h.stats["errors"] == 1

    def test_errors_does_not_raise(self, tmp_path):
        f = tmp_path / "missing.md"
        h = PathSelfHealer(dry_run=True)
        # Must not raise
        h._process_file(f)


# ---------------------------------------------------------------------------
# Tests: heal() integration (scoped to tmp_path)
# ---------------------------------------------------------------------------

class TestHealIntegration:
    def test_heal_scans_only_given_dir(self, tmp_path):
        """Patch ROOT_DIR so heal() only processes our tmp files."""
        md = tmp_path / "sample.md"
        md.write_text("clean content")
        h = PathSelfHealer(dry_run=True)
        with patch.object(path_self_heal, "ROOT_DIR", tmp_path):
            h.heal()
        assert h.stats["scanned"] >= 1
