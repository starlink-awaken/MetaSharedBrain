import json
import os
from typing import Any


class VikingVFS:
    """
    RFC-009 Implementation: Viking Virtual File System (L4).
    Organizes memory into L0-L2 layers for precision retrieval.
    L0: Abstract (Tags/Stats)
    L1: Overview (Logic/Intents)
    L2: Detail (Raw Data/Payloads)
    """

    def __init__(self, storage_root: str = "07-memory/02-state/viking"):
        self.root = storage_root
        os.makedirs(self.root, exist_ok=True)
        for layer in ["L0", "L1", "L2"]:
            os.makedirs(os.path.join(self.root, layer), exist_ok=True)

    def store_event(self, event_id: str, data: dict[str, Any]):
        """Cascade storage into Viking layers."""
        # L0: Compact Meta
        l0_data = {"id": event_id, "type": data["type"], "timestamp": data["timestamp"]}
        # L1: Intent Summary
        l1_data = {
            "id": event_id,
            "intent": data.get("intent", "unknown"),
            "tags": data.get("tags", []),
        }
        # L2: Full Payload
        l2_data = data

        self._write_layer("L0", event_id, l0_data)
        self._write_layer("L1", event_id, l1_data)
        self._write_layer("L2", event_id, l2_data)

    def _write_layer(self, layer: str, event_id: str, payload: dict[str, Any]):
        path = os.path.join(self.root, layer, f"{event_id}.json")
        with open(path, "w") as f:
            json.dump(payload, f, indent=2)

    def fetch_precise(self, event_id: str, layer: str = "L1") -> dict[str, Any] | None:
        """Fetch memory at specific granularity."""
        path = os.path.join(self.root, layer, f"{event_id}.json")
        if os.path.exists(path):
            with open(path) as f:
                return json.load(f)
        return None
