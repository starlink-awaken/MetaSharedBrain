"""
RFC-026: HivePulseEngine — unit tests

Verifies that HivePulseEngine:
  - is importable
  - publishes a system_pulse event via trigger_now()
  - increments pulse_id on successive calls

Heavy dependencies (subscribers, ModuleLoaders) are mocked so the test
runs without a live database, filesystem, or economy ledger.
"""
from __future__ import annotations

import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

# ── path bootstrap ────────────────────────────────────────────────────────────
# conftest.py already calls lib.bootstrap when pytest runs from the repo root,
# but guard against running this file in isolation.
_SYSTEMS = Path(__file__).parent.parent / "08-infrastructure" / "02-systems"
for _p in (str(_SYSTEMS), str(_SYSTEMS / "hive")):
    if _p not in sys.path:
        sys.path.insert(0, _p)


# ── sys.modules isolation helpers ────────────────────────────────────────────
# conftest.py inserts ``10-support/01-scripts`` early in sys.path.  That
# directory contains a *plain-module* ``hive.py`` CLI script.  When any test
# collected before this file triggers ``import hive`` (directly or indirectly),
# Python caches the CLI script as ``sys.modules['hive']`` — a non-package.
# Later, ``from hive.pulse_engine import …`` raises:
#   ModuleNotFoundError: No module named 'hive.pulse_engine'; 'hive' is not a package
#
# _ensure_hive_package() detects and evicts the wrong entry so that the next
# import resolves to the real ``08-infrastructure/02-systems/hive/`` package.


def _ensure_hive_package() -> None:
    """Evict stale ``sys.modules`` entries that shadow the hive package,
    and guarantee ``08-infrastructure/02-systems`` is at the *front* of
    ``sys.path`` so the real ``hive/`` package is found before the
    ``10-support/01-scripts/hive.py`` CLI script.

    Safe to call multiple times; is a no-op when the correct package is
    already cached.
    """
    existing = sys.modules.get("hive")
    if existing is not None and hasattr(existing, "__path__"):
        return  # real package already cached – nothing to do

    # Remove any stale non-package entry (and all hive.* submodules)
    for _key in list(sys.modules):
        if _key == "hive" or _key.startswith("hive."):
            del sys.modules[_key]

    # Some test files (e.g. test_engine_v5.py) *append* 02-systems to
    # sys.path rather than inserting at [0].  When that happens, the
    # 10-support/01-scripts/ entry (added by conftest) still precedes it,
    # so `import hive` resolves to the CLI script again.  Promote the
    # 02-systems path to position 0 to guarantee the package wins.
    _systems = str(_SYSTEMS)
    if _systems in sys.path:
        sys.path.remove(_systems)
    sys.path.insert(0, _systems)


# ── helpers ───────────────────────────────────────────────────────────────────

def _make_bus() -> MagicMock:
    """Return a mock EventBus that records every publish() call."""
    bus = MagicMock()
    bus.published_events: list[dict] = []
    bus.publish.side_effect = lambda evt: bus.published_events.append(evt)
    return bus


def _make_engine(bus: MagicMock, memory: MagicMock, tmp_path: Path) -> object:
    """
    Instantiate HivePulseEngine with all external dependencies patched out.

    Patches:
      - The four Ring-2 subscriber classes (top-level imports in pulse_engine)
      - system_loader.ModuleLoaders (imported inline inside __init__)
    """
    _ensure_hive_package()  # guard: evict hive.py CLI stub if cached
    mock_ledger_instance = MagicMock()
    mock_ledger_class = MagicMock(return_value=mock_ledger_instance)

    with (
        patch("hive.pulse_engine.HealthSubscriber"),
        patch("hive.pulse_engine.EvolutionSubscriber"),
        patch("hive.pulse_engine.WelfareSubscriber"),
        patch("hive.pulse_engine.EconomySubscriber"),
        patch("system_loader.ModuleLoaders") as mock_ml,
    ):
        mock_ml.load_economy_ledger.return_value = mock_ledger_class

        # Import inside the patch block so the module is loaded with mocks in place
        # (safe to re-import; Python caches after first load)
        from hive.pulse_engine import HivePulseEngine  # noqa: PLC0415

        return HivePulseEngine(
            root_dir=tmp_path,
            event_bus=bus,
            memory=memory,
            interval=3600,  # large interval — background thread won't auto-fire
        )


# ── tests ─────────────────────────────────────────────────────────────────────

class TestHivePulseEngineImport:
    """Import-level smoke test."""

    def setup_method(self, _method: object) -> None:  # noqa: ANN001
        """Evict any stale ``hive`` non-package entry before each test."""
        _ensure_hive_package()

    def test_class_importable(self) -> None:
        """HivePulseEngine must be importable from hive.pulse_engine."""
        from hive.pulse_engine import HivePulseEngine  # noqa: PLC0415

        assert HivePulseEngine is not None, "Class should not be None after import"


class TestHivePulseEngineTrigger:
    """Behavioural tests for trigger_now() and the EventBus contract."""

    @pytest.fixture()
    def bus(self) -> MagicMock:
        return _make_bus()

    @pytest.fixture()
    def memory(self) -> MagicMock:
        return MagicMock()

    @pytest.fixture()
    def engine(self, bus: MagicMock, memory: MagicMock, tmp_path: Path):
        return _make_engine(bus, memory, tmp_path)

    # ------------------------------------------------------------------
    def test_trigger_now_calls_publish_once(
        self, engine: object, bus: MagicMock
    ) -> None:
        """A single trigger_now() must call bus.publish exactly once."""
        engine.trigger_now()

        bus.publish.assert_called_once()

    def test_trigger_now_publishes_system_pulse_event(
        self, engine: object, bus: MagicMock
    ) -> None:
        """The published event must carry intent='system_pulse'."""
        engine.trigger_now()

        event = bus.published_events[0]
        assert event["intent"] == "system_pulse", (
            f"Expected intent='system_pulse', got {event['intent']!r}"
        )

    def test_system_pulse_event_shape(
        self, engine: object, bus: MagicMock
    ) -> None:
        """Event must include sender, receiver, and a payload with pulse_id & timestamp."""
        engine.trigger_now()

        event = bus.published_events[0]
        assert event["sender"] == "pulse_engine"
        assert event["receiver"] == "all"
        assert "pulse_id" in event["payload"], "payload must contain pulse_id"
        assert "timestamp" in event["payload"], "payload must contain timestamp"

    def test_pulse_id_starts_at_one(
        self, engine: object, bus: MagicMock
    ) -> None:
        """First trigger_now() must produce pulse_id == 1."""
        engine.trigger_now()

        pulse_id = bus.published_events[0]["payload"]["pulse_id"]
        assert pulse_id == 1, f"First pulse_id should be 1, got {pulse_id}"

    def test_pulse_id_increments_on_successive_calls(
        self, engine: object, bus: MagicMock
    ) -> None:
        """Each successive trigger_now() must produce a strictly increasing pulse_id."""
        engine.trigger_now()
        engine.trigger_now()
        engine.trigger_now()

        ids = [e["payload"]["pulse_id"] for e in bus.published_events]
        assert ids == sorted(ids), f"pulse_ids should be ascending: {ids}"
        assert len(set(ids)) == len(ids), f"pulse_ids should be unique: {ids}"
