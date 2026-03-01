import json
import time
from typing import Any


class HologramBridge:
    """
    RFC-010 Implementation: Live Projection Bridge.
    Streams system state, EU flows, and Pulsar pulses via WebSocket.
    """

    def __init__(self):
        self.active_stream = False
        self.buffer = []

    async def stream_state(self, matrix_data: dict[str, Any], pulsar_status: str):
        """
        Broadcasts current coherence and node status.
        """
        payload = {
            "timestamp": time.time(),
            "coherence": matrix_data.get("coherence", 0.0),
            "pulsar": pulsar_status,
            "hotspots": matrix_data.get("fractures", []),
        }
        # Simulation of WebSocket broadcast
        print(f"📡 [Hologram] Streaming: {json.dumps(payload)}")
        self.buffer.append(payload)
        if len(self.buffer) > 100:
            self.buffer.pop(0)

    def get_projection_snapshot(self) -> str:
        """Returns the latest frame for static visualizers."""
        if not self.buffer:
            return "{}"
        return json.dumps(self.buffer[-1])


hologram_bridge = HologramBridge()
