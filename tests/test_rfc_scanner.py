"""Tests for rfc_scanner.py — RFC Intelligence Fabric."""

import sys
from pathlib import Path

# Bootstrap sys.path for scripts dir
_SCRIPTS = Path(__file__).resolve().parent.parent / "10-support/01-scripts"
sys.path.insert(0, str(_SCRIPTS))

import rfc_scanner as rs  # noqa: E402

# ── Fixtures ──────────────────────────────────────────────────────────────────

RFC_MINIMAL = """---
ID: RFC-TEST-001
Type: RFC
Status: DRAFT
Title: "Test RFC"
Owner: '@Prime'
Layer: L3
Authority: 04-governance/INDEX.md
Created: '2026-01-01'
Updated: '2026-01-02'
---

# RFC-TEST-001: Test RFC
"""

RFC_WITH_DEPS = """---
ID: RFC-TEST-002
Type: RFC
Status: REVIEW
Title: "RFC with Deps"
Owner: '@Worker'
Layer: L4
Authority: 04-governance/INDEX.md
Created: '2026-01-01'
Strategy: Evolution
Depends-On:
  - RFC-TEST-001
Blocks:
  - RFC-TEST-003
Pack: TEST-PACK
Cost-ECU: 5.5
---

# RFC-TEST-002: RFC with Deps
"""

RFC_INLINE_DEPS = """---
ID: RFC-TEST-003
Type: RFC
Status: ACTIVE
Title: "Inline deps RFC"
Owner: '@Worker'
Layer: L2
Authority: 04-governance/INDEX.md
Created: '2026-01-01'
Depends-On: [RFC-TEST-001, RFC-TEST-002]
---

# RFC-TEST-003: Inline
"""

RFC_NO_ID = """---
Type: Knowledge
Status: ACTIVE
---
# Not an RFC
"""


# ── _extract_frontmatter ──────────────────────────────────────────────────────

def test_extract_frontmatter_minimal():
    fm = rs._extract_frontmatter(RFC_MINIMAL)
    assert fm["ID"] == "RFC-TEST-001"
    assert fm["Status"] == "DRAFT"
    assert fm["Title"] == "Test RFC"


def test_extract_frontmatter_no_frontmatter():
    fm = rs._extract_frontmatter("# Just a heading\nNo frontmatter here.")
    assert fm == {}


def test_extract_frontmatter_strips_quotes():
    fm = rs._extract_frontmatter(RFC_MINIMAL)
    assert fm["Created"] == "2026-01-01"


# ── _extract_list_field ───────────────────────────────────────────────────────

def test_extract_list_field_multiline():
    deps = rs._extract_list_field(RFC_WITH_DEPS, "Depends-On")
    assert deps == ["RFC-TEST-001"]


def test_extract_list_field_blocks():
    blocks = rs._extract_list_field(RFC_WITH_DEPS, "Blocks")
    assert blocks == ["RFC-TEST-003"]


def test_extract_list_field_inline():
    deps = rs._extract_list_field(RFC_INLINE_DEPS, "Depends-On")
    assert "RFC-TEST-001" in deps
    assert "RFC-TEST-002" in deps


def test_extract_list_field_missing():
    deps = rs._extract_list_field(RFC_MINIMAL, "Depends-On")
    assert deps == []


# ── _infer_id_from_filename ───────────────────────────────────────────────────

def test_infer_id_from_filename_standard():
    p = Path("RFC-019-my-proposal.md")
    assert rs._infer_id_from_filename(p) == "RFC-019"


def test_infer_id_from_filename_opt():
    p = Path("RFC-OPT-003-auto-generated.md")
    assert rs._infer_id_from_filename(p) is not None


def test_infer_id_from_filename_no_match():
    p = Path("governance-notes.md")
    assert rs._infer_id_from_filename(p) is None


# ── parse_rfc_file ────────────────────────────────────────────────────────────

def test_parse_rfc_minimal(tmp_path):
    f = tmp_path / "RFC-TEST-001.md"
    f.write_text(RFC_MINIMAL, encoding="utf-8")
    rec = rs.parse_rfc_file(f)
    assert rec is not None
    assert rec.id == "RFC-TEST-001"
    assert rec.status == "DRAFT"
    assert rec.title == "Test RFC"
    assert rec.depends_on == []


def test_parse_rfc_with_deps(tmp_path):
    f = tmp_path / "RFC-TEST-002.md"
    f.write_text(RFC_WITH_DEPS, encoding="utf-8")
    rec = rs.parse_rfc_file(f)
    assert rec is not None
    assert rec.status == "REVIEW"
    assert rec.strategy == "Evolution"
    assert rec.pack == "TEST-PACK"
    assert rec.cost_ecu == 5.5
    assert "RFC-TEST-001" in rec.depends_on
    assert "RFC-TEST-003" in rec.blocks


def test_parse_rfc_returns_none_for_non_rfc(tmp_path):
    f = tmp_path / "knowledge.md"
    f.write_text(RFC_NO_ID, encoding="utf-8")
    rec = rs.parse_rfc_file(f)
    assert rec is None


def test_parse_rfc_pack_override(tmp_path):
    f = tmp_path / "RFC-TEST-001.md"
    f.write_text(RFC_MINIMAL, encoding="utf-8")
    rec = rs.parse_rfc_file(f, pack="OVERRIDE-PACK")
    assert rec is not None
    assert rec.pack == "OVERRIDE-PACK"


# ── refresh_index + get_record ────────────────────────────────────────────────

def test_refresh_and_get_record(tmp_path):
    db = tmp_path / "test_rif.db"
    f1 = tmp_path / "RFC-TEST-001.md"
    f1.write_text(RFC_MINIMAL, encoding="utf-8")
    f2 = tmp_path / "RFC-TEST-002.md"
    f2.write_text(RFC_WITH_DEPS, encoding="utf-8")

    rec1 = rs.parse_rfc_file(f1)
    rec2 = rs.parse_rfc_file(f2)
    rs.refresh_index([rec1, rec2], db_path=db)

    got = rs.get_record("RFC-TEST-001", db_path=db)
    assert got is not None
    assert got["status"] == "DRAFT"
    assert got["title"] == "Test RFC"


def test_refresh_index_builds_deps(tmp_path):
    import sqlite3

    db = tmp_path / "test_rif.db"
    f2 = tmp_path / "RFC-TEST-002.md"
    f2.write_text(RFC_WITH_DEPS, encoding="utf-8")
    rec = rs.parse_rfc_file(f2)
    rs.refresh_index([rec], db_path=db)

    with sqlite3.connect(db) as conn:
        rows = conn.execute(
            "SELECT depends_on FROM rfc_dependencies WHERE rfc_id = 'RFC-TEST-002'"
        ).fetchall()
    assert ("RFC-TEST-001",) in rows


def test_get_record_missing_returns_none(tmp_path):
    db = tmp_path / "empty.db"
    rs.refresh_index([], db_path=db)
    assert rs.get_record("RFC-NONEXISTENT", db_path=db) is None


# ── stats_by_strategy + stats_by_status ──────────────────────────────────────

def test_stats_by_strategy(tmp_path):
    db = tmp_path / "test_rif.db"
    r1 = rs.parse_rfc_file(_write_tmp(tmp_path, "RFC-S-001.md", RFC_MINIMAL))
    r2 = rs.parse_rfc_file(_write_tmp(tmp_path, "RFC-S-002.md", RFC_WITH_DEPS))
    rs.refresh_index([r1, r2], db_path=db)
    stats = rs.stats_by_strategy(db_path=db)
    assert "(unset)" in stats or "Evolution" in stats


def test_stats_by_status(tmp_path):
    db = tmp_path / "test_rif.db"
    r1 = rs.parse_rfc_file(_write_tmp(tmp_path, "RFC-S-001.md", RFC_MINIMAL))
    rs.refresh_index([r1], db_path=db)
    stats = rs.stats_by_status(db_path=db)
    assert "DRAFT" in stats
    assert stats["DRAFT"] == 1


# ── get_deps_tree ─────────────────────────────────────────────────────────────

def test_get_deps_tree(tmp_path):
    db = tmp_path / "test_rif.db"
    r1 = rs.parse_rfc_file(_write_tmp(tmp_path, "RFC-T-001.md", RFC_MINIMAL))
    r2 = rs.parse_rfc_file(_write_tmp(tmp_path, "RFC-T-002.md", RFC_WITH_DEPS))
    rs.refresh_index([r1, r2], db_path=db)
    tree = rs.get_deps_tree("RFC-TEST-002", db_path=db)
    assert "RFC-TEST-001" in tree


# ── helpers ───────────────────────────────────────────────────────────────────

def _write_tmp(tmp_path: Path, name: str, content: str) -> Path:
    p = tmp_path / name
    p.write_text(content, encoding="utf-8")
    return p
