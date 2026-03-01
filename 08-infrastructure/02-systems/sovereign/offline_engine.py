#!/usr/bin/env python3
"""
Offline Mode Engine - 本地优先执行配置与离线队列管理。

设计目标:
- Offline Queue: 离线操作队列
- Local Cache: 本地缓存策略
- Conflict Resolution: 数据一致性
"""
import json
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any


class SyncStatus(Enum):
    """同步状态"""
    PENDING = "pending"
    SYNCING = "syncing"
    SYNCED = "synced"
    CONFLICT = "conflict"
    FAILED = "failed"


class OfflineOperation:
    """离线操作"""
    def __init__(self, op_id: str, operation: str, payload: dict, priority: int = 0):
        self.id = op_id
        self.operation = operation
        self.payload = payload
        self.priority = priority
        self.status = SyncStatus.PENDING
        self.created_at = datetime.now().isoformat()
        self.synced_at: str | None = None
        self.retry_count = 0

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "operation": self.operation,
            "payload": self.payload,
            "priority": self.priority,
            "status": self.status.value,
            "created_at": self.created_at,
            "synced_at": self.synced_at,
            "retry_count": self.retry_count
        }

    @staticmethod
    def from_dict(data: dict) -> 'OfflineOperation':
        op = OfflineOperation(data['id'], data['operation'], data['payload'], data.get('priority', 0))
        op.status = SyncStatus(data.get('status', 'pending'))
        op.synced_at = data.get('synced_at')
        op.retry_count = data.get('retry_count', 0)
        return op


class LocalCache:
    """本地缓存"""
    def __init__(self, cache_dir: str = "07-memory/07-cache"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.metadata_file = self.cache_dir / "metadata.json"
        self._load_metadata()

    def _load_metadata(self):
        if self.metadata_file.exists():
            with open(self.metadata_file) as f:
                self.metadata = json.load(f)
        else:
            self.metadata = {"entries": {}, "version": 1}

    def _save_metadata(self):
        with open(self.metadata_file, 'w') as f:
            json.dump(self.metadata, f, indent=2)

    def get(self, key: str) -> Any | None:
        """获取缓存"""
        entry = self.metadata["entries"].get(key)
        if not entry:
            return None

        # 检查过期
        if entry.get("expires_at"):
            expires = datetime.fromisoformat(entry["expires_at"])
            if datetime.now() > expires:
                del self.metadata["entries"][key]
                self._save_metadata()
                return None

        # 读取缓存文件
        cache_file = self.cache_dir / f"{key}.cache"
        if cache_file.exists():
            with open(cache_file) as f:
                return json.load(f)
        return None

    def set(self, key: str, value: Any, ttl: int = 3600):
        """设置缓存"""
        # 保存到文件
        cache_file = self.cache_dir / f"{key}.cache"
        with open(cache_file, 'w') as f:
            json.dump(value, f)

        # 更新元数据
        expires_at = None
        if ttl > 0:
            expires_at = (datetime.now().timestamp() + ttl)
            expires_at = datetime.fromtimestamp(expires_at).isoformat()

        self.metadata["entries"][key] = {
            "created_at": datetime.now().isoformat(),
            "expires_at": expires_at,
            "size": cache_file.stat().st_size
        }
        self._save_metadata()

    def delete(self, key: str):
        """删除缓存"""
        cache_file = self.cache_dir / f"{key}.cache"
        if cache_file.exists():
            cache_file.unlink()
        if key in self.metadata["entries"]:
            del self.metadata["entries"][key]
            self._save_metadata()

    def clear_expired(self):
        """清除过期缓存"""
        now = datetime.now()
        to_delete = []
        for key, entry in self.metadata["entries"].items():
            if entry.get("expires_at"):
                expires = datetime.fromisoformat(entry["expires_at"])
                if now > expires:
                    to_delete.append(key)

        for key in to_delete:
            self.delete(key)

        return len(to_delete)


class OfflineQueue:
    """离线队列"""
    def __init__(self, queue_file: str = "07-memory/07-cache/offline_queue.json"):
        self.queue_file = Path(queue_file)
        self.queue_file.parent.mkdir(parents=True, exist_ok=True)
        self._load()

    def _load(self):
        if self.queue_file.exists():
            with open(self.queue_file) as f:
                data = json.load(f)
                self.operations = [OfflineOperation.from_dict(op) for op in data]
        else:
            self.operations = []

    def _save(self):
        with open(self.queue_file, 'w') as f:
            json.dump([op.to_dict() for op in self.operations], f, indent=2)

    def enqueue(self, operation: str, payload: dict, priority: int = 0) -> str:
        """入队"""
        op_id = f"op-{datetime.now().strftime('%Y%m%d%H%M%S')}-{len(self.operations)}"
        op = OfflineOperation(op_id, operation, payload, priority)
        self.operations.append(op)
        self._save()
        return op_id

    def dequeue(self) -> OfflineOperation | None:
        """出队（按优先级）"""
        if not self.operations:
            return None

        # 按优先级排序
        self.operations.sort(key=lambda x: (-x.priority, x.created_at))
        return self.operations.pop(0)

    def get_pending(self) -> list[OfflineOperation]:
        """获取所有待同步操作"""
        return [op for op in self.operations if op.status == SyncStatus.PENDING]

    def mark_synced(self, op_id: str):
        """标记已同步"""
        for op in self.operations:
            if op.id == op_id:
                op.status = SyncStatus.SYNCED
                op.synced_at = datetime.now().isoformat()
                break
        self._save()

    def retry_failed(self, max_retries: int = 3):
        """重试失败的操作"""
        for op in self.operations:
            if op.status == SyncStatus.FAILED and op.retry_count < max_retries:
                op.status = SyncStatus.PENDING
                op.retry_count += 1
        self._save()

    def get_stats(self) -> dict:
        """获取统计"""
        stats = {
            "total": len(self.operations),
            "pending": 0,
            "syncing": 0,
            "synced": 0,
            "conflict": 0,
            "failed": 0
        }
        for op in self.operations:
            stats[op.status.value] = stats.get(op.status.value, 0) + 1
        return stats


class OfflineEngine:
    """
    Offline Mode Engine 主类
    """
    def __init__(self):
        self.queue = OfflineQueue()
        self.cache = LocalCache()

    def execute_offline(self, operation: str, payload: dict) -> str:
        """离线执行（加入队列）"""
        return self.queue.enqueue(operation, payload)

    def sync(self) -> dict:
        """同步（模拟）"""
        pending = self.queue.get_pending()
        synced = 0

        for op in pending:
            op.status = SyncStatus.SYNCING
            self.queue._save()

            # 模拟同步（实际需要 WebSocket 连接）
            # 这里简单处理：假设都成功
            self.queue.mark_synced(op.id)
            synced += 1

        return {"synced": synced, "remaining": len(self.queue.get_pending())}

    def get_cache(self, key: str) -> Any | None:
        """获取缓存"""
        return self.cache.get(key)

    def set_cache(self, key: str, value: Any, ttl: int = 3600):
        """设置缓存"""
        self.cache.set(key, value, ttl)

    def cleanup(self) -> int:
        """清理过期缓存"""
        return self.cache.clear_expired()

    def get_status(self) -> dict:
        """获取状态"""
        return {
            "queue": self.queue.get_stats(),
            "cache_entries": len(self.cache.metadata["entries"])
        }


class OfflineProfile:
    """离线执行配置文件"""

    # 预定义配置文件
    PROFILES = {
        "full_offline": {
            "description": "完全离线模式 - 所有操作本地执行",
            "queue_enabled": True,
            "cache_ttl": 7 * 24 * 3600,  # 7天
            "sync_on_reconnect": True,
            "max_queue_size": 1000,
            "priority_mode": "fifo"
        },
        "low_bandwidth": {
            "description": "低带宽模式 - 仅同步关键操作",
            "queue_enabled": True,
            "cache_ttl": 24 * 3600,  # 1天
            "sync_on_reconnect": True,
            "max_queue_size": 100,
            "priority_mode": "priority",  # 优先同步高优先级操作
            "batch_size": 10
        },
        "intermittent": {
            "description": "间歇连接模式 - 频繁断网",
            "queue_enabled": True,
            "cache_ttl": 12 * 3600,  # 12小时
            "sync_on_reconnect": True,
            "max_queue_size": 500,
            "priority_mode": "priority",
            "auto_sync_interval": 300  # 每5分钟尝试一次
        },
        "sync_always": {
            "description": "始终在线模式 - 尽可能实时同步",
            "queue_enabled": False,
            "cache_ttl": 3600,  # 1小时
            "sync_on_reconnect": False,
            "max_queue_size": 10,
            "priority_mode": "fifo"
        }
    }

    def __init__(self, profile_name: str = "full_offline"):
        self.name = profile_name
        self.config = self.PROFILES.get(profile_name, self.PROFILES["full_offline"])

    def get(self, key: str, default: Any = None) -> Any:
        """获取配置项"""
        return self.config.get(key, default)

    def apply_to_engine(self, engine: 'OfflineEngine') -> None:
        """将配置应用到引擎"""
        # 应用缓存 TTL
        # Note: 这里可以扩展更多配置应用逻辑
        pass


class ConnectivityMonitor:
    """连接状态监控器"""

    def __init__(self):
        self.status = "unknown"  # online, offline, degraded
        self.latency = 0
        self.last_check = None
        self.check_interval = 30  # 秒

    def check_connectivity(self) -> str:
        """检查连接状态"""
        import socket
        import time

        self.last_check = time.time()

        try:
            # 尝试连接知名DNS服务器
            socket.setdefaulttimeout(5)
            socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect(("8.8.8.8", 53))
            self.status = "online"
            return "online"
        except Exception:
            self.status = "offline"
            return "offline"

    def get_recommended_profile(self) -> str:
        """根据连接状态推荐配置文件"""
        if self.status == "online":
            return "sync_always"
        elif self.status == "offline":
            return "full_offline"
        else:
            return "intermittent"


class MockConnectivityMonitor(ConnectivityMonitor):
    """Simulation/mocking interface for ConnectivityMonitor.

    Use in tests and offline development environments to avoid real network calls.

    Usage:
        # Force offline scenario
        monitor = MockConnectivityMonitor(preset="offline")
        guardian = FileSystemGuardian.__new__(FileSystemGuardian)
        guardian.monitor = monitor

        # Simulate degraded network
        monitor = MockConnectivityMonitor(preset="degraded")

        # Dynamic control
        monitor = MockConnectivityMonitor()
        monitor.set_status("online")
        assert monitor.check_connectivity() == "online"
    """

    PRESETS = {
        "online":   {"status": "online",   "profile": "sync_always"},
        "offline":  {"status": "offline",  "profile": "full_offline"},
        "degraded": {"status": "degraded", "profile": "intermittent"},
    }

    def __init__(self, preset: str = "online"):
        super().__init__()
        if preset not in self.PRESETS:
            raise ValueError(f"Unknown preset '{preset}'. Choose from: {list(self.PRESETS)}")
        cfg = self.PRESETS[preset]
        self.status = cfg["status"]
        self._forced_profile: str | None = cfg["profile"]
        self.call_count = 0  # tracks how many times check_connectivity was called

    def check_connectivity(self) -> str:
        """Return preset status without any real network I/O."""
        import time
        self.last_check = time.time()
        self.call_count += 1
        return self.status

    def set_status(self, status: str) -> None:
        """Dynamically change the simulated connectivity status.

        Args:
            status: One of 'online', 'offline', 'degraded', or 'unknown'.
        """
        self.status = status
        cfg = self.PRESETS.get(status)
        self._forced_profile = cfg["profile"] if cfg else "intermittent"

    def get_recommended_profile(self) -> str:
        """Return the profile matching the simulated status."""
        if self._forced_profile:
            return self._forced_profile
        return super().get_recommended_profile()


if __name__ == "__main__":
    # Test Offline Engine
    engine = OfflineEngine()

    # 1. 离线执行
    op_id = engine.execute_offline("create_note", {"title": "Test", "content": "Hello"})
    print(f"Offline operation: {op_id}")

    # 2. 设置缓存
    engine.set_cache("user_pref", {"theme": "dark", "lang": "zh"}, ttl=60)
    print("Cache set")

    # 3. 获取缓存
    cached = engine.get_cache("user_pref")
    print(f"Cached: {cached}")

    # 4. 同步
    result = engine.sync()
    print(f"Sync result: {result}")

    # 5. 状态
    status = engine.get_status()
    print(f"Status: {status}")
