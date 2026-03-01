"""Tests for commands/tasks.py — RFC CLI handlers."""

import json
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

# Bootstrap sys.path
_ROOT = Path(__file__).resolve().parents[1]
_SCRIPTS = _ROOT / "10-support/01-scripts"
_COMMANDS = _ROOT / "10-support/03-bridge/commands"
sys.path.insert(0, str(_SCRIPTS))
sys.path.insert(0, str(_COMMANDS))
sys.path.insert(0, str(_ROOT / "10-support/03-bridge"))


RFC_MINIMAL_CONTENT = """---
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


def _make_mock_record(rfc_id="RFC-TEST-001", status="DRAFT"):
    return {
        "id": rfc_id,
        "title": "Test RFC",
        "status": status,
        "owner": "@Prime",
        "layer": "L3",
        "strategy": "Evolution",
        "pack": None,
        "file_path": "06-context/30-areas/rfc/active/RFC-TEST-001.md",
        "depends_on": "[]",
        "blocks": "[]",
        "cost_ecu": 0.0,
        "created_at": "2026-01-01",
        "updated_at": "2026-01-02",
        "promoted_at": None,
        "completed_at": None,
    }


# ── Import tasks module ───────────────────────────────────────────────────────

def test_tasks_module_imports():
    from tasks import TASKS_COMMANDS
    assert "rfc" in TASKS_COMMANDS
    assert "tasks" in TASKS_COMMANDS
    assert "提案" in TASKS_COMMANDS


def test_tasks_commands_are_callable():
    from tasks import TASKS_COMMANDS
    for key, handler in TASKS_COMMANDS.items():
        assert callable(handler), f"Command {key!r} is not callable"


# ── RFC dashboard ─────────────────────────────────────────────────────────────

def test_rfc_dashboard_returns_string():
    import rfc_scanner
    from tasks import _rfc_dashboard
    mock_rec = MagicMock()
    mock_rec.id = "RFC-001"
    mock_rec.title = "Test"
    mock_rec.status = "DRAFT"
    mock_rec.strategy = "Evolution"
    mock_rec.depends_on = []
    with patch.object(rfc_scanner, "scan_all", return_value=[mock_rec]):
        result = _rfc_dashboard([], {})
    assert isinstance(result, str)
    assert "RFC-001" in result


def test_rfc_dashboard_empty():
    import rfc_scanner
    from tasks import _rfc_dashboard
    with patch.object(rfc_scanner, "scan_all", return_value=[]):
        result = _rfc_dashboard([], {})
    assert "No RFC" in result


# ── RFC list ──────────────────────────────────────────────────────────────────

def test_rfc_list_no_filter():
    import rfc_scanner
    from tasks import _rfc_list
    mock_rec = MagicMock()
    mock_rec.id = "RFC-002"
    mock_rec.title = "Another RFC"
    mock_rec.status = "REVIEW"
    with patch.object(rfc_scanner, "scan_all", return_value=[mock_rec]):
        result = _rfc_list([], {})
    assert "RFC-002" in result


def test_rfc_list_with_status_filter():
    import rfc_scanner
    from tasks import _rfc_list
    mock_rec = MagicMock()
    mock_rec.id = "RFC-003"
    mock_rec.title = "Active RFC"
    mock_rec.status = "ACTIVE"
    with patch.object(rfc_scanner, "scan_all", return_value=[mock_rec]):
        result = _rfc_list(["--status", "ACTIVE"], {})
    assert "RFC-003" in result


def test_rfc_list_status_filter_excludes():
    import rfc_scanner
    from tasks import _rfc_list
    mock_rec = MagicMock()
    mock_rec.id = "RFC-003"
    mock_rec.title = "Active RFC"
    mock_rec.status = "ACTIVE"
    with patch.object(rfc_scanner, "scan_all", return_value=[mock_rec]):
        result = _rfc_list(["--status", "DRAFT"], {})
    assert "No RFCs found" in result


# ── RFC stats ─────────────────────────────────────────────────────────────────

def test_rfc_stats_returns_total():
    import rfc_scanner
    from tasks import _rfc_stats
    mock_rec = MagicMock()
    mock_rec.status = "DRAFT"
    mock_rec.cost_ecu = 0.0
    with patch.object(rfc_scanner, "scan_all", return_value=[mock_rec]), \
         patch.object(rfc_scanner, "refresh_index", return_value=None), \
         patch.object(rfc_scanner, "stats_by_status", return_value={"DRAFT": 1}), \
         patch.object(rfc_scanner, "stats_by_strategy", return_value={"Evolution": 1}):
        result = _rfc_stats([], {})
    assert "Total" in result or "1" in result


def test_rfc_stats_by_strategy():
    import rfc_scanner
    from tasks import _rfc_stats
    with patch.object(rfc_scanner, "scan_all", return_value=[]), \
         patch.object(rfc_scanner, "refresh_index", return_value=None), \
         patch.object(rfc_scanner, "stats_by_status", return_value={}), \
         patch.object(rfc_scanner, "stats_by_strategy", return_value={"Evolution": 2}):
        result = _rfc_stats(["--by-strategy"], {})
    assert "Evolution" in result


# ── RFC refresh ───────────────────────────────────────────────────────────────

def test_rfc_refresh_success():
    import rfc_scanner
    from tasks import _rfc_refresh
    mock_rec = MagicMock()
    with patch.object(rfc_scanner, "scan_all", return_value=[mock_rec]), \
         patch.object(rfc_scanner, "refresh_index", return_value=None):
        result = _rfc_refresh([], {})
    assert "1" in result or "refresh" in result.lower()


# ── RFC deps ──────────────────────────────────────────────────────────────────

def test_rfc_deps_no_args():
    from tasks import _rfc_deps
    result = _rfc_deps([], {})
    assert "Usage" in result


def test_rfc_deps_empty_tree():
    import rfc_scanner
    from tasks import _rfc_deps
    with patch.object(rfc_scanner, "get_deps_tree", return_value={}):
        result = _rfc_deps(["RFC-001"], {})
    assert "no dependencies" in result


def test_rfc_deps_with_tree():
    import rfc_scanner
    from tasks import _rfc_deps
    tree = {"RFC-000": {}}
    with patch.object(rfc_scanner, "get_deps_tree", return_value=tree):
        result = _rfc_deps(["RFC-001"], {})
    assert "RFC-000" in result


# ── TASKS_COMMANDS registration ───────────────────────────────────────────────

def test_get_dispatcher_includes_rfc():
    """Verify TASKS_COMMANDS are in the global command dispatcher."""
    sys.path.insert(0, str(_ROOT / "10-support/03-bridge"))
    from commands import get_dispatcher
    dispatcher = get_dispatcher()
    assert "rfc" in dispatcher
    assert "tasks" in dispatcher
    assert "提案" in dispatcher


# ── _write_memrl_experience ───────────────────────────────────────────────────

def test_write_memrl_experience_creates_entry(tmp_path):
    """New entry is appended and experiences.json is valid JSON after write."""
    from tasks import _write_memrl_experience
    exp_file = tmp_path / "experiences.json"
    # Patch _ROOT so the helper writes to our tmp_path
    import tasks as tasks_mod
    orig_root = tasks_mod._ROOT
    tasks_mod._ROOT = tmp_path
    (tmp_path / "07-memory/07-memrl").mkdir(parents=True, exist_ok=True)
    try:
        _write_memrl_experience("RFC-042", "My Feature RFC", 12.5)
        exp_file = tmp_path / "07-memory/07-memrl/experiences.json"
        assert exp_file.exists(), "experiences.json should have been created"
        entries = json.loads(exp_file.read_text())
        assert isinstance(entries, list)
        assert len(entries) == 1
        entry = entries[0]
        assert "rfc-042" in entry["id"]
        assert entry["intent_id"] == "RFC-042"
        assert "My Feature RFC" in entry["action"]
        assert "12.5" in entry["result"]
        assert entry["feedback"] == 0.9
        assert entry["utility"] == 0.85
    finally:
        tasks_mod._ROOT = orig_root


def test_write_memrl_experience_appends_to_existing(tmp_path):
    """Existing entries are preserved; new entry is appended."""
    import tasks as tasks_mod
    from tasks import _write_memrl_experience
    orig_root = tasks_mod._ROOT
    tasks_mod._ROOT = tmp_path
    memrl_dir = tmp_path / "07-memory/07-memrl"
    memrl_dir.mkdir(parents=True, exist_ok=True)
    exp_file = memrl_dir / "experiences.json"
    existing = [{"id": "exp-old-001", "intent_id": "RFC-001", "action": "old"}]
    exp_file.write_text(json.dumps(existing), encoding="utf-8")
    try:
        _write_memrl_experience("RFC-099", "Another RFC", 5.0)
        entries = json.loads(exp_file.read_text())
        assert len(entries) == 2
        ids = [e["id"] for e in entries]
        assert "exp-old-001" in ids
        assert any("rfc-099" in eid for eid in ids)
    finally:
        tasks_mod._ROOT = orig_root


def test_write_memrl_experience_survives_corrupt_json(tmp_path):
    """Corrupt existing file is treated as empty list; write still succeeds."""
    import tasks as tasks_mod
    from tasks import _write_memrl_experience
    orig_root = tasks_mod._ROOT
    tasks_mod._ROOT = tmp_path
    memrl_dir = tmp_path / "07-memory/07-memrl"
    memrl_dir.mkdir(parents=True, exist_ok=True)
    exp_file = memrl_dir / "experiences.json"
    exp_file.write_text("NOT VALID JSON {{{{", encoding="utf-8")
    try:
        _write_memrl_experience("RFC-007", "Bond RFC", 0.0)
        entries = json.loads(exp_file.read_text())
        assert isinstance(entries, list)
        assert len(entries) == 1
        assert entries[0]["intent_id"] == "RFC-007"
    finally:
        tasks_mod._ROOT = orig_root


def test_trigger_skillforge_distiller_missing_file(tmp_path):
    """Missing distiller logs a warning and does NOT raise."""
    import tasks as tasks_mod
    from tasks import _trigger_skillforge_distiller
    orig_root = tasks_mod._ROOT
    tasks_mod._ROOT = tmp_path  # distiller won't exist here
    try:
        # Should complete without raising
        _trigger_skillforge_distiller()
    finally:
        tasks_mod._ROOT = orig_root


# ── _rfc_approve: Council integration (Gap-3) ─────────────────────────────────

def test_rfc_approve_no_council_flag(tmp_path):
    """--no-council skips DebateManager and just calls the status transition."""
    import rfc_events
    import rfc_scanner
    from tasks import _rfc_approve

    rfc_file = tmp_path / "RFC-TEST-001.md"
    rfc_file.write_text(RFC_MINIMAL_CONTENT, encoding="utf-8")

    mock_rec = _make_mock_record("RFC-TEST-001", "DRAFT")
    mock_rec["file_path"] = str(rfc_file.relative_to(_ROOT)) if rfc_file.is_relative_to(_ROOT) else str(rfc_file)

    with patch.object(rfc_scanner, "get_record", return_value=mock_rec), \
         patch("tasks._find_rfc_file", return_value=rfc_file), \
         patch.object(rfc_scanner, "scan_all", return_value=[]), \
         patch.object(rfc_scanner, "refresh_index", return_value=None), \
         patch("tasks._ROOT", tmp_path), \
         patch.object(rfc_events, "emit", return_value=None):
        result = _rfc_approve(["RFC-TEST-001", "--no-council"], {})

    # Status transition should succeed; no DebateManager interaction
    assert "REVIEW" in result or "✓" in result


def test_rfc_approve_council_mode_with_mock(tmp_path):
    """Council mode creates a debate and writes a council-report skeleton."""
    import rfc_events
    import rfc_scanner
    import tasks as tasks_mod
    from tasks import _rfc_approve

    rfc_file = tmp_path / "RFC-TEST-002.md"
    rfc_file.write_text(
        RFC_MINIMAL_CONTENT.replace("RFC-TEST-001", "RFC-TEST-002"), encoding="utf-8"
    )

    # Build a minimal mock DebateManager module
    mock_dm_instance = MagicMock()
    mock_dm_instance.create_debate.return_value = "abc12345"
    mock_dm_class = MagicMock(return_value=mock_dm_instance)

    mock_dm_mod = MagicMock()
    mock_dm_mod.DebateManager = mock_dm_class

    mock_spec = MagicMock()
    mock_spec.loader = MagicMock()

    mock_rec = _make_mock_record("RFC-TEST-002", "DRAFT")
    mock_rec["file_path"] = str(rfc_file)

    orig_root = tasks_mod._ROOT
    tasks_mod._ROOT = tmp_path
    try:
        with patch.object(rfc_scanner, "get_record", return_value=mock_rec), \
             patch.object(rfc_scanner, "_extract_frontmatter", return_value={"Status": "DRAFT"}), \
             patch("tasks._find_rfc_file", return_value=rfc_file), \
             patch.object(rfc_scanner, "scan_all", return_value=[]), \
             patch.object(rfc_scanner, "refresh_index", return_value=None), \
             patch.object(rfc_events, "emit", return_value=None), \
             patch("importlib.util.spec_from_file_location", return_value=mock_spec), \
             patch("importlib.util.module_from_spec", return_value=mock_dm_mod):
            result = _rfc_approve(["RFC-TEST-002"], {})
    finally:
        tasks_mod._ROOT = orig_root

    # Debate was created with the RFC title as topic
    mock_dm_instance.create_debate.assert_called_once()
    # Transition happened
    assert "REVIEW" in result or "✓" in result


def test_rfc_approve_council_failure_falls_back(tmp_path):
    """If DebateManager raises, approval still completes (best-effort)."""
    import rfc_events
    import rfc_scanner
    import tasks as tasks_mod
    from tasks import _rfc_approve

    rfc_file = tmp_path / "RFC-TEST-003.md"
    rfc_file.write_text(
        RFC_MINIMAL_CONTENT.replace("RFC-TEST-001", "RFC-TEST-003"), encoding="utf-8"
    )

    mock_rec = _make_mock_record("RFC-TEST-003", "DRAFT")
    mock_rec["file_path"] = str(rfc_file)

    orig_root = tasks_mod._ROOT
    tasks_mod._ROOT = tmp_path
    try:
        with patch.object(rfc_scanner, "get_record", return_value=mock_rec), \
             patch("tasks._find_rfc_file", return_value=rfc_file), \
             patch.object(rfc_scanner, "scan_all", return_value=[]), \
             patch.object(rfc_scanner, "refresh_index", return_value=None), \
             patch.object(rfc_events, "emit", return_value=None), \
             patch("importlib.util.spec_from_file_location", side_effect=Exception("debate unavailable")):
            result = _rfc_approve(["RFC-TEST-003"], {})
    finally:
        tasks_mod._ROOT = orig_root

    # Despite the Council failure, transition should still succeed
    assert "REVIEW" in result or "✓" in result


def test_write_council_report_creates_file(tmp_path):
    """_write_council_report writes a markdown file with correct frontmatter."""
    import tasks as tasks_mod
    from tasks import _write_council_report

    learnings_dir = tmp_path / "07-memory/07-memrl"
    orig_root = tasks_mod._ROOT
    tasks_mod._ROOT = tmp_path
    try:
        _write_council_report("RFC-GAP3", "deb00001", "Gap 3 Test RFC")
    finally:
        tasks_mod._ROOT = orig_root

    reports = list(learnings_dir.glob("council-report-rfc-gap3-*.md"))
    assert len(reports) == 1
    content = reports[0].read_text(encoding="utf-8")
    assert "Council-Debate: deb00001" in content
    assert "RFC: RFC-GAP3" in content
    assert "## Decision" in content


def test_write_council_report_idempotent(tmp_path):
    """Calling _write_council_report twice on the same day doesn't overwrite."""
    import tasks as tasks_mod
    from tasks import _write_council_report

    orig_root = tasks_mod._ROOT
    tasks_mod._ROOT = tmp_path
    try:
        _write_council_report("RFC-GAP3", "deb00001", "Topic A")
        _write_council_report("RFC-GAP3", "deb99999", "Topic B")
    finally:
        tasks_mod._ROOT = orig_root

    learnings_dir = tmp_path / "07-memory/07-memrl"
    reports = list(learnings_dir.glob("council-report-rfc-gap3-*.md"))
    assert len(reports) == 1
    # First debate id should be retained
    assert "deb00001" in reports[0].read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# Gap-8: Hive Bulletin integration tests
# ---------------------------------------------------------------------------

def test_rfc_events_emit_appends_to_bulletin(tmp_path):
    """emit() appends an RFC lifecycle entry to bulletin.md (Gap-8)."""
    import rfc_events

    bulletin = tmp_path / "bulletin.md"
    bulletin.write_text("# Hive Bulletin\n", encoding="utf-8")

    orig_path = rfc_events.BULLETIN_PATH
    rfc_events.BULLETIN_PATH = bulletin
    try:
        rfc_events.emit("completed", "RFC-GAP8-TEST", db_path=tmp_path / "nodb.db")
    finally:
        rfc_events.BULLETIN_PATH = orig_path

    content = bulletin.read_text(encoding="utf-8")
    assert "RFC-GAP8-TEST" in content
    assert "RFC Completed" in content
    assert "rfc.completed" in content


def test_rfc_events_emit_bulletin_missing_file_survives(tmp_path):
    """emit() never raises even if bulletin.md is missing."""
    import rfc_events

    orig_path = rfc_events.BULLETIN_PATH
    rfc_events.BULLETIN_PATH = tmp_path / "nonexistent_dir" / "bulletin.md"
    try:
        eid = rfc_events.emit("created", "RFC-SAFE", db_path=tmp_path / "nodb.db")
        assert eid  # still returns a valid event_id
    finally:
        rfc_events.BULLETIN_PATH = orig_path


def test_rfc_events_emit_all_lifecycle_labels(tmp_path):
    """All known lifecycle event types produce a labelled bulletin entry."""
    import rfc_events

    bulletin = tmp_path / "bulletin.md"
    bulletin.write_text("", encoding="utf-8")

    orig_path = rfc_events.BULLETIN_PATH
    rfc_events.BULLETIN_PATH = bulletin
    try:
        for ev in ("created", "promoted", "started", "completed", "cancelled"):
            rfc_events.emit(ev, f"RFC-{ev.upper()}", db_path=tmp_path / "nodb.db")
    finally:
        rfc_events.BULLETIN_PATH = orig_path

    content = bulletin.read_text(encoding="utf-8")
    assert "RFC Created" in content
    assert "RFC Promoted" in content
    assert "RFC Started" in content
    assert "RFC Completed" in content
    assert "RFC Cancelled" in content
