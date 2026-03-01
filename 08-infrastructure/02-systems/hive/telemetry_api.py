"""
📡 Telemetry Stream API (Ring 2)
Provides real-time system state via WebSockets for the Visual Gravity UI.
遵循 RFC-016。

Migration note (RFC-017-A): EventBus replaced by EventBusBridge — the
phase3 Context Bus compatibility shim.  All subscribe/publish call-sites
below are unchanged; only the import was updated.
"""

import asyncio
import sys
from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect

# Path alignment
ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/core"))
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/hive"))
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems"))

# RFC-017-A: migrated from hive.event_bus.EventBus → phase3.bus.bridge
from event_bus.bus.bridge import EventBusBridge as EventBus  # noqa: E402
from telemetry import TelemetryAggregator  # noqa: E402

app = FastAPI(title="SharedBrain Telemetry Stream")
bus = EventBus()
aggregator = TelemetryAggregator(event_bus=bus)

# Subscribe aggregator to all bus events
bus.subscribe("telemetry_service", lambda ev: aggregator.handle_event(vars(ev) if not isinstance(ev, dict) else ev))

class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except Exception:
                continue

manager = ConnectionManager()

@app.websocket("/ws/telemetry")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        # Create a task for outgoing stream
        async def send_updates():
            while True:
                state = aggregator.get_state_graph()
                await websocket.send_json(state)
                await asyncio.sleep(1)

        asyncio.create_task(send_updates())

        while True:
            # Handle incoming control messages (Phase 3)
            data = await websocket.receive_json()
            if data.get("type") == "update_mass":
                node_id = data.get("id")
                new_mass = data.get("mass")
                print(f"🎮 [Control] UI Influence: Setting mass of {node_id} to {new_mass}")

                # Update aggregator
                if node_id in aggregator.nodes:
                    aggregator.nodes[node_id]["mass"] = new_mass

                # Publish to EventBus
                bus.publish({
                    "sender": "telemetry_control",
                    "receiver": "governor",
                    "intent": "ui_mass_adjustment",
                    "payload": {"node_id": node_id, "mass": new_mass}
                })
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        print(f"WebSocket error: {e}")
        manager.disconnect(websocket)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
