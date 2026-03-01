"""
Tests for 10-support/01-scripts/output_governance.py

Covers: ensure_structure, migrate_root_files, migrate_legacy_folders, main
All file-system operations use tmp_path to avoid touching the real repo.
"""

import sys
from pathlib import Path
from unittest.mock import patch

# Resolve repo root and add scripts dir to path
REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "10-support" / "01-scripts"))

import output_governance  # noqa: E402

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_output_dir(tmp_path: Path) -> Path:
    """Create a minimal fake OUTPUT_DIR and patch the module."""
    out = tmp_path / "09-output"
    out.mkdir()
    return out


# ---------------------------------------------------------------------------
# Tests: ensure_structure
# ---------------------------------------------------------------------------

class TestEnsureStructure:
    """Verify that ensure_structure creates the expected folder tree."""

    def test_creates_main_directories(self, tmp_path):
        out = _make_output_dir(tmp_path)
        with patch.object(output_governance, "OUTPUT_DIR", out):
            output_governance.ensure_structure()
        for main in ["01-reports", "02-archives", "03-releases"]:
            assert (out / main).is_dir(), f"{main} should exist"

    def test_creates_sub_directories(self, tmp_path):
        out = _make_output_dir(tmp_path)
        with patch.object(output_governance, "OUTPUT_DIR", out):
            output_governance.ensure_structure()
        expected = [
            "01-reports/active",
            "01-reports/audit",
            "01-reports/project",
            "02-archives/by-year",
            "02-archives/superseded",
            "02-archives/backups",
            "02-archives/visuals",
            "03-releases/manuals",
        ]
        for rel in expected:
            assert (out / rel).is_dir(), f"{rel} should exist"

    def test_idempotent_on_second_call(self, tmp_path):
        out = _make_output_dir(tmp_path)
        with patch.object(output_governance, "OUTPUT_DIR", out):
            output_governance.ensure_structure()
            # Second call should not raise
            output_governance.ensure_structure()
        assert (out / "01-reports" / "active").is_dir()


# ---------------------------------------------------------------------------
# Tests: migrate_root_files
# ---------------------------------------------------------------------------

class TestMigrateRootFiles:
    """Verify that migrate_root_files moves .md files to the right place."""

    def _setup(self, tmp_path: Path):
        out = _make_output_dir(tmp_path)
        # Create the deep target directories that the function hard-codes
        (out / "01-09-output" / "01-reports" / "active").mkdir(parents=True, exist_ok=True)
        (out / "01-09-output" / "01-reports" / "audit").mkdir(parents=True, exist_ok=True)
        return out

    def test_skips_INDEX_md(self, tmp_path):
        out = self._setup(tmp_path)
        index = out / "INDEX.md"
        index.write_text("index content")
        with patch.object(output_governance, "OUTPUT_DIR", out):
            output_governance.migrate_root_files()
        # INDEX.md must stay in place
        assert index.exists()

    def test_skips_AGENTS_md(self, tmp_path):
        out = self._setup(tmp_path)
        agents = out / "AGENTS.md"
        agents.write_text("agents content")
        with patch.object(output_governance, "OUTPUT_DIR", out):
            output_governance.migrate_root_files()
        assert agents.exists()

    def test_moves_regular_md_to_active(self, tmp_path):
        out = self._setup(tmp_path)
        report = out / "my-report.md"
        report.write_text("some report")
        with patch.object(output_governance, "OUTPUT_DIR", out):
            output_governance.migrate_root_files()
        dest = out / "01-09-output" / "01-reports" / "active" / "my-report.md"
        assert dest.exists(), "Regular .md should move to active"
        assert not report.exists(), "Original should be gone after move"

    def test_moves_audit_md_to_audit_dir(self, tmp_path):
        out = self._setup(tmp_path)
        audit_file = out / "q1-audit-summary.md"
        audit_file.write_text("audit content")
        with patch.object(output_governance, "OUTPUT_DIR", out):
            output_governance.migrate_root_files()
        dest = out / "01-09-output" / "01-reports" / "audit" / "q1-audit-summary.md"
        assert dest.exists(), "Audit file should move to audit subdir"

    def test_does_not_touch_non_md_files(self, tmp_path):
        out = self._setup(tmp_path)
        txt = out / "notes.txt"
        txt.write_text("plain text")
        with patch.object(output_governance, "OUTPUT_DIR", out):
            output_governance.migrate_root_files()
        assert txt.exists(), ".txt files must not be touched"


# ---------------------------------------------------------------------------
# Tests: migrate_legacy_folders
# ---------------------------------------------------------------------------

class TestMigrateLegacyFolders:
    """Verify legacy folder migration logic."""

    def _setup_full(self, tmp_path: Path):
        """Return an OUTPUT_DIR with all needed sub-dirs pre-created."""
        out = _make_output_dir(tmp_path)
        for rel in [
            "02-archives/backups",
            "02-archives/by-year",
            "02-archives/visuals",
            "03-releases/manuals",
            "01-09-output/01-reports/active",
        ]:
            (out / rel).mkdir(parents=True, exist_ok=True)
        return out

    def test_moves_backup_items_from_legacy_archive(self, tmp_path):
        out = self._setup_full(tmp_path)
        legacy = out / "02-archive"
        legacy.mkdir()
        (legacy / "backup-2024.tar.gz").write_text("backup data")
        with patch.object(output_governance, "OUTPUT_DIR", out):
            output_governance.migrate_legacy_folders()
        assert (out / "02-archives" / "backups" / "backup-2024.tar.gz").exists()

    def test_removes_empty_legacy_archive_dir(self, tmp_path):
        out = self._setup_full(tmp_path)
        legacy = out / "02-archive"
        legacy.mkdir()
        (legacy / "backup-old.zip").write_text("zip")
        with patch.object(output_governance, "OUTPUT_DIR", out):
            output_governance.migrate_legacy_folders()
        assert not legacy.exists(), "Empty legacy dir should be removed"

    def test_no_op_when_no_legacy_dirs(self, tmp_path):
        out = self._setup_full(tmp_path)
        with patch.object(output_governance, "OUTPUT_DIR", out):
            # Must not raise even when nothing to migrate
            output_governance.migrate_legacy_folders()


# ---------------------------------------------------------------------------
# Tests: main()
# ---------------------------------------------------------------------------

class TestMain:
    """Smoke tests for the main() entry point."""

    def test_main_runs_without_error(self, tmp_path):
        out = _make_output_dir(tmp_path)
        # Pre-create deep targets to avoid FileNotFoundError in migrate_root_files
        (out / "01-09-output" / "01-reports" / "active").mkdir(parents=True)
        (out / "01-09-output" / "01-reports" / "audit").mkdir(parents=True)
        for rel in ["02-archives/backups", "02-archives/by-year",
                    "02-archives/visuals", "03-releases/manuals"]:
            (out / rel).mkdir(parents=True)
        with patch.object(output_governance, "OUTPUT_DIR", out):
            # Should complete without raising
            output_governance.main()

    def test_main_creates_structure(self, tmp_path):
        out = _make_output_dir(tmp_path)
        (out / "01-09-output" / "01-reports" / "active").mkdir(parents=True)
        (out / "01-09-output" / "01-reports" / "audit").mkdir(parents=True)
        for rel in ["02-archives/backups", "02-archives/by-year",
                    "02-archives/visuals", "03-releases/manuals"]:
            (out / rel).mkdir(parents=True)
        with patch.object(output_governance, "OUTPUT_DIR", out):
            output_governance.main()
        assert (out / "01-reports" / "active").is_dir()
        assert (out / "02-archives" / "backups").is_dir()
