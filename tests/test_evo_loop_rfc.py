"""Tests for EvoLoop._write_rfc_draft() — Gap-5."""

from __future__ import annotations

import sys
from pathlib import Path
from unittest.mock import patch

# Ensure the governance package is importable
_ROOT = Path(__file__).resolve().parents[1]
_GOV = _ROOT / "08-infrastructure" / "02-systems" / "governance"
if str(_GOV.parent) not in sys.path:
    sys.path.insert(0, str(_GOV.parent))

from governance.evo_loop import EvoLoop  # noqa: E402

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_proposal(**kwargs) -> dict:
    base = {
        "type": "defensive_barrier",
        "actor": "test-actor",
        "action": "forbidden_write",
        "target": "07-memory/secrets",
        "occurrence_count": 42,
        "change": "Inject barrier for actor test-actor",
        "threat": {"level": "HIGH"},
    }
    base.update(kwargs)
    return base


# ---------------------------------------------------------------------------
# Test 1: creates file with correct frontmatter
# ---------------------------------------------------------------------------

def test_write_rfc_draft_creates_file(tmp_path):
    """_write_rfc_draft() creates RFC-EVO-001.md with correct frontmatter."""
    loop = EvoLoop()
    drafts_dir = tmp_path / "drafts"
    drafts_dir.mkdir()

    proposal = _make_proposal()

    with (
        patch("governance.evo_loop._ROOT", tmp_path),
        patch("rfc_events.emit", return_value="fake-uuid"),
        patch.object(Path, "glob", return_value=[]),  # no existing RFC-EVO files
    ):
        # Patch the drafts directory lookup inside _write_rfc_draft
        with patch(
            "governance.evo_loop._ROOT",
            new_callable=lambda: type(
                "FakeRoot", (), {"__truediv__": lambda s, p: tmp_path / p}
            ),
        ):
            pass  # nested patch not needed — use direct approach

    # Use a cleaner approach: override _ROOT via monkeypatching the module
    import governance.evo_loop as evo_mod

    real_root = evo_mod._ROOT
    evo_mod._ROOT = tmp_path

    # Create the expected directory structure
    (tmp_path / "04-governance" / "01-rfc" / "drafts").mkdir(parents=True, exist_ok=True)

    try:
        with patch("rfc_events.emit", return_value="fake-uuid"):
            loop._write_rfc_draft(proposal)
    finally:
        evo_mod._ROOT = real_root

    rfc_file = tmp_path / "04-governance" / "01-rfc" / "drafts" / "RFC-EVO-001.md"
    assert rfc_file.exists(), "RFC-EVO-001.md was not created"

    content = rfc_file.read_text()
    assert "ID: RFC-EVO-001" in content
    assert "Status: DRAFT" in content
    assert "Owner: '@EvoLoop'" in content
    assert "Strategy: Evolution" in content
    assert "Actor**: test-actor" in content
    assert "Action**: forbidden_write" in content
    assert "Occurrences**: 42" in content
    assert "Inject barrier for actor test-actor" in content


# ---------------------------------------------------------------------------
# Test 2: increments numbering with pre-existing RFC-EVO files
# ---------------------------------------------------------------------------

def test_write_rfc_draft_increments_number(tmp_path):
    """RFC-EVO-NNN counter increments based on existing files."""
    import governance.evo_loop as evo_mod

    drafts_dir = tmp_path / "04-governance" / "01-rfc" / "drafts"
    drafts_dir.mkdir(parents=True)

    # Seed two pre-existing RFC-EVO files
    (drafts_dir / "RFC-EVO-001.md").write_text("existing")
    (drafts_dir / "RFC-EVO-002.md").write_text("existing")

    real_root = evo_mod._ROOT
    evo_mod._ROOT = tmp_path

    loop = EvoLoop()
    try:
        with patch("rfc_events.emit", return_value="fake-uuid"):
            loop._write_rfc_draft(_make_proposal())
    finally:
        evo_mod._ROOT = real_root

    assert (drafts_dir / "RFC-EVO-003.md").exists(), "Should create RFC-EVO-003.md"


# ---------------------------------------------------------------------------
# Test 3: exception safety — never propagates
# ---------------------------------------------------------------------------

def test_write_rfc_draft_never_propagates(tmp_path):
    """If writing the file raises, _write_rfc_draft() swallows and logs."""
    import governance.evo_loop as evo_mod

    real_root = evo_mod._ROOT
    evo_mod._ROOT = tmp_path

    loop = EvoLoop()
    # Don't create the drafts directory — mkdir will succeed (parents=True),
    # but we can force an OSError by patching Path.write_text.
    try:
        with patch.object(Path, "write_text", side_effect=OSError("disk full")):
            # Must NOT raise
            loop._write_rfc_draft(_make_proposal())
    finally:
        evo_mod._ROOT = real_root


# ---------------------------------------------------------------------------
# Test 4: rfc_events.emit is called with correct arguments
# ---------------------------------------------------------------------------

def test_write_rfc_draft_emits_rfc_created(tmp_path):
    """rfc_events.emit('created', 'RFC-EVO-001', {'source': 'evo_loop'}) is called."""
    import governance.evo_loop as evo_mod

    drafts_dir = tmp_path / "04-governance" / "01-rfc" / "drafts"
    drafts_dir.mkdir(parents=True)

    real_root = evo_mod._ROOT
    evo_mod._ROOT = tmp_path

    loop = EvoLoop()
    try:
        with patch("rfc_events.emit") as mock_emit:
            loop._write_rfc_draft(_make_proposal())
    finally:
        evo_mod._ROOT = real_root

    mock_emit.assert_called_once_with(
        "created", "RFC-EVO-001", {"source": "evo_loop"}
    )


# ---------------------------------------------------------------------------
# Test 5: _log_outcome calls _write_rfc_draft when applied=True
# ---------------------------------------------------------------------------

def test_log_outcome_calls_write_rfc_draft_when_applied(tmp_path):
    """_log_outcome(applied=True) triggers _write_rfc_draft."""
    import governance.evo_loop as evo_mod

    real_root = evo_mod._ROOT
    evo_mod._ROOT = tmp_path

    # Ensure patterns dir exists
    (tmp_path / "07-memory" / "05-knowledge" / "patterns").mkdir(parents=True)
    (tmp_path / "04-governance" / "01-rfc" / "drafts").mkdir(parents=True)

    # Override PATTERNS_DIR
    real_pd = evo_mod.PATTERNS_DIR
    evo_mod.PATTERNS_DIR = tmp_path / "07-memory" / "05-knowledge" / "patterns"

    loop = EvoLoop()
    called = []

    def fake_write_rfc(proposal):
        called.append(proposal)

    loop._write_rfc_draft = fake_write_rfc

    proposal = _make_proposal()
    try:
        loop._log_outcome(proposal, applied=True)
    finally:
        evo_mod._ROOT = real_root
        evo_mod.PATTERNS_DIR = real_pd

    assert len(called) == 1, "_write_rfc_draft should be called once when applied=True"


# ---------------------------------------------------------------------------
# Test 6: _log_outcome does NOT call _write_rfc_draft when applied=False
# ---------------------------------------------------------------------------

def test_log_outcome_skips_write_rfc_draft_when_not_applied(tmp_path):
    """_log_outcome(applied=False) does NOT trigger _write_rfc_draft."""
    import governance.evo_loop as evo_mod

    real_root = evo_mod._ROOT
    evo_mod._ROOT = tmp_path

    (tmp_path / "07-memory" / "05-knowledge" / "patterns").mkdir(parents=True)

    real_pd = evo_mod.PATTERNS_DIR
    evo_mod.PATTERNS_DIR = tmp_path / "07-memory" / "05-knowledge" / "patterns"

    loop = EvoLoop()
    called = []

    def fake_write_rfc(proposal):
        called.append(proposal)  # pragma: no cover

    loop._write_rfc_draft = fake_write_rfc

    try:
        loop._log_outcome(_make_proposal(), applied=False, reason="governor_rejected")
    finally:
        evo_mod._ROOT = real_root
        evo_mod.PATTERNS_DIR = real_pd

    assert called == [], "_write_rfc_draft should NOT be called when applied=False"
