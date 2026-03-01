import datetime
import os
import sys
import threading
from collections.abc import Callable
from typing import Any

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../..")))


class Reflex:
    """
    Reflex: The Spinal Cord / Event Bus of SharedBrain.
    Routes events from The Pulse (Cronos) to Effectors (Antibody, Cortex, etc.).
    """

    _instance = None
    _listeners: dict[str, list[Callable]] = {}

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._listeners = {}
        return cls._instance

    def on(self, event_type: str, callback: Callable[[dict[str, Any]], None]):
        """Register a listener for an event type."""
        if event_type not in self._listeners:
            self._listeners[event_type] = []
        self._listeners[event_type].append(callback)
        print(f"[Reflex] Registered listener for: {event_type}")

    def dispatch(self, event_type: str, payload: dict[str, Any] = None):
        """Dispatch an event to all registered listeners."""
        if payload is None:
            payload = {}

        # Add metadata
        payload["_timestamp"] = datetime.datetime.now().isoformat()
        payload["_event_type"] = event_type

        print(f"[Reflex] Dispatching: {event_type}")

        if event_type in self._listeners:
            for callback in self._listeners[event_type]:
                try:
                    # Run callbacks in separate threads to avoid blocking the Pulse
                    threading.Thread(
                        target=self._safe_callback, args=(callback, payload), daemon=True
                    ).start()
                except Exception as e:
                    print(f"[Reflex] Error dispatching to listener for {event_type}: {e}")
        else:
            print(f"[Reflex] No listeners for: {event_type}")

    def _safe_callback(self, callback, payload):
        """Wrapper to catch exceptions in listeners."""
        try:
            callback(payload)
        except Exception as e:
            print(f"[Reflex] Listener crashed: {e}")
            # In Phase 2, we might want to log this to a special 'error' channel

    def load_reflexes(self):
        """
        Dynamic loading of reflex modules.
        In a full implementation, this would scan a directory for 'reflex_*.py' files.
        """
        pass


# Singleton instance
reflex = Reflex()
