"""
AGE Pulse Integration
Adapts AGEEngine to subscribe to HivePulseEngine-compatible event buses.
"""

import logging
from typing import Any

from .age_engine import AGEEngine
from .models import TriggerType  # noqa: F401 – re-exported for adapter consumers

logger = logging.getLogger(__name__)


class AGEPulseAdapter:
    """
    Wraps AGEEngine and registers it as a subscriber on a
    HivePulseEngine-compatible event bus.

    Usage::

        engine = AGEEngine(root_dir)
        adapter = AGEPulseAdapter(engine)
        adapter.register(pulse_engine_bus)
    """

    def __init__(self, age_engine: AGEEngine) -> None:
        self.age_engine = age_engine

    def register(self, pulse_engine_bus: Any) -> None:
        """
        Subscribe the wrapped AGEEngine to pulse and file events on the
        given bus.  The bus must expose a ``subscribe(event_name, handler)``
        method compatible with HivePulseEngine.

        Args:
            pulse_engine_bus: Event bus instance (HivePulseEngine-compatible).
        """
        if pulse_engine_bus is None:
            raise ValueError("pulse_engine_bus must not be None")

        # Wire bus into the engine so _subscribe_to_events can use it
        self.age_engine.bus = pulse_engine_bus
        self.age_engine._subscribe_to_events()

        logger.info("AGEPulseAdapter registered on pulse engine bus")
