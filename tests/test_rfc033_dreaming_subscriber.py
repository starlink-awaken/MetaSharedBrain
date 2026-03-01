"""
Tests for RFC-033: DreamingSubscriber — Subconscious Dreaming Phase 1
"""

import json
import sqlite3
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

# ── path bootstrap ────────────────────────────────────────────────────────────
_SYSTEMS = Path(__file__).parent.parent / "08-infrastructure" / "02-systems"
for _p in (str(_SYSTEMS), str(_SYSTEMS / "hive"), str(_SYSTEMS / "hive" / "subscribers")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from dreaming_subscriber import DreamingSubscriber  # noqa: E402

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
# Test 1: init — subscriber created and registered on bus
# ─────────────────────────────────────────────────────────────────

def test_dreaming_subscriber_init(tmp_path):
    bus = make_bus()
    subscriber = DreamingSubscriber(event_bus=bus, root_dir=tmp_path)

    assert subscriber.pulse_count == 0
    assert subscriber.dream_interval == 4
    assert subscriber.root_dir == tmp_path
    assert subscriber.memory is None
    bus.subscribe.assert_called_once_with("dreaming_service", subscriber.on_pulse)


# ─────────────────────────────────────────────────────────────────
# Test 2: non-system_pulse events are ignored
# ─────────────────────────────────────────────────────────────────

def test_non_pulse_ignored(tmp_path):
    bus = make_bus()
    subscriber = DreamingSubscriber(event_bus=bus, root_dir=tmp_path)

    subscriber.on_pulse(make_event("some_other_intent"))
    subscriber.on_pulse(make_event("health_check"))

    assert subscriber.pulse_count == 0
    bus.publish.assert_not_called()


# ─────────────────────────────────────────────────────────────────
# Test 3: pulse_count increments on each system_pulse
# ─────────────────────────────────────────────────────────────────

def test_pulse_increments_count(tmp_path):
    bus = make_bus()
    subscriber = DreamingSubscriber(event_bus=bus, root_dir=tmp_path)

    # Patch _dream_cycle to avoid actual I/O
    subscriber._dream_cycle = MagicMock()

    for _i in range(3):
        subscriber.on_pulse(make_event())

    assert subscriber.pulse_count == 3


# ─────────────────────────────────────────────────────────────────
# Test 4: dream cycle triggered only at multiples of dream_interval
# ─────────────────────────────────────────────────────────────────

def test_dream_triggered_every_4_pulses(tmp_path):
    bus = make_bus()
    subscriber = DreamingSubscriber(event_bus=bus, root_dir=tmp_path)
    subscriber._dream_cycle = MagicMock()

    # Pulse 1, 2, 3 — no dream
    for _ in range(3):
        subscriber.on_pulse(make_event())
    subscriber._dream_cycle.assert_not_called()

    # Pulse 4 — dream!
    subscriber.on_pulse(make_event())
    subscriber._dream_cycle.assert_called_once_with(4)

    # Pulse 5, 6, 7 — no new dream
    for _ in range(3):
        subscriber.on_pulse(make_event())
    assert subscriber._dream_cycle.call_count == 1

    # Pulse 8 — dream!
    subscriber.on_pulse(make_event())
    assert subscriber._dream_cycle.call_count == 2
    subscriber._dream_cycle.assert_called_with(8)


# ─────────────────────────────────────────────────────────────────
# Test 5: dream_cycle writes JSON report to correct path
# ─────────────────────────────────────────────────────────────────

def test_dream_report_written(tmp_path):
    bus = make_bus()

    # Set up a minimal HIVE_CORE.db so _scan_orphan_memory doesn't error
    db_path = tmp_path / "HIVE_CORE.db"
    conn = sqlite3.connect(str(db_path))
    conn.execute("CREATE TABLE rfcs (id TEXT, title TEXT, status TEXT)")
    conn.execute("CREATE TABLE tasks (id TEXT, rfc_id TEXT)")
    conn.commit()
    conn.close()

    subscriber = DreamingSubscriber(event_bus=bus, root_dir=tmp_path)
    subscriber._dream_cycle(pulse_id=4)

    report_path = tmp_path / "07-memory" / "09-audit" / "dream_reports" / "dream-0004.json"
    assert report_path.exists(), f"Expected report at {report_path}"

    data = json.loads(report_path.read_text())
    assert data["dream_id"] == 4
    assert "timestamp" in data
    assert "total_findings" in data
    assert isinstance(data["findings"], list)
    assert data["total_findings"] == len(data["findings"])


# ─────────────────────────────────────────────────────────────────
# Test 6: dream_cycle publishes dream_insights event to evolution_service
# ─────────────────────────────────────────────────────────────────

def test_dream_event_published(tmp_path):
    bus = make_bus()

    # Minimal DB
    db_path = tmp_path / "HIVE_CORE.db"
    conn = sqlite3.connect(str(db_path))
    conn.execute("CREATE TABLE rfcs (id TEXT, title TEXT, status TEXT)")
    conn.execute("CREATE TABLE tasks (id TEXT, rfc_id TEXT)")
    conn.commit()
    conn.close()

    subscriber = DreamingSubscriber(event_bus=bus, root_dir=tmp_path)
    subscriber._dream_cycle(pulse_id=8)

    bus.publish.assert_called_once()
    published = bus.publish.call_args[0][0]

    assert published["sender"] == "dreaming_service"
    assert published["receiver"] == "evolution_service"
    assert published["intent"] == "dream_insights"
    assert published["payload"]["dream_id"] == 8
    assert "findings" in published["payload"]
