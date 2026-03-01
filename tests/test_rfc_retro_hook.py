"""Tests for 08-infrastructure/02-systems/memory/rfc_retro_hook.py

Covers:
- on_rfc_completed writes a row to the retros DB table
- on_rfc_completed appends an IEU-triplet entry to experiences.json
- Deduplication: calling twice on the same day is idempotent for experiences
- Graceful degradation: bad DB path doesn't raise
- Graceful degradation: corrupt experiences.json is overwritten cleanly
- Return value contains retro_id and experience_id keys
"""

from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

import pytest

# Bootstrap path so the hook module is importable
_ROOT = Path(__file__).resolve().parents[1]
_HOOK_DIR = _ROOT / "08-infrastructure/02-systems/memory"
if str(_HOOK_DIR) not in sys.path:
    sys.path.insert(0, str(_HOOK_DIR))

from rfc_retro_hook import on_rfc_completed  # noqa: E402

# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture()
def tmp_db(tmp_path: Path) -> Path:
    """Return a fresh HIVE_CORE.db with retros table."""
    db = tmp_path / "HIVE_CORE.db"
    with sqlite3.connect(db) as conn:
        conn.execute("""
            CREATE TABLE retros (
                id         TEXT PRIMARY KEY,
                rfc_id     TEXT,
                summary    TEXT,
                lessons    TEXT,
                created_at TEXT NOT NULL,
                file_path  TEXT
            )
        """)
        conn.commit()
    return db


@pytest.fixture()
def tmp_exp(tmp_path: Path) -> Path:
    """Return a path for an experiences.json inside a memrl-like dir."""
    memrl = tmp_path / "07-memory" / "07-memrl"
    memrl.mkdir(parents=True)
    return memrl / "experiences.json"


# ── on_rfc_completed: retros DB ───────────────────────────────────────────────

def test_on_rfc_completed_writes_retro_row(tmp_db: Path, tmp_exp: Path) -> None:
    """A retro row should appear in the retros table after completion."""
    result = on_rfc_completed(
        "RFC-042",
        {"title": "My Feature RFC", "description": "Adds feature X", "strategy": "Evolution", "cost_ecu": 12.5},
        db_path=tmp_db,
        experiences_path=tmp_exp,
    )

    assert "retro_id" in result
    assert result["retro_id"].startswith("retro-rfc-042-")

    with sqlite3.connect(tmp_db) as conn:
        row = conn.execute("SELECT * FROM retros WHERE rfc_id = 'RFC-042'").fetchone()

    assert row is not None, "No retro row found for RFC-042"
    # row: (id, rfc_id, summary, lessons, created_at, file_path)
    assert row[1] == "RFC-042"
    assert "My Feature RFC" in row[2]   # summary
    assert "Evolution" in row[3]        # lessons contains domain


def test_on_rfc_completed_retro_id_is_unique(tmp_db: Path, tmp_exp: Path) -> None:
    """Two completions for different RFCs produce different retro_ids."""
    r1 = on_rfc_completed("RFC-001", {}, db_path=tmp_db, experiences_path=tmp_exp)
    r2 = on_rfc_completed("RFC-002", {}, db_path=tmp_db, experiences_path=tmp_exp)
    assert r1["retro_id"] != r2["retro_id"]


def test_on_rfc_completed_retro_cost_ecu_in_lessons(tmp_db: Path, tmp_exp: Path) -> None:
    """ECU cost should appear in the lessons text."""
    on_rfc_completed(
        "RFC-099",
        {"title": "Cost RFC", "cost_ecu": 99.5},
        db_path=tmp_db,
        experiences_path=tmp_exp,
    )
    with sqlite3.connect(tmp_db) as conn:
        row = conn.execute("SELECT lessons FROM retros WHERE rfc_id = 'RFC-099'").fetchone()
    assert row and "99.5" in row[0]


# ── on_rfc_completed: experiences.json ───────────────────────────────────────

def test_on_rfc_completed_writes_experience_entry(tmp_db: Path, tmp_exp: Path) -> None:
    """An IEU-triplet entry should be appended to experiences.json."""
    on_rfc_completed(
        "RFC-042",
        {"title": "My Feature RFC", "description": "Adds feature X", "strategy": "Evolution", "cost_ecu": 12.5},
        db_path=tmp_db,
        experiences_path=tmp_exp,
    )

    assert tmp_exp.exists(), "experiences.json was not created"
    entries = json.loads(tmp_exp.read_text())
    assert isinstance(entries, list)
    assert len(entries) == 1

    entry = entries[0]
    assert "rfc-042" in entry["id"]
    assert entry["intent_id"] == "RFC-042"
    assert "My Feature RFC" in entry["action"]
    assert "RFC-042" in entry["result"]
    assert entry["feedback"] == 0.8
    assert entry["utility"] == 0.75
    assert "rfc" in entry["tags"]
    assert "Evolution" in entry["tags"]


def test_on_rfc_completed_experience_appends_to_existing(tmp_db: Path, tmp_exp: Path) -> None:
    """Pre-existing entries are preserved; new entry is appended."""
    existing = [{"id": "exp-old-001", "intent_id": "RFC-001", "action": "old stuff"}]
    tmp_exp.write_text(json.dumps(existing), encoding="utf-8")

    on_rfc_completed("RFC-099", {"title": "Another RFC"}, db_path=tmp_db, experiences_path=tmp_exp)

    entries = json.loads(tmp_exp.read_text())
    assert len(entries) == 2
    ids = [e["id"] for e in entries]
    assert "exp-old-001" in ids
    assert any("rfc-099" in eid for eid in ids)


def test_on_rfc_completed_experience_idempotent_same_day(tmp_db: Path, tmp_exp: Path) -> None:
    """Calling on_rfc_completed twice with the same rfc_id on the same day
    must NOT duplicate the experience entry."""
    on_rfc_completed("RFC-042", {"title": "Idem RFC"}, db_path=tmp_db, experiences_path=tmp_exp)
    on_rfc_completed("RFC-042", {"title": "Idem RFC"}, db_path=tmp_db, experiences_path=tmp_exp)

    entries = json.loads(tmp_exp.read_text())
    rfc_entries = [e for e in entries if "rfc-042" in e["id"]]
    assert len(rfc_entries) == 1, "Experience entry was duplicated"


def test_on_rfc_completed_survives_corrupt_experiences(tmp_db: Path, tmp_exp: Path) -> None:
    """Corrupt experiences.json is treated as empty; write still succeeds."""
    tmp_exp.write_text("NOT VALID JSON {{{{", encoding="utf-8")

    result = on_rfc_completed("RFC-007", {"title": "Bond"}, db_path=tmp_db, experiences_path=tmp_exp)

    entries = json.loads(tmp_exp.read_text())
    assert isinstance(entries, list)
    assert len(entries) == 1
    assert entries[0]["intent_id"] == "RFC-007"
    assert "experience_id" in result


# ── Graceful degradation ──────────────────────────────────────────────────────

def test_on_rfc_completed_bad_db_path_does_not_raise(tmp_path: Path, tmp_exp: Path) -> None:
    """A non-existent DB directory must not raise; function returns dict."""
    bad_db = tmp_path / "nonexistent_dir" / "HIVE_CORE.db"
    result = on_rfc_completed("RFC-BAD", {}, db_path=bad_db, experiences_path=tmp_exp)
    assert isinstance(result, dict)
    assert "retro_id" in result
    assert "experience_id" in result


def test_on_rfc_completed_minimal_rfc_data(tmp_db: Path, tmp_exp: Path) -> None:
    """Calling with no rfc_data dict should not raise and should write defaults."""
    result = on_rfc_completed("RFC-MIN", None, db_path=tmp_db, experiences_path=tmp_exp)
    assert result["retro_id"].startswith("retro-rfc-min-")
    entries = json.loads(tmp_exp.read_text())
    assert entries[0]["intent_id"] == "RFC-MIN"


# ── Return value contract ─────────────────────────────────────────────────────

def test_on_rfc_completed_return_structure(tmp_db: Path, tmp_exp: Path) -> None:
    """Return value must have both retro_id and experience_id."""
    result = on_rfc_completed("RFC-RET", {"title": "Return Test"}, db_path=tmp_db, experiences_path=tmp_exp)
    assert set(result.keys()) >= {"retro_id", "experience_id"}
    assert isinstance(result["retro_id"], str)
    assert isinstance(result["experience_id"], str)
    assert "rfc-ret" in result["retro_id"]
    assert "rfc-ret" in result["experience_id"]
