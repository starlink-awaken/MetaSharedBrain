import json
import os
import time
import uuid
from typing import Any


class NeuralBusV2:
    """
    RFC-010 Integration: Neural Bus V2 (P2P Sync).
    Allows multiple SharedBrain instances to synchronize events securely.
    Supports local and simulated remote peers.
    """

    def __init__(self, node_id: str = None):
        self.node_id = node_id or f"node_{uuid.uuid4().hex[:8]}"
        self.peers: list[str] = []
        self.sync_dir = "07-memory/02-state/bus_sync"
        os.makedirs(self.sync_dir, exist_ok=True)
        print(f"📡 [NeuralBusV2] Node {self.node_id} online.")

    def broadcast(self, event_type: str, payload: dict[str, Any]):
        """Broadcasts an event to all connected peers."""
        message = {
            "msg_id": str(uuid.uuid4()),
            "source": self.node_id,
            "timestamp": time.time(),
            "type": event_type,
            "payload": payload,
        }

        # Physical broadcast (simulated via file sync)
        file_path = os.path.join(self.sync_dir, f"{message['msg_id']}.broadcast")
        with open(file_path, "w") as f:
            json.dump(message, f)

        print(f"📣 [NeuralBusV2] Broadcasted {event_type} to peers.")

    def listen(self) -> list[dict[str, Any]]:
        """Polls for messages from other peers."""
        messages = []
        if not os.path.exists(self.sync_dir):
            return []

        for f in os.listdir(self.sync_dir):
            if f.endswith(".broadcast"):
                path = os.path.join(self.sync_dir, f)
                try:
                    with open(path) as f_in:
                        msg = json.load(f_in)
                        if msg["source"] != self.node_id:
                            messages.append(msg)
                    # Cleanup processed message
                    os.remove(path)
                except Exception:
                    pass

        return messages


if __name__ == "__main__":
    bus = NeuralBusV2("master_node")
    bus.broadcast("TEST_SYNC", {"data": "hello world"})
    print("Listen results (should be empty as we are the source):", bus.listen())
