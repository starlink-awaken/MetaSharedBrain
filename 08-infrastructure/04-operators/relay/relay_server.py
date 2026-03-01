import asyncio
import json
import logging
import uuid

import websockets

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("RelayServer")

class RelayServer:
    """
    A public relay node that bridges external clients (Mobile/Web)
    to the local SharedBrain instance.
    """
    def __init__(self, host="0.0.0.0", port=8765):
        self.host = host
        self.port = port
        self.connected_brains = {} # brain_id -> websocket
        self.pending_tasks = {}    # task_id -> (brain_id, requester_ws)

    async def handle_connection(self, websocket, path):
        async for message in websocket:
            try:
                data = json.loads(message)
                msg_type = data.get("type")

                if msg_type == "auth":
                    brain_id = data.get("id")
                    self.connected_brains[brain_id] = websocket
                    logger.info(f"Brain '{brain_id}' authenticated.")
                    await websocket.send(json.dumps({"type": "auth_ok"}))

                elif msg_type == "command":
                    # Command from external client
                    target_brain = data.get("target_id")
                    task_id = str(uuid.uuid4())
                    if target_brain in self.connected_brains:
                        logger.info(f"Routing command to {target_brain}: {data['content']}")
                        self.pending_tasks[task_id] = (target_brain, websocket)
                        await self.connected_brains[target_brain].send(json.dumps({
                            "type": "command",
                            "task_id": task_id,
                            "content": data["content"]
                        }))
                    else:
                        await websocket.send(json.dumps({"type": "error", "message": "Brain offline"}))

                elif msg_type == "result":
                    # Result from local brain
                    task_id = data.get("task_id")
                    if task_id in self.pending_tasks:
                        _, requester_ws = self.pending_tasks.pop(task_id)
                        await requester_ws.send(json.dumps({
                            "type": "result",
                            "content": data["output"]
                        }))
                        logger.info(f"Delivered result for task {task_id}")

            except Exception as e:
                logger.error(f"Relay Error: {e}")

    async def start(self):
        logger.info(f"Starting Relay Server on {self.host}:{self.port}...")
        async with websockets.serve(self.handle_connection, self.host, self.port):
            await asyncio.Future()  # run forever

if __name__ == "__main__":
    server = RelayServer()
    # To run: asyncio.run(server.start())
    print("Relay Server initialized. Run with 'asyncio.run(server.start())'")
