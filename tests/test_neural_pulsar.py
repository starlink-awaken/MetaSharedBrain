"""
Tests for NeuralPulsar — 5D Cognitive Loop (RFC-016).
"""

from __future__ import annotations

import json
import time
from pathlib import Path

import pytest

# ---------------------------------------------------------------------------
# Path setup
# ---------------------------------------------------------------------------
ROOT_DIR = Path(__file__).parent.parent


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def tmp_root(tmp_path: Path) -> Path:
    """Minimal SharedBrain-like tree for pulsar tests."""
    (tmp_path / "07-memory" / "04-sqlite").mkdir(parents=True)
    (tmp_path / "07-memory" / "05-state").mkdir(parents=True)
    (tmp_path / "07-memory" / "06-feedback").mkdir(parents=True)
    (tmp_path / "07-memory" / "02-state").mkdir(parents=True)
    (tmp_path / "04-governance" / "01-rfc" / "drafts").mkdir(parents=True)
    return tmp_path


@pytest.fixture()
def soft_pulsar(tmp_root: Path, monkeypatch: pytest.MonkeyPatch):
    """NeuralPulsar in SOFT_MODE with a tiny interval."""
    monkeypatch.delenv("SHAREDBRAIN_PULSAR_MODE", raising=False)
    from neural_pulsar import NeuralPulsar  # type: ignore[import]

    p = NeuralPulsar(root_dir=tmp_root, interval_seconds=1)
    yield p
    if p._running:
        p.stop()


@pytest.fixture()
def full_pulsar(tmp_root: Path, monkeypatch: pytest.MonkeyPatch):
    """NeuralPulsar in FULL_MODE with a tiny interval."""
    monkeypatch.setenv("SHAREDBRAIN_PULSAR_MODE", "FULL")
    from neural_pulsar import NeuralPulsar  # type: ignore[import]

    p = NeuralPulsar(root_dir=tmp_root, interval_seconds=1)
    yield p
    if p._running:
        p.stop()


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


class TestNeuralPulsarModes:
    # 1. Default mode is SOFT when env var absent
    def test_default_mode_is_soft(self, tmp_root: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv("SHAREDBRAIN_PULSAR_MODE", raising=False)
        from neural_pulsar import NeuralPulsar  # type: ignore[import]

        p = NeuralPulsar(root_dir=tmp_root)
        assert p.mode == NeuralPulsar.SOFT_MODE

    # 2. Env var sets FULL_MODE
    def test_env_var_sets_full_mode(self, tmp_root: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("SHAREDBRAIN_PULSAR_MODE", "FULL")
        from neural_pulsar import NeuralPulsar  # type: ignore[import]

        p = NeuralPulsar(root_dir=tmp_root)
        assert p.mode == NeuralPulsar.FULL_MODE

    # 3. SOFT_MODE proposals are logged, not executed
    def test_soft_mode_proposals_logged_not_executed(self, soft_pulsar) -> None:
        proposals = ["flush_pending_events:ratio=0.600", "checkpoint_wal_files:total_bytes=1024"]
        result = soft_pulsar.act(proposals)
        assert result["executed"] == 0
        assert result["logged"] == len(proposals)
        # Check log file was written
        log_path = soft_pulsar.root_dir / "07-memory" / "06-feedback" / "pulsar-proposals.log"
        assert log_path.exists()
        content = log_path.read_text(encoding="utf-8")
        assert "flush_pending_events" in content
        assert "checkpoint_wal_files" in content

    # 4. Single cycle completes without raising
    def test_single_cycle_no_error(self, soft_pulsar) -> None:
        report = soft_pulsar.run_cycle()
        assert report["cycle"] == 1
        assert "signals" in report
        assert "proposals" in report
        assert "actions" in report
        assert "evaluation" in report
        assert report["duration_s"] >= 0.0

    # 5. Heartbeat file written after cycle
    def test_heartbeat_file_written(self, soft_pulsar) -> None:
        soft_pulsar.run_cycle()
        hb_path = soft_pulsar.root_dir / "07-memory" / "05-state" / "pulsar_heartbeat.json"
        assert hb_path.exists()
        data = json.loads(hb_path.read_text(encoding="utf-8"))
        assert data["cycle_count"] == 1
        assert data["last_beat"] is not None
        assert data["mode"] == "SOFT"

    # 6. get_status returns correct structure
    def test_get_status_structure(self, soft_pulsar) -> None:
        status = soft_pulsar.get_status()
        for key in ("mode", "running", "cycle_count", "last_beat", "next_beat"):
            assert key in status, f"Missing key in status: {key}"
        assert status["mode"] == "SOFT"
        assert status["running"] is False

    # 7. start/stop lifecycle
    def test_start_stop_lifecycle(self, soft_pulsar) -> None:
        assert not soft_pulsar._running
        soft_pulsar.start(daemon=True)
        assert soft_pulsar._running
        # Wait for at least one cycle
        deadline = time.time() + 10
        while soft_pulsar._cycle_count == 0 and time.time() < deadline:
            time.sleep(0.1)
        soft_pulsar.stop()
        assert not soft_pulsar._running
        assert soft_pulsar._cycle_count >= 1

    # 8. Multiple start() calls are idempotent
    def test_start_is_idempotent(self, soft_pulsar) -> None:
        soft_pulsar.start(daemon=True)
        thread_before = soft_pulsar._thread
        soft_pulsar.start(daemon=True)  # should be no-op
        assert soft_pulsar._thread is thread_before
        soft_pulsar.stop()

    # 9. cycle_count increments correctly
    def test_cycle_count_increments(self, soft_pulsar) -> None:
        soft_pulsar.run_cycle()
        soft_pulsar.run_cycle()
        assert soft_pulsar._cycle_count == 2

    # 10. evolve() writes RFC draft after 3 consecutive identical patterns
    def test_evolve_drafts_rfc_after_pattern_repeats(self, soft_pulsar) -> None:
        pattern = "flush_pending_events"
        drafts_dir = soft_pulsar.root_dir / "04-governance" / "01-rfc" / "drafts"

        for i in range(3):
            # Manually drive the cycle counter so patterns appear "consecutive"
            soft_pulsar._cycle_count = i + 1
            evaluation = {"cycle": i + 1, "score": 0.5, "patterns": [pattern], "mode": "SOFT"}
            soft_pulsar.evolve(evaluation)

        draft_files = list(drafts_dir.glob("RFC-DRAFT-pulsar-flush-pending-events-*.md"))
        assert len(draft_files) >= 1
        content = draft_files[0].read_text(encoding="utf-8")
        assert pattern in content
