#!/usr/bin/env python3
"""
Sovereign Relay - WebSocket 中继服务器，用于远程 Cortex 命令执行。

设计目标:
- External-Internal Relay: 外部客户端与内部 Cortex 的桥梁
- Command Routing: 命令路由与转发
- Auth: 认证与授权
- Encryption: 端到端加密
"""
from __future__ import annotations  # defer annotation evaluation (Python ≥ 3.7)

import asyncio
import hashlib
import hmac
import json
import os
from collections.abc import Callable
from datetime import datetime
from enum import Enum


class RelayStatus(Enum):
    """中继状态"""
    DISCONNECTED = "disconnected"
    CONNECTING = "connecting"
    CONNECTED = "connected"
    AUTHENTICATED = "authenticated"
    ERROR = "error"


class CommandType(Enum):
    """命令类型"""
    PING = "ping"
    EXECUTE = "execute"
    QUERY = "query"
    STREAM = "stream"
    CANCEL = "cancel"


class RelayMessage:
    """中继消息格式"""
    def __init__(self, msg_type: str, payload: dict, command_id: str = None):
        self.type = msg_type
        self.payload = payload
        self.command_id = command_id or f"cmd-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        self.timestamp = datetime.now().isoformat()

    def to_dict(self) -> dict:
        return {
            "type": self.type,
            "payload": self.payload,
            "command_id": self.command_id,
            "timestamp": self.timestamp
        }

    @staticmethod
    def from_dict(data: dict) -> RelayMessage:
        msg = RelayMessage(data["type"], data["payload"], data.get("command_id"))
        msg.timestamp = data.get("timestamp", datetime.now().isoformat())
        return msg


class AuthManager:
    """认证管理器"""
    def __init__(self, secret_key: str = None):
        self.secret_key = secret_key or os.environ.get("RELAY_SECRET", "default-secret-change-me")
        self.tokens: dict[str, dict] = {}

    def generate_token(self, client_id: str, expires_in: int = 3600) -> str:
        """生成访问令牌"""
        import time
        expires_at = int(time.time()) + expires_in
        token_data = f"{client_id}:{expires_at}"
        signature = hmac.new(
            self.secret_key.encode(),
            token_data.encode(),
            hashlib.sha256
        ).hexdigest()

        token = f"{token_data}:{signature}"
        self.tokens[token] = {
            "client_id": client_id,
            "expires_at": expires_at,
            "created_at": datetime.now().isoformat()
        }
        return token

    def verify_token(self, token: str) -> str | None:
        """验证令牌，返回 client_id"""
        import time

        if token not in self.tokens:
            return None

        token_data = self.tokens[token]
        if int(time.time()) > token_data["expires_at"]:
            del self.tokens[token]
            return None

        return token_data["client_id"]

    def revoke_token(self, token: str) -> bool:
        """撤销令牌"""
        if token in self.tokens:
            del self.tokens[token]
            return True
        return False


class CortexCommand:
    """Cortex 命令封装"""
    def __init__(self, cmd_id: str, cmd_type: CommandType, action: str, params: dict = None):
        self.id = cmd_id
        self.type = cmd_type
        self.action = action
        self.params = params or {}
        self.status = "pending"  # pending, running, completed, failed
        self.result = None
        self.error = None
        self.created_at = datetime.now().isoformat()
        self.completed_at = None

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "type": self.type.value,
            "action": self.action,
            "params": self.params,
            "status": self.status,
            "result": self.result,
            "error": self.error,
            "created_at": self.created_at,
            "completed_at": self.completed_at
        }


class SovereignRelay:
    """
    Sovereign Relay 主类 - WebSocket 中继服务器
    """
    def __init__(self, host: str = "0.0.0.0", port: int = 8765, secret_key: str = None):
        self.host = host
        self.port = port
        self.auth = AuthManager(secret_key)
        self.server = None
        self.clients: dict[str, asyncio.WebSocketServerProtocol] = {}
        self.command_handlers: dict[str, Callable] = {}
        self.commands: dict[str, CortexCommand] = {}

    async def start(self):
        """启动中继服务器"""
        self.server = await asyncio.start_server(
            self.handle_client,
            self.host,
            self.port
        )
        print(f"Sovereign Relay started on {self.host}:{self.port}")
        async with self.server:
            await self.server.serve_forever()

    async def handle_client(self, websocket: asyncio.WebSocketServerProtocol, path: str):
        """处理客户端连接"""
        client_id = None
        try:
            # 1. 认证
            auth_msg = await websocket.recv()
            auth_data = json.loads(auth_msg)

            if auth_data.get("type") != "auth":
                await websocket.send(json.dumps({"type": "error", "payload": {"message": "Authentication required"}}))
                return

            token = auth_data.get("payload", {}).get("token")
            client_id = self.auth.verify_token(token)

            if not client_id:
                await websocket.send(json.dumps({"type": "auth_failed", "payload": {"message": "Invalid token"}}))
                return

            self.clients[client_id] = websocket
            await websocket.send(json.dumps({"type": "auth_success", "payload": {"client_id": client_id}}))

            # 2. 消息循环
            async for message in websocket:
                await self.process_message(client_id, message)

        except asyncio.CancelledError:
            pass
        except Exception as e:
            print(f"Client error: {e}")
        finally:
            if client_id and client_id in self.clients:
                del self.clients[client_id]

    async def process_message(self, client_id: str, message: str):
        """处理客户端消息"""
        try:
            data = json.loads(message)
            msg = RelayMessage.from_dict(data)

            if msg.type == "ping":
                response = RelayMessage("pong", {"time": datetime.now().isoformat()})
                await self.send_to_client(client_id, response)

            elif msg.type == "execute":
                await self.execute_command(client_id, msg)

            elif msg.type == "query":
                await self.query_command(client_id, msg)

            elif msg.type == "cancel":
                await self.cancel_command(client_id, msg)

        except Exception as e:
            error_msg = RelayMessage("error", {"message": str(e)})
            await self.send_to_client(client_id, error_msg)

    async def execute_command(self, client_id: str, msg: RelayMessage):
        """执行命令"""
        action = msg.payload.get("action")
        params = msg.payload.get("params", {})

        # 创建命令
        command = CortexCommand(msg.command_id, CommandType.EXECUTE, action, params)
        self.commands[command.id] = command

        # 发送开始响应
        await self.send_to_client(client_id, RelayMessage("command_started", command.to_dict()))

        # 执行命令
        try:
            result = await self.execute_action(action, params)
            command.status = "completed"
            command.result = result
            command.completed_at = datetime.now().isoformat()

            await self.send_to_client(client_id, RelayMessage("command_completed", command.to_dict()))

        except Exception as e:
            command.status = "failed"
            command.error = str(e)
            command.completed_at = datetime.now().isoformat()

            await self.send_to_client(client_id, RelayMessage("command_failed", command.to_dict()))

    async def execute_action(self, action: str, params: dict) -> dict:
        """执行具体动作 - 可扩展"""
        # 这里可以集成实际的 Cortex 执行逻辑
        return {
            "status": "success",
            "action": action,
            "result": f"Executed {action} with params {params}"
        }

    async def query_command(self, client_id: str, msg: RelayMessage):
        """查询命令状态"""
        command_id = msg.payload.get("command_id")
        command = self.commands.get(command_id)

        if command:
            await self.send_to_client(client_id, RelayMessage("command_status", command.to_dict()))
        else:
            await self.send_to_client(client_id, RelayMessage("error", {"message": "Command not found"}))

    async def cancel_command(self, client_id: str, msg: RelayMessage):
        """取消命令"""
        command_id = msg.payload.get("command_id")
        command = self.commands.get(command_id)

        if command and command.status == "pending":
            command.status = "cancelled"
            await self.send_to_client(client_id, RelayMessage("command_cancelled", command.to_dict()))
        else:
            await self.send_to_client(client_id, RelayMessage("error", {"message": "Cannot cancel command"}))

    async def send_to_client(self, client_id: str, msg: RelayMessage):
        """发送消息给客户端"""
        if client_id in self.clients:
            await self.clients[client_id].send(json.dumps(msg.to_dict()))

    def register_handler(self, action: str, handler: Callable):
        """注册命令处理器"""
        self.command_handlers[action] = handler


class RelayClient:
    """中继客户端"""
    def __init__(self, url: str, token: str):
        self.url = url
        self.token = token
        self.ws = None
        self.command_handlers: dict[str, Callable] = {}

    async def connect(self):
        """连接到中继服务器"""
        import websockets
        self.ws = await websockets.connect(self.url)

        # 认证
        await self.ws.send(json.dumps({
            "type": "auth",
            "payload": {"token": self.token}
        }))

        auth_response = await self.ws.recv()
        data = json.loads(auth_response)

        if data.get("type") != "auth_success":
            raise Exception("Authentication failed")

        return data

    async def execute(self, action: str, params: dict = None) -> dict:
        """执行命令"""
        msg = RelayMessage("execute", {"action": action, "params": params or {}})
        await self.ws.send(json.dumps(msg.to_dict()))

        # 等待结果
        while True:
            response = await self.ws.recv()
            data = json.loads(response)

            if data["type"] == "command_completed":
                return data["payload"]["result"]
            elif data["type"] == "command_failed":
                raise Exception(data["payload"]["error"])

    async def close(self):
        """关闭连接"""
        if self.ws:
            await self.ws.close()


if __name__ == "__main__":
    # Example usage
    relay = SovereignRelay(host="0.0.0.0", port=8765)

    # 注册命令处理器
    relay.register_handler("echo", lambda params: {"echo": params.get("message")})

    # 启动服务器
    print("Starting Sovereign Relay...")
    asyncio.run(relay.start())
