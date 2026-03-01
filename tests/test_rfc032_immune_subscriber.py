"""
RFC-032: ImmuneSubscriber — unit tests

Verifies that ImmuneSubscriber:
  - initialises correctly and subscribes to the event bus
  - ignores non-system_pulse events
  - increments pulse_count on each system_pulse
  - only calls _scan_violations every 6 pulses
  - maps violation counts to the correct threat levels (CLEAN / WARN / CRITICAL)

sqlite3, Path I/O, and the EventBus are mocked so tests run without a live
database or filesystem.
"""
from __future__ import annotations

import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

# ── path bootstrap ─────────────────────────────────────────────────────────────
_SUBSCRIBERS = (
    Path(__file__).parent.parent
    / "08-infrastructure"
    / "02-systems"
    / "hive"
    / "subscribers"
)
if str(_SUBSCRIBERS) not in sys.path:
    sys.path.insert(0, str(_SUBSCRIBERS))

from immune_subscriber import ImmuneSubscriber  # noqa: E402

# ── helpers ────────────────────────────────────────────────────────────────────

def _make_bus() -> MagicMock:
    bus = MagicMock()
    bus.published_events: list[dict] = []
    bus.publish.side_effect = lambda evt: bus.published_events.append(evt)
    return bus


def _make_event(intent: str = "system_pulse") -> MagicMock:
    evt = MagicMock()
    evt.intent = intent
    return evt


def _make_subscriber(bus: MagicMock, tmp_path: Path) -> ImmuneSubscriber:
    return ImmuneSubscriber(event_bus=bus, root_dir=tmp_path)


# ── tests ──────────────────────────────────────────────────────────────────────

class TestImmuneSubscriberInit:
    """Initialisation and bus subscription."""

    def test_immune_subscriber_init(self, tmp_path: Path) -> None:
        """ImmuneSubscriber must create successfully and subscribe to 'immune_service'."""
        bus = _make_bus()
        sub = _make_subscriber(bus, tmp_path)

        assert sub is not None
        assert sub.pulse_count == 0
        bus.subscribe.assert_called_once_with("immune_service", sub.on_pulse)


class TestImmuneSubscriberPulseFiltering:
    """Event filtering behaviour."""

    def test_pulse_skips_non_system_pulse(self, tmp_path: Path) -> None:
        """Events with intent != 'system_pulse' must be silently ignored."""
        bus = _make_bus()
        sub = _make_subscriber(bus, tmp_path)

        for intent in ("health_check", "grant_eu", "snapshot", ""):
            sub.on_pulse(_make_event(intent))

        assert sub.pulse_count == 0, "pulse_count must stay 0 for non-system_pulse events"

    def test_pulse_increments_count(self, tmp_path: Path) -> None:
        """pulse_count must increment by 1 for every system_pulse event."""
        bus = _make_bus()
        sub = _make_subscriber(bus, tmp_path)

        # Patch _scan_violations so we don't hit the filesystem
        sub._scan_violations = MagicMock()

        for expected in range(1, 6):
            sub.on_pulse(_make_event("system_pulse"))
            assert sub.pulse_count == expected


class TestImmuneSubscriberScanTrigger:
    """_scan_violations call cadence."""

    def test_scan_triggered_every_6_pulses(self, tmp_path: Path) -> None:
        """_scan_violations must be called at pulse 6 and 12, but NOT at pulse 3."""
        bus = _make_bus()
        sub = _make_subscriber(bus, tmp_path)
        sub._scan_violations = MagicMock()

        pulse = _make_event("system_pulse")

        # Pulses 1-5: no scan
        for _ in range(5):
            sub.on_pulse(pulse)
        sub._scan_violations.assert_not_called()

        # Pulse 6: scan fires
        sub.on_pulse(pulse)
        assert sub._scan_violations.call_count == 1

        # Pulses 7-11: no additional scan
        for _ in range(5):
            sub.on_pulse(pulse)
        assert sub._scan_violations.call_count == 1

        # Pulse 12: scan fires again
        sub.on_pulse(pulse)
        assert sub._scan_violations.call_count == 2


class TestImmuneSubscriberThreatLevel:
    """Threat-level computation logic."""

    def _run_scan_with_violations(
        self, tmp_path: Path, violation_rows: list[dict], anomaly_rows: list[dict] | None = None
    ) -> str:
        """
        Run _scan_violations with mocked sqlite3 returning the given rows.
        Returns the threat_level string written to threat_overlay.json.
        """
        import json

        bus = _make_bus()
        sub = _make_subscriber(bus, tmp_path)
        sub.pulse_count = 6  # simulate we're at a scan cycle

        # Build fake DB connection/cursor chain
        mock_viol_cursor = MagicMock()
        mock_viol_cursor.fetchall.return_value = [
            MagicMock(**{"keys.return_value": list(row.keys()), "__iter__": lambda s, row=row: iter(row.items())})
            for row in violation_rows
        ]
        mock_anom_cursor = MagicMock()
        mock_anom_cursor.fetchall.return_value = [
            MagicMock(**{"keys.return_value": list(row.keys()), "__iter__": lambda s, row=row: iter(row.items())})
            for row in (anomaly_rows or [])
        ]

        mock_conn = MagicMock()
        # First execute call → violations, second → anomalies
        mock_conn.execute.side_effect = [mock_viol_cursor, mock_anom_cursor]
        mock_conn.__enter__ = MagicMock(return_value=mock_conn)
        mock_conn.__exit__ = MagicMock(return_value=False)

        # Make l0_audit.db appear to exist
        fake_db = tmp_path / "l0_audit.db"
        fake_db.touch()

        with patch("sqlite3.connect", return_value=mock_conn):
            # sqlite3.Row used via row_factory — make dict(row) work by patching
            # row_factory assignment has no side effect in mock, but fetchall rows
            # need to behave like dicts.  We patch _scan_violations internals via
            # a simpler approach: return plain dicts directly.
            mock_conn.row_factory = None

            # Override fetchall to return plain dicts (bypass sqlite3.Row)
            mock_conn.execute.side_effect = None

            class _FakeCursor:
                def __init__(self, rows):
                    self._rows = rows

                def fetchall(self):
                    return self._rows

            call_count = [0]

            def _fake_execute(sql, *args, **kwargs):
                call_count[0] += 1
                if call_count[0] == 1:
                    return _FakeCursor(violation_rows)
                return _FakeCursor(anomaly_rows or [])

            mock_conn.execute = _fake_execute
            mock_conn.close = MagicMock()

            sub._scan_violations()

        overlay_path = tmp_path / "07-memory" / "08-cache" / "threat_overlay.json"
        assert overlay_path.exists(), "threat_overlay.json was not written"
        data = json.loads(overlay_path.read_text())
        return data["threat_level"]

    def test_threat_level_clean(self, tmp_path: Path) -> None:
        """0 violations in 24h → threat_level == CLEAN."""
        level = self._run_scan_with_violations(tmp_path, violation_rows=[])
        assert level == "CLEAN"

    def test_threat_level_warn(self, tmp_path: Path) -> None:
        """3 violations in 24h → threat_level == WARN."""
        rows = [
            {"rule_id": f"R{i}", "file_path": f"/f{i}", "severity": "medium", "created_at": "2026-02-27T00:00:00"}
            for i in range(3)
        ]
        level = self._run_scan_with_violations(tmp_path, violation_rows=rows)
        assert level == "WARN"

    def test_threat_level_critical(self, tmp_path: Path) -> None:
        """7 violations in 24h → threat_level == CRITICAL."""
        rows = [
            {"rule_id": f"R{i}", "file_path": f"/f{i}", "severity": "high", "created_at": "2026-02-27T00:00:00"}
            for i in range(7)
        ]
        level = self._run_scan_with_violations(tmp_path, violation_rows=rows)
        assert level == "CRITICAL"
