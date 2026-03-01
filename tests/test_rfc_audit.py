#!/usr/bin/env python3
"""
Tests for rfc_audit.py — RFC Audit & Prevention Tool
"""

import json
import sys
from pathlib import Path
from unittest.mock import patch

# Ensure the scripts directory is importable
SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "10-support" / "01-scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from rfc_audit import (  # noqa: E402
    VALID_STATUSES,
    audit_file,
    find_id_conflicts,
    fix_missing_status,
    parse_frontmatter,
    scan_dir,
)

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Helpers
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


def _write_md(tmp_path: Path, name: str, content: str) -> Path:
    """Write a markdown file to tmp_path and return its Path."""
    p = tmp_path / name
    p.write_text(content, encoding="utf-8")
    return p


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# parse_frontmatter tests
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


def test_parse_frontmatter_valid(tmp_path):
    """parse_frontmatter returns a dict for a valid frontmatter block."""
    md = _write_md(
        tmp_path,
        "valid.md",
        "---\nStatus: ACTIVE\nAuthority: Governance\n---\n\n# Body\n",
    )
    result = parse_frontmatter(md)
    assert result is not None
    assert result["Status"] == "ACTIVE"
    assert result["Authority"] == "Governance"


def test_parse_frontmatter_missing_opening(tmp_path):
    """parse_frontmatter returns None when there is no opening --- marker."""
    md = _write_md(tmp_path, "no_fm.md", "# Just a heading\n\nSome body text.\n")
    assert parse_frontmatter(md) is None


def test_parse_frontmatter_no_closing(tmp_path):
    """parse_frontmatter returns None when the closing --- is absent."""
    md = _write_md(tmp_path, "no_close.md", "---\nStatus: DRAFT\n")
    assert parse_frontmatter(md) is None


def test_parse_frontmatter_empty_block(tmp_path):
    """parse_frontmatter returns an empty dict for a frontmatter block with no fields."""
    md = _write_md(tmp_path, "empty_fm.md", "---\n---\n\n# Body\n")
    result = parse_frontmatter(md)
    assert result is not None
    assert result == {}


def test_parse_frontmatter_strips_quotes(tmp_path):
    """parse_frontmatter strips surrounding quotes from values."""
    md = _write_md(
        tmp_path,
        "quoted.md",
        "---\nStatus: 'DRAFT'\nAuthority: \"Team\"\n---\n",
    )
    result = parse_frontmatter(md)
    assert result is not None
    assert result["Status"] == "DRAFT"
    assert result["Authority"] == "Team"


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# audit_file — FM-001: missing frontmatter
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


def test_fm001_no_frontmatter(tmp_path):
    """FM-001 is raised when a .md file has no frontmatter at all."""
    md = _write_md(tmp_path, "plain.md", "# Plain doc\n\nNo frontmatter here.\n")
    findings = audit_file(md, tmp_path)
    codes = [f["code"] for f in findings]
    assert "FM-001" in codes
    assert all(f["severity"] == "ERROR" for f in findings if f["code"] == "FM-001")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# audit_file — FM-002: missing Status field
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


def test_fm002_missing_status(tmp_path):
    """FM-002 is raised when frontmatter exists but Status is absent."""
    md = _write_md(
        tmp_path,
        "no_status.md",
        "---\nAuthority: Governance\n---\n\n# Doc\n",
    )
    findings = audit_file(md, tmp_path)
    codes = [f["code"] for f in findings]
    assert "FM-002" in codes
    assert all(f["severity"] == "ERROR" for f in findings if f["code"] == "FM-002")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# audit_file — FM-003: invalid Status value
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


def test_fm003_invalid_status(tmp_path):
    """FM-003 is raised when Status value is not in VALID_STATUSES."""
    md = _write_md(
        tmp_path,
        "bad_status.md",
        "---\nStatus: BOGUS\nAuthority: Governance\n---\n\n# Doc\n",
    )
    findings = audit_file(md, tmp_path)
    codes = [f["code"] for f in findings]
    assert "FM-003" in codes
    assert all(f["severity"] == "ERROR" for f in findings if f["code"] == "FM-003")


def test_fm003_not_raised_for_valid_status(tmp_path):
    """FM-003 is NOT raised for a status that is in VALID_STATUSES."""
    for status in ("ACTIVE", "DRAFT", "ARCHIVED", "APPROVED"):
        md = _write_md(
            tmp_path,
            f"valid_{status.lower()}.md",
            f"---\nStatus: {status}\nAuthority: Governance\n---\n\n# Doc\n",
        )
        findings = audit_file(md, tmp_path)
        codes = [f["code"] for f in findings]
        assert "FM-003" not in codes, f"FM-003 unexpectedly raised for status={status}"


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# audit_file — FM-004: missing Authority field
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


def test_fm004_missing_authority(tmp_path):
    """FM-004 is raised when Authority field is absent from frontmatter."""
    md = _write_md(
        tmp_path,
        "no_auth.md",
        "---\nStatus: ACTIVE\n---\n\n# Doc\n",
    )
    findings = audit_file(md, tmp_path)
    codes = [f["code"] for f in findings]
    assert "FM-004" in codes
    assert all(f["severity"] == "ERROR" for f in findings if f["code"] == "FM-004")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# audit_file — valid file produces no findings
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


def test_valid_file_no_findings(tmp_path):
    """A well-formed RFC file with valid frontmatter produces no audit findings."""
    md = _write_md(
        tmp_path,
        "RFC-042-perfect.md",
        "---\nStatus: ACTIVE\nAuthority: Governance\n---\n\n# RFC-042\n\nAll good.\n",
    )
    # Patch git log to return a recent date (no staleness)
    with patch("rfc_audit._get_git_last_modified", return_value=None):
        findings = audit_file(md, tmp_path)
    assert findings == [], f"Expected no findings but got: {findings}"


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# fix_missing_status tests
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


def test_fix_adds_draft_status(tmp_path):
    """--fix inserts 'Status: DRAFT' when Status is absent from frontmatter."""
    md = _write_md(
        tmp_path,
        "needs_fix.md",
        "---\nAuthority: Governance\n---\n\n# Doc\n",
    )
    modified = fix_missing_status(md)
    assert modified is True

    fm = parse_frontmatter(md)
    assert fm is not None
    assert fm.get("Status") == "DRAFT"


def test_fix_does_not_overwrite_existing_status(tmp_path):
    """--fix does not modify a file that already has a Status field."""
    md = _write_md(
        tmp_path,
        "has_status.md",
        "---\nStatus: REVIEW\nAuthority: Governance\n---\n\n# Doc\n",
    )
    modified = fix_missing_status(md)
    assert modified is False

    fm = parse_frontmatter(md)
    assert fm is not None
    assert fm.get("Status") == "REVIEW"


def test_fix_no_frontmatter_returns_false(tmp_path):
    """--fix returns False when the file has no frontmatter to modify."""
    md = _write_md(tmp_path, "no_fm.md", "# Just a plain heading\n")
    modified = fix_missing_status(md)
    assert modified is False


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# find_id_conflicts tests
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


def test_find_id_conflicts_detects_duplicates(tmp_path):
    """find_id_conflicts returns ID-001 findings for duplicate RFC IDs."""
    rfc_dir = tmp_path / "04-governance" / "01-rfc"
    rfc_dir.mkdir(parents=True)

    (rfc_dir / "RFC-007-original.md").write_text("---\nStatus: ACTIVE\n---\n", encoding="utf-8")
    (rfc_dir / "RFC-007-duplicate.md").write_text("---\nStatus: DRAFT\n---\n", encoding="utf-8")
    (rfc_dir / "RFC-008-unique.md").write_text("---\nStatus: ACTIVE\n---\n", encoding="utf-8")

    findings = find_id_conflicts(tmp_path)
    assert len(findings) == 1
    assert findings[0]["code"] == "ID-001"
    assert "007" in findings[0]["message"] or "7" in findings[0]["message"]


def test_find_id_conflicts_no_duplicates(tmp_path):
    """find_id_conflicts returns empty list when all RFC IDs are unique."""
    rfc_dir = tmp_path / "04-governance" / "01-rfc"
    rfc_dir.mkdir(parents=True)

    (rfc_dir / "RFC-001-alpha.md").write_text("---\nStatus: ACTIVE\n---\n", encoding="utf-8")
    (rfc_dir / "RFC-002-beta.md").write_text("---\nStatus: DRAFT\n---\n", encoding="utf-8")
    (rfc_dir / "RFC-003-gamma.md").write_text("---\nStatus: REVIEW\n---\n", encoding="utf-8")

    findings = find_id_conflicts(tmp_path)
    assert findings == []


def test_find_id_conflicts_missing_dir(tmp_path):
    """find_id_conflicts returns empty list when the RFC directory does not exist."""
    # tmp_path has no 04-governance/01-rfc/ subdirectory
    findings = find_id_conflicts(tmp_path)
    assert findings == []


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# scan_dir tests
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


def test_scan_dir_skips_special_files(tmp_path):
    """scan_dir skips RFC-TEMPLATE.md, INDEX.md, AGENTS.md etc."""
    for skip_name in ("RFC-TEMPLATE.md", "INDEX.md", "AGENTS.md", "RFC-REGISTRY.md"):
        (tmp_path / skip_name).write_text("# no frontmatter", encoding="utf-8")

    findings = scan_dir(tmp_path, tmp_path)
    # All files are in the skip list, so no findings should be produced
    assert findings == []


def test_scan_dir_nonexistent_returns_empty(tmp_path):
    """scan_dir returns empty list when directory does not exist."""
    nonexistent = tmp_path / "does_not_exist"
    findings = scan_dir(nonexistent, tmp_path)
    assert findings == []


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# ST-001: staleness detection
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


def test_st001_stale_draft(tmp_path):
    """ST-001 is raised for a DRAFT file not updated in over 90 days."""
    from datetime import datetime as _dt
    from datetime import timedelta
    from datetime import timezone as tz

    md = _write_md(
        tmp_path,
        "old_draft.md",
        "---\nStatus: DRAFT\nAuthority: Governance\n---\n\n# Old\n",
    )
    stale_date = _dt.now(tz=tz.utc) - timedelta(days=120)

    with patch("rfc_audit._get_git_last_modified", return_value=stale_date):
        findings = audit_file(md, tmp_path)

    codes = [f["code"] for f in findings]
    assert "ST-001" in codes
    st001 = next(f for f in findings if f["code"] == "ST-001")
    assert st001["severity"] == "WARN"


def test_st001_not_raised_for_recent_draft(tmp_path):
    """ST-001 is NOT raised for a DRAFT updated less than 90 days ago."""
    from datetime import datetime as _dt
    from datetime import timedelta
    from datetime import timezone as tz

    md = _write_md(
        tmp_path,
        "fresh_draft.md",
        "---\nStatus: DRAFT\nAuthority: Governance\n---\n\n# Fresh\n",
    )
    recent_date = _dt.now(tz=tz.utc) - timedelta(days=10)

    with patch("rfc_audit._get_git_last_modified", return_value=recent_date):
        findings = audit_file(md, tmp_path)

    codes = [f["code"] for f in findings]
    assert "ST-001" not in codes


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# VALID_STATUSES sanity checks
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


def test_valid_statuses_contains_expected_values():
    """VALID_STATUSES includes all required status values."""
    required = {
        "DRAFT", "WIP", "REVIEW", "APPROVED", "ACTIVE",
        "IMPLEMENTED", "REJECTED", "ARCHIVED",
    }
    assert required.issubset(VALID_STATUSES), (
        f"Missing from VALID_STATUSES: {required - VALID_STATUSES}"
    )


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# --report JSON output
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


def test_main_report_json_output(tmp_path, capsys, monkeypatch):
    """--report flag produces valid JSON output with expected keys."""
    import rfc_audit as _mod

    # Patch ROOT_DIR to tmp_path so no real files are scanned
    monkeypatch.setattr(_mod, "ROOT_DIR", tmp_path)
    monkeypatch.setattr(_mod, "CANONICAL_DIRS", [])
    monkeypatch.setattr(_mod, "WORKING_DIRS", [])

    monkeypatch.setattr(sys, "argv", ["rfc_audit.py", "--report"])
    try:
        _mod.main()
    except SystemExit:
        pass

    captured = capsys.readouterr()
    data = json.loads(captured.out)
    assert "findings" in data
    assert "summary" in data
    assert "errors" in data["summary"]
    assert "warnings" in data["summary"]
