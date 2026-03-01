"""
hive.event_bus_compat — RFC-014 backward-compatibility migration shim.

Purpose
-------
Code that previously imported directly from ``hive.event_bus`` can be
updated to import from this module instead.  The shim:

1. Re-exports :class:`~hive.event_bus.EventBus` and
   :class:`~hive.event_bus.HiveEvent` so existing ``from hive.event_bus
   import EventBus`` call-sites need only change the import path.
2. Emits a :class:`DeprecationWarning` on first import, pointing
   maintainers to the phase3 migration path (RFC-014).
3. Provides :func:`wrap_for_phase3` — a bridge that wraps a legacy
   ``EventBus`` instance so its ``publish()`` calls are also proxied to
   the phase3-compatible interface when that bus is available.

Migration path (RFC-014)
------------------------
::

    # Old — direct import (raises DeprecationWarning):
    from hive.event_bus import EventBus

    # Step 1 — use compat shim (raises softer DeprecationWarning):
    from hive.event_bus_compat import EventBus

    # Step 2 — migrate fully to phase3:
    from event_bus.bus.bus_daemon import BusDaemon as EventBus  # RFC-017

See ``04-governance/01-rfc/RFC-014-event-bus-migration.md`` for the
complete migration checklist.

.. warning::
    This shim is a **transitional bridge**.  It will be removed once all
    callers have migrated to ``phase3.bus``.  Do **not** add new
    subscribers to ``hive.event_bus`` or this shim.
"""

from __future__ import annotations

import warnings
from collections.abc import Callable
from typing import Any

# ---------------------------------------------------------------------------
# Suppress the module-level warning already emitted by event_bus.py itself
# so that importing event_bus_compat only surfaces *one* targeted warning.
# ---------------------------------------------------------------------------
with warnings.catch_warnings():
    warnings.simplefilter("ignore", DeprecationWarning)
    from hive.event_bus import EventBus, HiveEvent  # noqa: F401  (re-exported)

# ---------------------------------------------------------------------------
# Emit our own compat-layer deprecation warning pointing to RFC-014.
# stacklevel=2 makes the warning point at the caller's import statement.
# ---------------------------------------------------------------------------
warnings.warn(
    "hive.event_bus_compat is a transitional shim (RFC-014).  "
    "Migrate to phase3.bus.bus_daemon directly.  "
    "See 04-governance/01-rfc/RFC-014 for the migration checklist.",
    DeprecationWarning,
    stacklevel=2,
)

__all__ = ["EventBus", "HiveEvent", "Phase3CompatBus", "wrap_for_phase3"]


# ---------------------------------------------------------------------------
# Phase3CompatBus
# ---------------------------------------------------------------------------


class Phase3CompatBus:
    """Thin wrapper that proxies an :class:`EventBus` to a phase3 interface.

    ``publish()`` calls are forwarded to the wrapped ``EventBus`` *and*,
    when a phase3-compatible bus is provided via ``phase3_bus``, to that
    bus as well.  All other attribute accesses are transparently delegated
    to the wrapped ``EventBus`` instance.

    Parameters
    ----------
    bus:
        The legacy :class:`EventBus` to wrap.
    phase3_bus:
        Optional phase3-compatible bus object.  When provided, each
        ``publish()`` call is also forwarded to
        ``phase3_bus.publish(event_dict)``.
    """

    def __init__(self, bus: EventBus, phase3_bus: Any | None = None) -> None:
        # Store with name-mangling to avoid shadowing real attributes of `bus`
        object.__setattr__(self, "_compat_bus", bus)
        object.__setattr__(self, "_compat_phase3_bus", phase3_bus)

    # ------------------------------------------------------------------
    # Core overrides
    # ------------------------------------------------------------------

    def publish(self, event_dict: dict[str, Any]) -> None:
        """Forward *event_dict* to the wrapped EventBus and to phase3 if set."""
        self._compat_bus.publish(event_dict)
        if self._compat_phase3_bus is not None:
            try:
                self._compat_phase3_bus.publish(event_dict)
            except Exception as exc:  # noqa: BLE001
                # Never let a phase3 forwarding failure break legacy callers.
                warnings.warn(
                    f"phase3 bus forwarding failed: {exc}",
                    RuntimeWarning,
                    stacklevel=2,
                )

    def subscribe(self, receiver: str, callback: Callable) -> None:
        """Proxy subscribe to the wrapped EventBus."""
        self._compat_bus.subscribe(receiver, callback)

    # ------------------------------------------------------------------
    # Transparent attribute delegation
    # ------------------------------------------------------------------

    def __getattr__(self, name: str) -> Any:
        return getattr(object.__getattribute__(self, "_compat_bus"), name)

    def __setattr__(self, name: str, value: Any) -> None:
        setattr(object.__getattribute__(self, "_compat_bus"), name, value)


# ---------------------------------------------------------------------------
# Public factory
# ---------------------------------------------------------------------------


def wrap_for_phase3(bus: EventBus, phase3_bus: Any | None = None) -> Phase3CompatBus:
    """Wrap *bus* so its ``publish()`` calls are proxied to the phase3 interface.

    This is the primary migration bridge for callers that cannot yet move
    to ``phase3.bus`` but want to forward events there incrementally.

    Parameters
    ----------
    bus:
        The existing :class:`EventBus` instance to wrap.
    phase3_bus:
        Optional phase3-compatible bus (e.g. ``phase3.bus.bus_daemon.BusDaemon``).
        When ``None``, the wrapper only forwards to the legacy bus.

    Returns
    -------
    Phase3CompatBus
        A proxy that implements the same ``publish`` / ``subscribe``
        interface as :class:`EventBus`.

    Example
    -------
    ::

        from hive.event_bus_compat import EventBus, wrap_for_phase3

        legacy_bus = EventBus()
        wrapped = wrap_for_phase3(legacy_bus)
        wrapped.publish({"sender": "agent", "receiver": "core", "intent": "ping",
                         "payload": {}})
    """
    return Phase3CompatBus(bus=bus, phase3_bus=phase3_bus)
