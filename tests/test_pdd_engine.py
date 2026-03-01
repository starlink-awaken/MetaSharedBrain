"""
Tests for PDD Engine (RFC-020): brain pdd-status, propose, close commands.
"""
import sqlite3
import sys
from pathlib import Path

# Add bridge to path
ROOT_DIR = Path(__file__).parent.parent.resolve()
BRIDGE_DIR = ROOT_DIR / "10-support/03-bridge"
sys.path.insert(0, str(BRIDGE_DIR))


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_pdd_db(tmp_path: Path) -> sqlite3.Connection:
    """Create an in-memory-like temp DB with PDD tables."""
    db_path = tmp_path / "HIVE_CORE.db"
    conn = sqlite3.connect(str(db_path))
    conn.executescript("""
        CREATE TABLE rfcs (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'DRAFT',
            type TEXT NOT NULL DEFAULT 'RFC',
            owner TEXT NOT NULL DEFAULT '@Prime',
            layer TEXT DEFAULT 'L4',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            file_path TEXT,
            description TEXT
        );
        CREATE TABLE tasks (
            id TEXT PRIMARY KEY,
            rfc_id TEXT REFERENCES rfcs(id) ON DELETE SET NULL,
            title TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending',
            priority TEXT NOT NULL DEFAULT 'P2',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );
        CREATE TABLE retros (
            id TEXT PRIMARY KEY,
            rfc_id TEXT REFERENCES rfcs(id) ON DELETE SET NULL,
            summary TEXT,
            lessons TEXT,
            created_at TEXT NOT NULL,
            file_path TEXT
        );
    """)
    conn.commit()
    return conn


def _seed_rfcs(conn: sqlite3.Connection):
    now = "2026-02-27T00:00:00"
    conn.executemany("""
        INSERT INTO rfcs (id, title, status, type, owner, layer, created_at, updated_at)
        VALUES (?, ?, ?, 'RFC', '@Prime', 'L4', ?, ?)
    """, [
        ("RFC-011", "Security Remediation", "IMPLEMENTED", now, now),
        ("RFC-019", "SkillForge", "IMPLEMENTED", now, now),
        ("RFC-020", "PDD Engine", "DRAFT", now, now),
        ("RFC-030", "CRDT Sync", "PLANNED", now, now),
    ])
    conn.commit()


# ---------------------------------------------------------------------------
# Import the mixin
# ---------------------------------------------------------------------------

from brain_governance_mixin import BrainGovernanceMixin  # noqa: E402


class FakeBrain(BrainGovernanceMixin):
    """Minimal stub for testing PDD methods."""
    def __init__(self, tmp_root: Path):
        self._tmp_root = tmp_root

    def _pdd_db(self):
        return sqlite3.connect(str(self._tmp_root / "HIVE_CORE.db"))

    def _run_script(self, *args, **kwargs):
        return "OK"


# ---------------------------------------------------------------------------
# pdd_status tests
# ---------------------------------------------------------------------------

def test_pdd_status_active_filter(tmp_path):
    """pdd_status with filter=active shows only DRAFT/WIP/REVIEW."""
    conn = _make_pdd_db(tmp_path)
    _seed_rfcs(conn)
    conn.close()

    # Patch ROOT_DIR so _pdd_db points to tmp
    import brain_governance_mixin as bgm
    orig = bgm.ROOT_DIR
    bgm.ROOT_DIR = tmp_path
    try:
        b = FakeBrain(tmp_path)
        out = b.pdd_status("active")
        assert "RFC-020" in out
        assert "RFC-011" not in out  # IMPLEMENTED excluded
        assert "RFC-030" not in out  # PLANNED excluded
    finally:
        bgm.ROOT_DIR = orig


def test_pdd_status_all_filter(tmp_path):
    """pdd_status with filter=all shows every RFC."""
    conn = _make_pdd_db(tmp_path)
    _seed_rfcs(conn)
    conn.close()

    import brain_governance_mixin as bgm
    bgm.ROOT_DIR = tmp_path
    b = FakeBrain(tmp_path)
    out = b.pdd_status("all")
    assert "RFC-011" in out
    assert "RFC-020" in out
    assert "RFC-030" in out
    bgm.ROOT_DIR = ROOT_DIR


def test_pdd_status_summary_counts(tmp_path):
    """pdd_status summary line shows correct counts."""
    conn = _make_pdd_db(tmp_path)
    _seed_rfcs(conn)
    conn.close()

    import brain_governance_mixin as bgm
    bgm.ROOT_DIR = tmp_path
    b = FakeBrain(tmp_path)
    out = b.pdd_status("all")
    assert "4 total" in out
    assert "2 IMPLEMENTED" in out
    assert "1 DRAFT" in out
    assert "1 PLANNED" in out
    bgm.ROOT_DIR = ROOT_DIR


def test_pdd_status_shows_task_summary(tmp_path):
    """pdd_status includes task summary when tasks exist."""
    conn = _make_pdd_db(tmp_path)
    _seed_rfcs(conn)
    now = "2026-02-27T00:00:00"
    conn.execute("INSERT INTO tasks VALUES ('T-001','RFC-020','Task A','done','P1',?,?)", (now, now))
    conn.execute("INSERT INTO tasks VALUES ('T-002','RFC-020','Task B','pending','P2',?,?)", (now, now))
    conn.commit()
    conn.close()

    import brain_governance_mixin as bgm
    bgm.ROOT_DIR = tmp_path
    b = FakeBrain(tmp_path)
    out = b.pdd_status("all")
    assert "TASKS" in out
    assert "1 done" in out
    assert "1 pending" in out
    bgm.ROOT_DIR = ROOT_DIR


# ---------------------------------------------------------------------------
# pdd_propose tests
# ---------------------------------------------------------------------------

def test_pdd_propose_creates_file_and_db_record(tmp_path):
    """pdd_propose creates a new RFC MD file and DB record."""
    conn = _make_pdd_db(tmp_path)
    _seed_rfcs(conn)
    conn.close()

    # Create required draft dir
    draft_dir = tmp_path / "04-governance" / "01-rfc" / "drafts"
    draft_dir.mkdir(parents=True)

    import brain_governance_mixin as bgm
    bgm.ROOT_DIR = tmp_path
    b = FakeBrain(tmp_path)
    out = b.pdd_propose("My Test Proposal")
    assert "✅" in out
    assert "RFC-031" in out  # next after max(011,019,020,030) → 031
    assert "Registered in HIVE_CORE.db" in out

    # Check DB record
    conn2 = sqlite3.connect(str(tmp_path / "HIVE_CORE.db"))
    row = conn2.execute("SELECT id, status FROM rfcs WHERE id='RFC-031'").fetchone()
    assert row is not None
    assert row[1] == "DRAFT"
    conn2.close()
    bgm.ROOT_DIR = ROOT_DIR


def test_pdd_propose_no_title_returns_usage(tmp_path):
    """pdd_propose with empty title returns usage string."""
    _make_pdd_db(tmp_path)
    import brain_governance_mixin as bgm
    bgm.ROOT_DIR = tmp_path
    b = FakeBrain(tmp_path)
    out = b.pdd_propose("")
    assert "Usage" in out
    bgm.ROOT_DIR = ROOT_DIR


def test_pdd_propose_increments_id_correctly(tmp_path):
    """pdd_propose picks max+1, skipping non-sequential IDs."""
    conn = _make_pdd_db(tmp_path)
    now = "2026-02-27T00:00:00"
    # Insert RFC-099 as max
    conn.execute("INSERT INTO rfcs VALUES ('RFC-099','Foo','DRAFT','RFC','@Prime','L4',?,?,NULL,NULL)", (now, now))
    conn.commit()
    conn.close()

    draft_dir = tmp_path / "04-governance" / "01-rfc" / "drafts"
    draft_dir.mkdir(parents=True)

    import brain_governance_mixin as bgm
    bgm.ROOT_DIR = tmp_path
    b = FakeBrain(tmp_path)
    out = b.pdd_propose("Next One")
    assert "RFC-100" in out
    bgm.ROOT_DIR = ROOT_DIR


# ---------------------------------------------------------------------------
# pdd_close tests
# ---------------------------------------------------------------------------

def test_pdd_close_success(tmp_path):
    """pdd_close succeeds when all tasks are done."""
    conn = _make_pdd_db(tmp_path)
    now = "2026-02-27T00:00:00"
    conn.execute("INSERT INTO rfcs VALUES ('RFC-021','Test RFC','ACTIVE','RFC','@Prime','L4',?,?,NULL,NULL)", (now, now))
    conn.execute("INSERT INTO tasks VALUES ('T-001','RFC-021','Task A','done','P1',?,?)", (now, now))
    conn.commit()
    conn.close()

    report_dir = tmp_path / "09-output" / "01-reports"
    report_dir.mkdir(parents=True)

    import brain_governance_mixin as bgm
    bgm.ROOT_DIR = tmp_path
    b = FakeBrain(tmp_path)
    out = b.pdd_close("RFC-021")
    assert "✅" in out
    assert "CLOSED" in out
    assert "Retro created" in out

    conn2 = sqlite3.connect(str(tmp_path / "HIVE_CORE.db"))
    status = conn2.execute("SELECT status FROM rfcs WHERE id='RFC-021'").fetchone()[0]
    assert status == "CLOSED"
    conn2.close()
    bgm.ROOT_DIR = ROOT_DIR


def test_pdd_close_blocks_on_pending_tasks(tmp_path):
    """pdd_close refuses if pending tasks remain."""
    conn = _make_pdd_db(tmp_path)
    now = "2026-02-27T00:00:00"
    conn.execute("INSERT INTO rfcs VALUES ('RFC-022','Blocked RFC','ACTIVE','RFC','@Prime','L4',?,?,NULL,NULL)", (now, now))
    conn.execute("INSERT INTO tasks VALUES ('T-001','RFC-022','Pending Task','pending','P1',?,?)", (now, now))
    conn.commit()
    conn.close()

    import brain_governance_mixin as bgm
    bgm.ROOT_DIR = tmp_path
    b = FakeBrain(tmp_path)
    out = b.pdd_close("RFC-022")
    assert "❌" in out
    assert "not done" in out or "1 task" in out

    conn2 = sqlite3.connect(str(tmp_path / "HIVE_CORE.db"))
    status = conn2.execute("SELECT status FROM rfcs WHERE id='RFC-022'").fetchone()[0]
    assert status == "ACTIVE"  # not changed
    conn2.close()
    bgm.ROOT_DIR = ROOT_DIR


def test_pdd_close_unknown_rfc(tmp_path):
    """pdd_close returns error for unknown RFC ID."""
    _make_pdd_db(tmp_path)

    import brain_governance_mixin as bgm
    bgm.ROOT_DIR = tmp_path
    b = FakeBrain(tmp_path)
    out = b.pdd_close("RFC-999")
    assert "❌" in out
    assert "not found" in out
    bgm.ROOT_DIR = ROOT_DIR


def test_pdd_close_already_closed(tmp_path):
    """pdd_close warns if RFC is already CLOSED."""
    conn = _make_pdd_db(tmp_path)
    now = "2026-02-27T00:00:00"
    conn.execute("INSERT INTO rfcs VALUES ('RFC-023','Done RFC','CLOSED','RFC','@Prime','L4',?,?,NULL,NULL)", (now, now))
    conn.commit()
    conn.close()

    import brain_governance_mixin as bgm
    bgm.ROOT_DIR = tmp_path
    b = FakeBrain(tmp_path)
    out = b.pdd_close("RFC-023")
    assert "already CLOSED" in out
    bgm.ROOT_DIR = ROOT_DIR


def test_pdd_close_creates_retro_file(tmp_path):
    """pdd_close creates a retro .md file at the expected path."""
    conn = _make_pdd_db(tmp_path)
    now = "2026-02-27T00:00:00"
    conn.execute("INSERT INTO rfcs VALUES ('RFC-024','Retro RFC','ACTIVE','RFC','@Prime','L4',?,?,NULL,NULL)", (now, now))
    conn.commit()
    conn.close()

    report_dir = tmp_path / "09-output" / "01-reports"
    report_dir.mkdir(parents=True)

    import brain_governance_mixin as bgm
    bgm.ROOT_DIR = tmp_path
    b = FakeBrain(tmp_path)
    b.pdd_close("RFC-024")

    retro_files = list(report_dir.glob("retro-RFC-024-*.md"))
    assert len(retro_files) == 1
    content = retro_files[0].read_text()
    assert "Type: Retro" in content
    bgm.ROOT_DIR = ROOT_DIR
