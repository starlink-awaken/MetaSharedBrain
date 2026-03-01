#!/usr/bin/env python3
"""
📡 Context Bus Daemon — SharedBrain Neural Hub
Realizing millisecond-latency event routing and Pub/Sub communication.
v1.1: Real-time Observers (Telemetry Pipeline)
"""

import asyncio
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

# Add project paths
ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent.parent
sys.path.insert(0, str(ROOT_DIR / "04-governance/03-standards"))
sys.path.insert(0, str(ROOT_DIR / "08-infrastructure/02-systems/phase3"))
sys.path.insert(0, str(ROOT_DIR / "08-infrastructure/02-systems/memory"))

from bus.models import BROADCAST_TARGET, MessageEnvelope  # noqa: E402
from bus.router import _router as router  # noqa: E402
from ils_core import EventType, get_ils  # noqa: E402


class ContextBusDaemon:
    def __init__(self, host='0.0.0.0', port=8001):
        self.host = host
        self.port = port
        self.ils = get_ils()
        self.is_running = False
        self.queue = asyncio.Queue()
        self.observers = set() # Set of (writer) objects

    async def _broadcast_to_observers(self, envelope_dict: dict):
        """Send event to all registered observers."""
        if not self.observers:
            return

        data = json.dumps(envelope_dict).encode() + b'\n'
        disconnected = []

        for writer in self.observers:
            try:
                writer.write(data)
                await writer.drain()
            except Exception:
                disconnected.append(writer)

        for d in disconnected:
            self.observers.remove(d)

    async def _handle_client(self, reader, writer):
        """Handle incoming socket connections (Agent link or Observer)."""
        addr = writer.get_extra_info('peername')
        # print(f"[BUS] Connection from {addr}")

        try:
            while True:
                data = await reader.read(4096)
                if not data:
                    break

                try:
                    raw_msg = json.loads(data.decode())

                    # Special Command: OBSERVE
                    if raw_msg.get("type") == "OBSERVE":
                        print(f"[BUS] Node {addr} promoted to OBSERVER.")
                        self.observers.add(writer)
                        # Don't break, allow observers to also send if needed
                        continue

                    await self.queue.put(raw_msg)
                    writer.write(b'{"status": "queued"}\n')
                    await writer.drain()
                except Exception as e:
                    writer.write(f'{{"status": "error", "message": "{str(e)}"}}\n'.encode())
                    await writer.drain()
        except Exception:
            pass
        finally:
            if writer in self.observers:
                self.observers.remove(writer)
            writer.close()

    async def _process_loop(self):
        """Main routing loop."""
        print("[BUS] Route Processor Online.")
        while self.is_running:
            try:
                raw_msg = await self.queue.get()

                # 1. Authorize via ILS
                envelope = MessageEnvelope(
                    event_id=raw_msg.get("event_id", f"EVT-{int(time.time()*1000)}"),
                    timestamp=datetime.now(timezone.utc).isoformat(),
                    message_type=raw_msg.get("type", "NEURAL_PULSE"),
                    source=raw_msg.get("source", "unknown"),
                    target=raw_msg.get("target", BROADCAST_TARGET),
                    payload=raw_msg.get("payload", {}),
                    ttl_seconds=60
                )

                # ILS Pre-action intercept (S4)
                permitted = self.ils.pre_action_intercept(envelope, actor_layer=4)

                if permitted:
                    # 2. Route to subscribers
                    receipts = router.route(envelope)

                    # 3. Broadcast to real-time observers (Telemetry Pipeline)
                    envelope_data = {
                        "id": envelope.event_id,
                        "type": envelope.message_type,
                        "source": envelope.source,
                        "target": envelope.target,
                        "timestamp": envelope.timestamp,
                        "payload": envelope.payload,
                        "receipts": len(receipts)
                    }
                    await self._broadcast_to_observers(envelope_data)

                    # 4. Log to Event Log (Witness)
                    self.ils.log_event(
                        event_type=EventType.SYSTEM,
                        actor=envelope.source,
                        action="route",
                        target=envelope.target,
                        result="success",
                        payload={"type": envelope.message_type, "receipts": len(receipts)}
                    )
                else:
                    print(f"[BUS] BLOCKED: {envelope.message_type} from {envelope.source}")

                self.queue.task_done()
            except Exception as e:
                print(f"[BUS_ERROR] {e}")

    async def start(self):
        self.is_running = True
        server = await asyncio.start_server(self._handle_client, self.host, self.port)

        async with server:
            print(f"📡 Context Bus Daemon v1.1 listening on {self.host}:{self.port}")
            # Run server and processor concurrently
            await asyncio.gather(server.serve_forever(), self._process_loop())

if __name__ == "__main__":
    daemon = ContextBusDaemon()
    try:
        asyncio.run(daemon.start())
    except KeyboardInterrupt:
        print("\n[BUS] Shutdown initiated.")
