"""
Tests for 10-support/01-scripts/governance_sync.py

Covers: compute_file_hash, validate_frontmatter, load/save sync state,
        scan_governance_files, get_git_* helpers (mocked), run_sync (dry_run).
All git subprocess calls are mocked to avoid requiring a live git repo.
"""

import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "10-support" / "01-scripts"))

import governance_sync  # noqa: E402
from governance_sync import (  # noqa: E402
    FileState,
    SyncResult,
    compute_file_hash,
    get_git_branch,
    get_git_commit,
    get_git_status,
    load_sync_state,
    save_sync_state,
    scan_governance_files,
    validate_frontmatter,
)

# ---------------------------------------------------------------------------
# Tests: compute_file_hash
# ---------------------------------------------------------------------------

class TestComputeFileHash:
    def test_returns_16_char_hex(self, tmp_path):
        f = tmp_path / "data.txt"
        f.write_text("hello world")
        h = compute_file_hash(f)
        assert len(h) == 16
        assert all(c in "0123456789abcdef" for c in h)

    def test_deterministic_for_same_content(self, tmp_path):
        f = tmp_path / "file.txt"
        f.write_text("deterministic content")
        assert compute_file_hash(f) == compute_file_hash(f)

    def test_different_content_different_hash(self, tmp_path):
        a = tmp_path / "a.txt"
        b = tmp_path / "b.txt"
        a.write_text("aaa")
        b.write_text("bbb")
        assert compute_file_hash(a) != compute_file_hash(b)

    def test_returns_error_string_for_missing_file(self, tmp_path):
        result = compute_file_hash(tmp_path / "nonexistent.txt")
        assert result.startswith("error:")


# ---------------------------------------------------------------------------
# Tests: validate_frontmatter
# ---------------------------------------------------------------------------

class TestValidateFrontmatter:
    def _write(self, tmp_path, name, content):
        f = tmp_path / name
        f.write_text(content)
        return f

    def test_valid_frontmatter_passes(self, tmp_path):
        content = (
            "---\n"
            "Status: ACTIVE\n"
            "Version: 1.0\n"
            "Owner: team\n"
            "Created: 2024-01-01\n"
            "Layer: L1\n"
            "Type: policy\n"
            "---\n\n# Body\n"
        )
        f = self._write(tmp_path, "valid.md", content)
        ok, errors = validate_frontmatter(f)
        assert ok
        assert errors == []

    def test_missing_frontmatter_fails(self, tmp_path):
        f = self._write(tmp_path, "no_fm.md", "# Just a heading\n")
        ok, errors = validate_frontmatter(f)
        assert not ok
        assert any("frontmatter" in e.lower() for e in errors)

    def test_missing_required_field(self, tmp_path):
        content = (
            "---\n"
            "Status: ACTIVE\n"
            "Version: 1.0\n"
            "---\n\n# Body\n"
        )
        f = self._write(tmp_path, "partial.md", content)
        ok, errors = validate_frontmatter(f)
        assert not ok
        assert any("Missing required field" in e for e in errors)

    def test_invalid_layer_value(self, tmp_path):
        content = (
            "---\n"
            "Status: ACTIVE\n"
            "Version: 1.0\n"
            "Owner: team\n"
            "Created: 2024-01-01\n"
            "Layer: INVALID\n"
            "Type: policy\n"
            "---\n"
        )
        f = self._write(tmp_path, "bad_layer.md", content)
        ok, errors = validate_frontmatter(f)
        assert not ok
        assert any("Layer" in e for e in errors)

    def test_invalid_status_value(self, tmp_path):
        content = (
            "---\n"
            "Status: UNKNOWN\n"
            "Version: 1.0\n"
            "Owner: team\n"
            "Created: 2024-01-01\n"
            "Layer: L1\n"
            "Type: policy\n"
            "---\n"
        )
        f = self._write(tmp_path, "bad_status.md", content)
        ok, errors = validate_frontmatter(f)
        assert not ok
        assert any("Status" in e for e in errors)


# ---------------------------------------------------------------------------
# Tests: git helpers (mocked)
# ---------------------------------------------------------------------------

class TestGitHelpers:
    def test_get_git_branch_returns_string(self):
        mock_result = MagicMock()
        mock_result.stdout = "main\n"
        with patch("subprocess.run", return_value=mock_result):
            branch = get_git_branch()
        assert branch == "main"

    def test_get_git_commit_returns_string(self):
        mock_result = MagicMock()
        mock_result.stdout = "abc1234\n"
        with patch("subprocess.run", return_value=mock_result):
            commit = get_git_commit()
        assert commit == "abc1234"

    def test_get_git_status_parses_output(self):
        mock_result = MagicMock()
        mock_result.stdout = " M 04-governance/file.md\n?? new.txt\n"
        with patch("subprocess.run", return_value=mock_result):
            status = get_git_status()
        assert isinstance(status, dict)
        assert "04-governance/file.md" in status

    def test_get_git_branch_fallback_on_exception(self):
        with patch("subprocess.run", side_effect=Exception("no git")):
            branch = get_git_branch()
        assert branch == "unknown"

    def test_get_git_commit_fallback_on_exception(self):
        with patch("subprocess.run", side_effect=Exception("no git")):
            commit = get_git_commit()
        assert commit == "unknown"


# ---------------------------------------------------------------------------
# Tests: load / save sync state
# ---------------------------------------------------------------------------

class TestSyncState:
    def _make_result(self):
        return SyncResult(
            status="success",
            files_synced=1,
            files_skipped=0,
            files_failed=0,
            new_files=1,
            modified_files=0,
            deleted_files=0,
            warnings=[],
            errors=[],
            timestamp="2024-01-01T00:00:00+00:00",
        )

    def test_load_returns_empty_dict_when_file_missing(self, tmp_path):
        with patch.object(governance_sync, "SYNC_STATE_FILE", tmp_path / "missing.json"):
            state = load_sync_state()
        assert state == {}

    def test_save_and_load_roundtrip(self, tmp_path):
        state_file = tmp_path / ".brain" / "sync_state.json"
        file_state = FileState(
            path="04-governance/test.md",
            hash="abcdef1234567890",
            size=100,
            mtime=1700000000.0,
            synced_at="2024-01-01T00:00:00+00:00",
        )
        result = self._make_result()
        with patch.object(governance_sync, "SYNC_STATE_FILE", state_file):
            save_sync_state({"04-governance/test.md": file_state}, result)
            loaded = load_sync_state()
        assert "04-governance/test.md" in loaded
        assert loaded["04-governance/test.md"].hash == "abcdef1234567890"


# ---------------------------------------------------------------------------
# Tests: scan_governance_files
# ---------------------------------------------------------------------------

class TestScanGovernanceFiles:
    def test_returns_list(self, tmp_path):
        gov_dir = tmp_path / "04-governance"
        gov_dir.mkdir()
        with patch.object(governance_sync, "GOVERNANCE_DIR", gov_dir):
            files = scan_governance_files()
        assert isinstance(files, list)

    def test_returns_empty_when_governance_dir_missing(self, tmp_path):
        missing = tmp_path / "no-governance"
        with patch.object(governance_sync, "GOVERNANCE_DIR", missing):
            files = scan_governance_files()
        assert files == []

    def test_finds_md_files_in_subdirs(self, tmp_path):
        gov_dir = tmp_path / "04-governance"
        subdir = gov_dir / "01-constitution"
        subdir.mkdir(parents=True)
        md = subdir / "rules.md"
        md.write_text("# Rules")
        with patch.object(governance_sync, "GOVERNANCE_DIR", gov_dir):
            files = scan_governance_files()
        assert md in files


# ---------------------------------------------------------------------------
# Tests: run_sync (dry_run mode — no real git, no file writes)
# ---------------------------------------------------------------------------

class TestRunSyncDryRun:
    def test_dry_run_returns_sync_result(self, tmp_path):
        gov_dir = tmp_path / "04-governance"
        gov_dir.mkdir()
        mock_run = MagicMock()
        mock_run.stdout = "main\n"
        with patch("subprocess.run", return_value=mock_run), \
             patch.object(governance_sync, "GOVERNANCE_DIR", gov_dir), \
             patch.object(governance_sync, "SYNC_STATE_FILE", tmp_path / "state.json"):
            result = governance_sync.run_sync(dry_run=True)
        assert isinstance(result, SyncResult)

    def test_dry_run_does_not_save_state(self, tmp_path):
        gov_dir = tmp_path / "04-governance"
        gov_dir.mkdir()
        state_file = tmp_path / "state.json"
        mock_run = MagicMock()
        mock_run.stdout = ""
        with patch("subprocess.run", return_value=mock_run), \
             patch.object(governance_sync, "GOVERNANCE_DIR", gov_dir), \
             patch.object(governance_sync, "SYNC_STATE_FILE", state_file):
            governance_sync.run_sync(dry_run=True)
        assert not state_file.exists(), "dry_run must not write state file"
