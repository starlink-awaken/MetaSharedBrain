"""
tests/test_output_monitor.py — Tests for 10-support/01-scripts/output_monitor.py

Covers:
  - run_monitor on empty directory → critical (no files)
  - run_monitor with a fresh, compliant file → healthy (exit 0)
  - run_monitor with stale-only files → warning for staleness
  - run_monitor with non-compliant frontmatter → warning
  - run_monitor freshness breach (all files old) → critical
  - CLI --json flag produces parseable JSON
  - CLI --days flag overrides freshness threshold
  - exit_code property returns correct values
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

import pytest

# Ensure the scripts dir and repo root are importable
_ROOT = Path(__file__).resolve().parent.parent
_SCRIPTS = _ROOT / "10-support" / "01-scripts"
for _p in (str(_ROOT), str(_SCRIPTS)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from output_monitor import STALE_DAYS, main, run_monitor  # noqa: E402

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

GOOD_FRONTMATTER = """\
---
Type: Report
Status: ACTIVE
---

# Sample Output File

Content here.
"""

NO_FRONTMATTER = """\
# Bare File

No YAML frontmatter here.
"""

STATUS_ONLY = """\
---
Status: ACTIVE
---

# Missing Type field
"""

TYPE_ONLY = """\
---
Type: Report
---

# Missing Status field
"""


def _write(path: Path, content: str, age_days: float = 0.0) -> None:
    """Write *content* to *path* and backdate mtime by *age_days* days."""
    path.write_text(content, encoding="utf-8")
    if age_days > 0:
        past = time.time() - age_days * 86400
        os.utime(str(path), (past, past))


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


class TestRunMonitorEdgeCases:
    def test_empty_directory_is_critical(self, tmp_path: Path) -> None:
        """No .md files → critical error, exit code 2."""
        result = run_monitor(output_dir=tmp_path)
        assert result.exit_code == 2
        assert result.total_files == 0
        assert any("CRITICAL" in e for e in result.errors)

    def test_fresh_compliant_file_is_healthy(self, tmp_path: Path) -> None:
        """A single fresh, compliant file → exit code 0."""
        _write(tmp_path / "report.md", GOOD_FRONTMATTER, age_days=0)
        result = run_monitor(output_dir=tmp_path, freshness_days=30)
        assert result.exit_code == 0
        assert result.total_files == 1
        assert result.fresh is True
        assert result.non_compliant == []

    def test_stale_file_raises_warning(self, tmp_path: Path) -> None:
        """A file older than STALE_DAYS triggers a warning (but not critical)."""
        _write(tmp_path / "old.md", GOOD_FRONTMATTER, age_days=STALE_DAYS + 5)
        # Also add a fresh file so freshness check passes
        _write(tmp_path / "new.md", GOOD_FRONTMATTER, age_days=0)
        result = run_monitor(output_dir=tmp_path, freshness_days=30)
        assert result.exit_code == 1
        assert "old.md" in result.stale_files

    def test_non_compliant_frontmatter_raises_warning(self, tmp_path: Path) -> None:
        """File without Status/Type frontmatter → warning, non-compliant list."""
        _write(tmp_path / "bare.md", NO_FRONTMATTER, age_days=0)
        result = run_monitor(output_dir=tmp_path, freshness_days=30)
        assert result.exit_code == 1
        assert any("bare.md" in f for f in result.non_compliant)

    def test_partial_frontmatter_non_compliant(self, tmp_path: Path) -> None:
        """File with only Status (no Type) → non-compliant."""
        _write(tmp_path / "partial.md", STATUS_ONLY, age_days=0)
        result = run_monitor(output_dir=tmp_path, freshness_days=30)
        assert any("partial.md" in f for f in result.non_compliant)

    def test_freshness_breach_is_critical(self, tmp_path: Path) -> None:
        """All files older than freshness_days → critical."""
        _write(tmp_path / "old.md", GOOD_FRONTMATTER, age_days=45)
        result = run_monitor(output_dir=tmp_path, freshness_days=30)
        assert result.exit_code == 2
        assert result.fresh is False
        assert any("CRITICAL" in e for e in result.errors)

    def test_index_and_agents_md_excluded(self, tmp_path: Path) -> None:
        """INDEX.md and AGENTS.md are ignored by the monitor."""
        _write(tmp_path / "INDEX.md", NO_FRONTMATTER)
        _write(tmp_path / "AGENTS.md", NO_FRONTMATTER)
        result = run_monitor(output_dir=tmp_path)
        assert result.total_files == 0  # only skipped files → critical
        assert result.exit_code == 2

    def test_multiple_files_mixed_compliance(self, tmp_path: Path) -> None:
        """Mix of compliant and non-compliant files → warning level."""
        _write(tmp_path / "good.md", GOOD_FRONTMATTER, age_days=0)
        _write(tmp_path / "bad.md", NO_FRONTMATTER, age_days=0)
        result = run_monitor(output_dir=tmp_path, freshness_days=30)
        assert result.total_files == 2
        assert result.exit_code == 1
        assert len(result.non_compliant) == 1


class TestCLI:
    def test_json_output_is_parseable(self, tmp_path: Path, capsys: pytest.CaptureFixture) -> None:
        """--json flag produces valid JSON with expected keys."""
        _write(tmp_path / "report.md", GOOD_FRONTMATTER, age_days=0)
        main(["--json", "--output-dir", str(tmp_path), "--days", "30"])
        captured = capsys.readouterr()
        data = json.loads(captured.out)
        assert "exit_code" in data
        assert "total_files" in data
        assert data["total_files"] == 1

    def test_days_flag_changes_freshness_threshold(self, tmp_path: Path) -> None:
        """--days 5 with a 10-day-old file triggers critical."""
        _write(tmp_path / "report.md", GOOD_FRONTMATTER, age_days=10)
        result = run_monitor(output_dir=tmp_path, freshness_days=5)
        assert result.exit_code == 2
        assert result.fresh is False

    def test_exit_code_zero_for_healthy(self, tmp_path: Path, capsys: pytest.CaptureFixture) -> None:
        """main() returns 0 when all checks pass."""
        _write(tmp_path / "report.md", GOOD_FRONTMATTER, age_days=0)
        code = main(["--output-dir", str(tmp_path), "--days", "30"])
        assert code == 0
