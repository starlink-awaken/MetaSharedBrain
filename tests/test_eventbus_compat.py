"""
Tests for hive.event_bus_compat — RFC-014 migration shim.

Coverage
--------
* Importing ``event_bus_compat`` emits a DeprecationWarning.
* ``EventBus`` is re-exported and fully functional after import.
* ``wrap_for_phase3()`` wraps correctly and proxies publish/subscribe.
* ``Phase3CompatBus`` forwards to phase3 bus when provided.
* ``Phase3CompatBus`` is resilient to phase3 bus failures.
"""

from __future__ import annotations

import importlib
import sys
import warnings
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock

# Ensure hive/ package dir (08-infra) takes priority over hive.py flat module
_INFRA = Path(__file__).parent.parent / "08-infrastructure/02-systems"
_infra_str = str(_INFRA)
if _infra_str not in sys.path:
    sys.path.insert(0, _infra_str)
# Clear any flat hive.py already cached by earlier tests
for _key in list(sys.modules.keys()):
    if _key == "hive" or _key.startswith("hive."):
        _mod = sys.modules[_key]
        _file = getattr(_mod, "__file__", None) or ""
        if _file.endswith("hive.py"):
            del sys.modules[_key]

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

_COMPAT_MODULE = "hive.event_bus_compat"


def _reimport_compat() -> Any:
    """Force a fresh import of event_bus_compat, clearing cached modules."""
    # Ensure hive/ package (08-infra) wins over hive.py flat module
    _infra = str(_INFRA)
    if sys.path[0] != _infra:
        if _infra in sys.path:
            sys.path.remove(_infra)
        sys.path.insert(0, _infra)
    # Clear flat hive.py if cached, so next import gets the package
    for key in list(sys.modules.keys()):
        if key == "hive" or key.startswith("hive."):
            _file = getattr(sys.modules[key], "__file__", None) or ""
            if _file.endswith("hive.py"):
                del sys.modules[key]
    # Remove any cached copy of the compat module so the module-level
    # warnings.warn() executes again.
    for key in list(sys.modules.keys()):
        if "event_bus_compat" in key:
            del sys.modules[key]
    return importlib.import_module(_COMPAT_MODULE)


# ---------------------------------------------------------------------------
# DeprecationWarning on import
# ---------------------------------------------------------------------------


class TestImportWarning:
    def test_importing_emits_deprecation_warning(self):
        """Importing event_bus_compat must raise DeprecationWarning."""
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            _reimport_compat()

        deprecations = [w for w in caught if issubclass(w.category, DeprecationWarning)]
        assert deprecations, (
            "Expected at least one DeprecationWarning when importing event_bus_compat"
        )

    def test_deprecation_warning_mentions_rfc_014(self):
        """The warning message should reference RFC-014."""
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            _reimport_compat()

        messages = " ".join(str(w.message) for w in caught if issubclass(w.category, DeprecationWarning))
        assert "RFC-014" in messages

    def test_deprecation_warning_mentions_phase3(self):
        """The warning should point toward phase3 as the migration target."""
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            _reimport_compat()

        messages = " ".join(str(w.message) for w in caught if issubclass(w.category, DeprecationWarning))
        assert "phase3" in messages.lower()


# ---------------------------------------------------------------------------
# EventBus re-export — functional after import
# ---------------------------------------------------------------------------


class TestEventBusReExport:
    def test_eventbus_is_importable_from_compat(self):
        """EventBus must be accessible via event_bus_compat."""
        mod = _reimport_compat()
        assert hasattr(mod, "EventBus")

    def test_eventbus_subscribe_and_publish_work(self):
        """EventBus from compat module can subscribe and receive events."""
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", DeprecationWarning)
            mod = _reimport_compat()

        EventBus = mod.EventBus
        # Reset singleton for a clean test
        EventBus._instance = None
        bus = EventBus()

        received: list[Any] = []
        bus.subscribe("test-receiver", received.append)
        bus.publish({
            "sender": "test",
            "receiver": "test-receiver",
            "intent": "ping",
            "payload": {"value": 42},
        })

        assert len(received) == 1
        assert received[0].payload == {"value": 42}

    def test_hiveevent_is_importable_from_compat(self):
        mod = _reimport_compat()
        assert hasattr(mod, "HiveEvent")


# ---------------------------------------------------------------------------
# wrap_for_phase3
# ---------------------------------------------------------------------------


class TestWrapForPhase3:
    def _fresh_bus(self) -> Any:
        """Return a fresh (non-singleton) EventBus for isolation."""
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", DeprecationWarning)
            mod = _reimport_compat()
        EventBus = mod.EventBus
        EventBus._instance = None
        return EventBus()

    def _compat_mod(self) -> Any:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", DeprecationWarning)
            return _reimport_compat()

    def test_wrap_for_phase3_returns_phase3_compat_bus(self):
        mod = self._compat_mod()
        bus = self._fresh_bus()
        wrapped = mod.wrap_for_phase3(bus)
        assert isinstance(wrapped, mod.Phase3CompatBus)

    def test_wrapped_bus_publish_forwards_to_legacy(self):
        """wrap_for_phase3 proxies publish() to the original EventBus."""
        mod = self._compat_mod()
        bus = self._fresh_bus()
        bus.publish = MagicMock()

        wrapped = mod.wrap_for_phase3(bus)
        event = {
            "sender": "a",
            "receiver": "b",
            "intent": "test",
            "payload": {},
        }
        wrapped.publish(event)
        bus.publish.assert_called_once_with(event)

    def test_wrapped_bus_subscribe_forwards_to_legacy(self):
        """wrap_for_phase3 proxies subscribe() to the original EventBus."""
        mod = self._compat_mod()
        bus = self._fresh_bus()
        bus.subscribe = MagicMock()

        wrapped = mod.wrap_for_phase3(bus)
        cb = MagicMock()
        wrapped.subscribe("recv", cb)
        bus.subscribe.assert_called_once_with("recv", cb)

    def test_wrap_without_phase3_bus_still_works(self):
        """wrap_for_phase3(bus) with no phase3_bus argument doesn't raise."""
        mod = self._compat_mod()
        bus = self._fresh_bus()
        bus.publish = MagicMock()

        wrapped = mod.wrap_for_phase3(bus)
        wrapped.publish({"sender": "x", "receiver": "y", "intent": "hi", "payload": {}})
        assert bus.publish.called

    def test_phase3_bus_receives_forwarded_event(self):
        """When phase3_bus is supplied, publish() also calls phase3_bus.publish()."""
        mod = self._compat_mod()
        bus = self._fresh_bus()
        bus.publish = MagicMock()
        phase3_mock = MagicMock()

        wrapped = mod.wrap_for_phase3(bus, phase3_bus=phase3_mock)
        event = {"sender": "a", "receiver": "b", "intent": "fwd", "payload": {}}
        wrapped.publish(event)

        bus.publish.assert_called_once_with(event)
        phase3_mock.publish.assert_called_once_with(event)

    def test_phase3_failure_does_not_break_legacy_publish(self):
        """A phase3 bus publish() failure must not propagate to the caller."""
        mod = self._compat_mod()
        bus = self._fresh_bus()
        bus.publish = MagicMock()
        phase3_mock = MagicMock()
        phase3_mock.publish.side_effect = RuntimeError("phase3 unavailable")

        wrapped = mod.wrap_for_phase3(bus, phase3_bus=phase3_mock)
        event = {"sender": "a", "receiver": "b", "intent": "safe", "payload": {}}

        # Must not raise
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            wrapped.publish(event)

        # Legacy bus still received the call
        bus.publish.assert_called_once_with(event)
        # A RuntimeWarning should have been emitted about the phase3 failure
        runtime_warnings = [w for w in caught if issubclass(w.category, RuntimeWarning)]
        assert runtime_warnings, "Expected RuntimeWarning for phase3 forwarding failure"

    def test_attribute_delegation_to_wrapped_bus(self):
        """Accessing unknown attributes on Phase3CompatBus delegates to the bus."""
        mod = self._compat_mod()
        bus = self._fresh_bus()
        wrapped = mod.wrap_for_phase3(bus)

        # dlq is an attribute on EventBus
        assert wrapped.dlq is bus.dlq
