"""
Tests for RFC-035 Phase 2: GovernancePulseSubscriber
"""

import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

# ── path bootstrap ─────────────────────────────────────────────────────────
_SYSTEMS = Path(__file__).parent.parent / "08-infrastructure" / "02-systems"
for _p in (
    str(_SYSTEMS),
    str(_SYSTEMS / "hive"),
    str(_SYSTEMS / "hive" / "subscribers"),
):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from governance_pulse_subscriber import GovernancePulseSubscriber  # noqa: E402

# ─────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────

def make_event(intent: str = "system_pulse") -> SimpleNamespace:
    return SimpleNamespace(intent=intent)


def make_bus() -> MagicMock:
    bus = MagicMock()
    bus.subscribe = MagicMock()
    bus.publish = MagicMock()
    return bus


# ─────────────────────────────────────────────────────────────────
# Test 1: init — registers on bus
# ─────────────────────────────────────────────────────────────────

def test_init_registers_on_bus(tmp_path):
    bus = make_bus()
    sub = GovernancePulseSubscriber(bus, tmp_path, scan_interval=2)

    assert sub.pulse_count == 0
    assert sub.scan_interval == 2
    bus.subscribe.assert_called_once_with("governance_pulse", sub.on_pulse)


# ─────────────────────────────────────────────────────────────────
# Test 2: wrong intent is ignored
# ─────────────────────────────────────────────────────────────────

def test_ignores_non_pulse_events(tmp_path):
    bus = make_bus()
    sub = GovernancePulseSubscriber(bus, tmp_path, scan_interval=1)

    with patch.object(sub, "_scan") as mock_scan:
        sub.on_pulse(make_event("other_event"))
        mock_scan.assert_not_called()
        assert sub.pulse_count == 0


# ─────────────────────────────────────────────────────────────────
# Test 3: pulse counting — L1 scan triggered at correct interval
# ─────────────────────────────────────────────────────────────────

def test_l1_scan_triggered_at_interval(tmp_path):
    bus = make_bus()
    sub = GovernancePulseSubscriber(bus, tmp_path, scan_interval=2)

    with patch.object(sub, "_scan") as mock_scan:
        # pulse 1 — no scan yet
        sub.on_pulse(make_event())
        mock_scan.assert_not_called()

        # pulse 2 — L1 scan should fire (2 % 2 == 0, not a multiple of 12 or 48)
        sub.on_pulse(make_event())
        mock_scan.assert_called_once_with(level=1)


# ─────────────────────────────────────────────────────────────────
# Test 4: L2 scan triggered at 6x interval
# ─────────────────────────────────────────────────────────────────

def test_l2_scan_triggered_at_6x_interval(tmp_path):
    bus = make_bus()
    sub = GovernancePulseSubscriber(bus, tmp_path, scan_interval=1)

    with patch.object(sub, "_scan") as mock_scan:
        # pulse 6 — should trigger L2 (6 % 6 == 0), not L1
        for _ in range(5):
            sub.on_pulse(make_event())
        mock_scan.reset_mock()

        sub.on_pulse(make_event())  # pulse 6
        mock_scan.assert_called_once_with(level=2)


# ─────────────────────────────────────────────────────────────────
# Test 5: L3 (full) scan triggered at 24x interval
# ─────────────────────────────────────────────────────────────────

def test_l3_full_scan_triggered_at_24x_interval(tmp_path):
    bus = make_bus()
    sub = GovernancePulseSubscriber(bus, tmp_path, scan_interval=1)

    with patch.object(sub, "_scan") as mock_scan:
        for _ in range(23):
            sub.on_pulse(make_event())
        mock_scan.reset_mock()

        sub.on_pulse(make_event())  # pulse 24
        mock_scan.assert_called_once_with(level=3)


# ─────────────────────────────────────────────────────────────────
# Test 6: _recent_md_files — returns only recently modified files
# ─────────────────────────────────────────────────────────────────

def test_recent_md_files_filtering(tmp_path):
    bus = make_bus()
    sub = GovernancePulseSubscriber(bus, tmp_path)

    # Create two .md files; one "old" (mtime faked via os.utime in path)
    old_file = tmp_path / "old.md"
    new_file = tmp_path / "new.md"
    old_file.write_text("old")
    new_file.write_text("new")

    import os
    import time
    old_ts = time.time() - 7200  # 2 hours ago
    os.utime(str(old_file), (old_ts, old_ts))

    results = sub._recent_md_files(hours=1)
    rel_paths = [Path(r).name for r in results]

    assert "new.md" in rel_paths
    assert "old.md" not in rel_paths


# ─────────────────────────────────────────────────────────────────
# Test 7: _scan emits governance.violation event on errors
# ─────────────────────────────────────────────────────────────────

def test_scan_emits_violation_event_on_errors(tmp_path):
    bus = make_bus()
    sub = GovernancePulseSubscriber(bus, tmp_path)

    with patch.object(sub, "_recent_md_files", return_value=["foo.md"]):
        with patch.object(sub, "_run_check", return_value=["ERROR: foo.md — missing frontmatter"]):
            sub._scan(level=1)

    bus.publish.assert_called_once()
    call_args = bus.publish.call_args
    assert call_args[0][0] == "governance.violation"
    payload = call_args[0][1]
    assert payload["error_count"] == 1


# ─────────────────────────────────────────────────────────────────
# Test 8: _scan does NOT emit event when 0 errors
# ─────────────────────────────────────────────────────────────────

def test_scan_no_event_on_clean(tmp_path):
    bus = make_bus()
    sub = GovernancePulseSubscriber(bus, tmp_path)

    with patch.object(sub, "_recent_md_files", return_value=["bar.md"]):
        with patch.object(sub, "_run_check", return_value=[]):
            sub._scan(level=1)

    bus.publish.assert_not_called()


# ─────────────────────────────────────────────────────────────────
# Test 9: skips scan if no recent files (L1/L2)
# ─────────────────────────────────────────────────────────────────

def test_scan_skips_on_no_recent_files(tmp_path):
    bus = make_bus()
    sub = GovernancePulseSubscriber(bus, tmp_path)

    with patch.object(sub, "_recent_md_files", return_value=[]):
        with patch.object(sub, "_run_check") as mock_check:
            sub._scan(level=1)
            mock_check.assert_not_called()


# ─────────────────────────────────────────────────────────────────
# Test 10: missing governance_check.py logs warning and returns
# ─────────────────────────────────────────────────────────────────

def test_run_check_missing_governance_script(tmp_path):
    bus = make_bus()
    sub = GovernancePulseSubscriber(bus, tmp_path)
    # governance_check.py doesn't exist in tmp_path

    errors = sub._run_check(targets=None)
    assert errors == []
