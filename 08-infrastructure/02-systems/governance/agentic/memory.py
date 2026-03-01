"""
Memory Manager - 三层记忆系统
基于 RFC-20260216-AGENTIC-WORKFLOW 实现的分层记忆管理器

功能:
- 短期记忆: 当前任务上下文 (带TTL)
- 工作记忆: 任务状态追踪
- 长期记忆: 跨会话知识积累
"""

import json
import os
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any


class MemoryType(str, Enum):
    """记忆类型枚举"""
    SHORT_TERM = "short_term"
    WORKING = "working"
    LONG_TERM = "long_term"


@dataclass
class MemoryEntry:
    """记忆条目"""
    memory_type: MemoryType
    key: str
    value: Any
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    ttl: int | None = None  # 仅短期记忆使用
    tags: list[str] = field(default_factory=list)
    importance: float = 0.5


@dataclass
class KnowledgeEntry:
    """知识条目"""
    topic: str
    content: str
    tags: list[str] = field(default_factory=list)
    importance: float = 0.5
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    access_count: int = 0


class MemoryManager:
    """
    三层记忆管理器

    - 短期记忆 (Short-term): 当前任务上下文，带TTL过期
    - 工作记忆 (Working): 任务状态追踪
    - 长期记忆 (Long-term): 跨会话知识积累
    """

    def __init__(
        self,
        worker_id: str,
        base_dir: Path | None = None,
        short_term_ttl: int = 3600,
        max_short_term_items: int = 100,
    ):
        """
        初始化记忆管理器

        Args:
            worker_id: Worker ID
            base_dir: 基础目录，默认为 ./memories/{worker_id}
            short_term_ttl: 短期记忆默认TTL（秒）
            max_short_term_items: 短期记忆最大条目数
        """
        self.worker_id = worker_id
        self.base_dir = base_dir or Path("./memories")
        self.short_term_ttl = short_term_ttl
        self.max_short_term_items = max_short_term_items

        # 计算实际目录路径
        worker_dir = worker_id.replace("@Worker-", "").replace("@", "").lower()
        self.memory_dir = self.base_dir / "memories" / worker_dir

        # 初始化各层目录
        self._init_directories()

    def _init_directories(self):
        """初始化记忆目录"""
        (self.memory_dir / MemoryType.SHORT_TERM.value).mkdir(parents=True, exist_ok=True)
        (self.memory_dir / MemoryType.WORKING.value).mkdir(parents=True, exist_ok=True)
        (self.memory_dir / MemoryType.LONG_TERM.value).mkdir(parents=True, exist_ok=True)

    # ===== 路径辅助 =====
    def _get_path(self, memory_type: MemoryType, key: str) -> Path:
        """获取记忆文件路径 - 带路径遍历安全检查"""
        if not key:
            raise ValueError("Key cannot be empty")

        # 检查路径遍历攻击
        # (os is imported at module level)
        normalized = os.path.normpath(key)
        if ".." in normalized or os.path.isabs(key):
            raise ValueError(f"Invalid key: path traversal detected: {key}")

        # 只取文件名部分，防止目录穿越
        safe_key = os.path.basename(key).replace("/", "_").replace("\\", "_")

        if not safe_key or safe_key in [".", ".."]:
            raise ValueError(f"Invalid key: {key}")

        return self.memory_dir / memory_type.value / f"{safe_key}.json"

    # ===== 短期记忆 (Context Window) =====

    def store_context(
        self,
        key: str,
        value: Any,
        ttl: int | None = None,
        tags: list[str] | None = None
    ) -> bool:
        """
        存储短期上下文 (带TTL)

        Args:
            key: 键名
            value: 值
            ttl: 过期时间（秒），默认使用实例默认值
            tags: 标签

        Returns:
            是否成功
        """
        try:
            # 检查容量限制
            self._cleanup_expired_short_term()

            data = {
                "key": key,
                "value": value,
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat(),
                "ttl": ttl or self.short_term_ttl,
                "tags": tags or [],
                "memory_type": MemoryType.SHORT_TERM.value
            }

            path = self._get_path(MemoryType.SHORT_TERM, key)
            path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            return True

        except Exception as e:
            print(f"Error storing context: {e}")
            return False

    def get_context(self, key: str) -> Any | None:
        """
        获取短期上下文

        Args:
            key: 键名

        Returns:
            值，如果不存在或过期返回None
        """
        path = self._get_path(MemoryType.SHORT_TERM, key)
        if not path.exists():
            return None

        try:
            data = json.loads(path.read_text(encoding="utf-8"))

            # 检查 TTL
            created = datetime.fromisoformat(data["created_at"])
            elapsed = (datetime.now() - created).total_seconds()
            ttl = data.get("ttl", self.short_term_ttl)

            if elapsed > ttl:
                path.unlink()  # 过期删除
                return None

            # 更新访问时间
            data["updated_at"] = datetime.now().isoformat()
            path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

            return data.get("value")

        except Exception as e:
            print(f"Error getting context: {e}")
            return None

    def _cleanup_expired_short_term(self):
        """清理过期的短期记忆"""
        memory_path = self.memory_dir / MemoryType.SHORT_TERM.value
        if not memory_path.exists():
            return

        now = datetime.now()
        count = 0

        for f in memory_path.glob("*.json"):
            try:
                data = json.loads(f.read_text(encoding="utf-8"))
                created = datetime.fromisoformat(data["created_at"])
                elapsed = (now - created).total_seconds()
                ttl = data.get("ttl", self.short_term_ttl)

                if elapsed > ttl:
                    f.unlink()
                    count += 1
            except Exception:
                pass

        # 如果数量仍然过多，按访问时间清理
        if count < 10:
            files = sorted(
                memory_path.glob("*.json"),
                key=lambda f: f.stat().st_mtime
            )
            for f in list(files)[:-self.max_short_term_items]:
                if f.exists():
                    f.unlink()

    def list_short_term_keys(self) -> list[str]:
        """列出所有短期记忆键"""
        memory_path = self.memory_dir / MemoryType.SHORT_TERM.value
        if not memory_path.exists():
            return []

        keys = []
        for f in memory_path.glob("*.json"):
            # 检查是否过期
            data = json.loads(f.read_text(encoding="utf-8"))
            created = datetime.fromisoformat(data["created_at"])
            elapsed = (datetime.now() - created).total_seconds()
            ttl = data.get("ttl", self.short_term_ttl)

            if elapsed <= ttl:
                keys.append(data.get("key", f.stem))

        return keys

    # ===== 工作记忆 (Task State) =====

    def update_task_state(self, task_id: str, state: dict) -> bool:
        """
        更新任务状态

        Args:
            task_id: 任务ID
            state: 任务状态

        Returns:
            是否成功
        """
        try:
            state["task_id"] = task_id
            state["updated_at"] = datetime.now().isoformat()

            if "created_at" not in state:
                state["created_at"] = datetime.now().isoformat()

            path = self._get_path(MemoryType.WORKING, f"task_{task_id}")
            path.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
            return True

        except Exception as e:
            print(f"Error updating task state: {e}")
            return False

    def get_task_state(self, task_id: str) -> dict | None:
        """
        获取任务状态

        Args:
            task_id: 任务ID

        Returns:
            任务状态字典
        """
        path = self._get_path(MemoryType.WORKING, f"task_{task_id}")
        if not path.exists():
            return None

        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception as e:
            print(f"Error getting task state: {e}")
            return None

    def delete_task_state(self, task_id: str) -> bool:
        """
        删除任务状态

        Args:
            task_id: 任务ID

        Returns:
            是否成功
        """
        path = self._get_path(MemoryType.WORKING, f"task_{task_id}")
        try:
            if path.exists():
                path.unlink()
            return True
        except Exception as e:
            print(f"Error deleting task state: {e}")
            return False

    def list_active_tasks(self) -> list[dict]:
        """
        列出活跃任务

        Returns:
            活跃任务列表
        """
        tasks = []
        memory_path = self.memory_dir / MemoryType.WORKING.value

        if not memory_path.exists():
            return tasks

        for f in memory_path.glob("task_*.json"):
            try:
                task = json.loads(f.read_text(encoding="utf-8"))
                if task.get("status") not in ["completed", "failed", "cancelled"]:
                    tasks.append(task)
            except Exception:
                pass

        return sorted(tasks, key=lambda t: t.get("updated_at", ""), reverse=True)

    def list_all_tasks(self) -> list[dict]:
        """
        列出所有任务

        Returns:
            所有任务列表
        """
        tasks = []
        memory_path = self.memory_dir / MemoryType.WORKING.value

        if not memory_path.exists():
            return tasks

        for f in memory_path.glob("task_*.json"):
            try:
                task = json.loads(f.read_text(encoding="utf-8"))
                tasks.append(task)
            except Exception:
                pass

        return sorted(tasks, key=lambda t: t.get("updated_at", ""), reverse=True)

    # ===== 长期记忆 (Persistent Knowledge) =====

    def store_knowledge(
        self,
        topic: str,
        content: str,
        tags: list[str] | None = None,
        importance: float = 0.5
    ) -> bool:
        """
        存储长期知识

        Args:
            topic: 主题
            content: 内容
            tags: 标签
            importance: 重要性 (0-1)

        Returns:
            是否成功
        """
        try:
            # 检查是否已存在
            existing = self.get_knowledge(topic)
            now = datetime.now().isoformat()

            metadata = {
                "topic": topic,
                "tags": tags or [],
                "importance": importance,
                "created_at": existing.get("created_at", now) if existing else now,
                "updated_at": now,
                "access_count": existing.get("access_count", 0) if existing else 0
            }

            # 使用 Markdown 格式存储
            content_with_meta = f"""---
{json.dumps(metadata, indent=2, ensure_ascii=False)}
---

{content}
"""
            path = self._get_path(MemoryType.LONG_TERM, topic)
            path.write_text(content_with_meta, encoding="utf-8")
            return True

        except Exception as e:
            print(f"Error storing knowledge: {e}")
            return False

    def get_knowledge(self, topic: str) -> dict | None:
        """
        获取知识条目

        Args:
            topic: 主题

        Returns:
            知识条目字典
        """
        path = self._get_path(MemoryType.LONG_TERM, topic)
        if not path.exists():
            return None

        try:
            content = path.read_text(encoding="utf-8")

            # 解析 frontmatter
            if content.startswith("---"):
                parts = content.split("---", 2)
                if len(parts) >= 3:
                    metadata = json.loads(parts[1].strip())
                    content = parts[2].strip()

                    # 增加访问计数
                    metadata["access_count"] = metadata.get("access_count", 0) + 1

                    # 更新文件
                    path.write_text(
                        f"---\n{json.dumps(metadata, indent=2, ensure_ascii=False)}\n---\n\n{content}",
                        encoding="utf-8"
                    )

                    return {
                        "topic": metadata.get("topic"),
                        "content": content,
                        "tags": metadata.get("tags", []),
                        "importance": metadata.get("importance", 0.5),
                        "created_at": metadata.get("created_at"),
                        "updated_at": metadata.get("updated_at"),
                        "access_count": metadata.get("access_count", 0)
                    }

            return None

        except Exception as e:
            print(f"Error getting knowledge: {e}")
            return None

    def query_knowledge(
        self,
        query: str,
        tags: list[str] | None = None,
        top_k: int = 5
    ) -> list[dict]:
        """
        查询知识 (简单关键词匹配)

        Args:
            query: 查询关键词
            tags: 标签过滤
            top_k: 返回数量限制

        Returns:
            匹配的知识列表
        """
        results = []
        memory_path = self.memory_dir / MemoryType.LONG_TERM.value

        if not memory_path.exists():
            return results

        query_lower = query.lower()

        for f in memory_path.glob("*.json"):
            try:
                content = f.read_text(encoding="utf-8")

                # 解析 frontmatter
                metadata = {}
                actual_content = content

                if content.startswith("---"):
                    parts = content.split("---", 2)
                    if len(parts) >= 3:
                        metadata = json.loads(parts[1].strip())
                        actual_content = parts[2].strip()

                # 标签过滤
                if tags:
                    item_tags = metadata.get("tags", [])
                    if not any(t in item_tags for t in tags):
                        continue

                # 关键词匹配
                if (query_lower in actual_content.lower() or
                    query_lower in metadata.get("topic", "").lower() or
                    any(query_lower in t.lower() for t in metadata.get("tags", []))):

                    results.append({
                        "topic": metadata.get("topic", f.stem),
                        "content": actual_content[:500],  # 截断内容
                        "tags": metadata.get("tags", []),
                        "importance": metadata.get("importance", 0.5),
                        "access_count": metadata.get("access_count", 0),
                        "relevance": self._calculate_relevance(query, actual_content, metadata)
                    })

            except Exception:
                pass

        # 按相关性排序
        results.sort(key=lambda x: x["relevance"], reverse=True)
        return results[:top_k]

    def _calculate_relevance(self, query: str, content: str, metadata: dict) -> float:
        """计算查询相关性分数"""
        score = 0.0
        query_lower = query.lower()

        # 标题匹配
        if query_lower in metadata.get("topic", "").lower():
            score += 0.5

        # 标签匹配
        if any(query_lower in t.lower() for t in metadata.get("tags", [])):
            score += 0.3

        # 内容匹配
        content_lower = content.lower()
        score += min(content_lower.count(query_lower) * 0.1, 0.4)

        # 重要性加权
        score *= (0.5 + metadata.get("importance", 0.5) * 0.5)

        # 访问次数加权
        access_count = metadata.get("access_count", 0)
        score *= (1 + min(access_count * 0.05, 0.5))

        return min(score, 1.0)

    def list_knowledge_topics(self, tags: list[str] | None = None) -> list[dict]:
        """
        列出所有知识主题

        Args:
            tags: 标签过滤

        Returns:
            知识主题列表
        """
        topics = []
        memory_path = self.memory_dir / MemoryType.LONG_TERM.value

        if not memory_path.exists():
            return topics

        for f in memory_path.glob("*.json"):
            try:
                content = f.read_text(encoding="utf-8")

                if content.startswith("---"):
                    parts = content.split("---", 2)
                    if len(parts) >= 3:
                        metadata = json.loads(parts[1].strip())

                        # 标签过滤
                        if tags:
                            item_tags = metadata.get("tags", [])
                            if not any(t in item_tags for t in tags):
                                continue

                        topics.append({
                            "topic": metadata.get("topic", f.stem),
                            "tags": metadata.get("tags", []),
                            "importance": metadata.get("importance", 0.5),
                            "updated_at": metadata.get("updated_at"),
                            "access_count": metadata.get("access_count", 0)
                        })

            except Exception:
                pass

        return sorted(topics, key=lambda t: (t["importance"], t["access_count"]), reverse=True)

    def delete_knowledge(self, topic: str) -> bool:
        """
        删除知识条目

        Args:
            topic: 主题

        Returns:
            是否成功
        """
        path = self._get_path(MemoryType.LONG_TERM, topic)
        try:
            if path.exists():
                path.unlink()
            return True
        except Exception as e:
            print(f"Error deleting knowledge: {e}")
            return False

    # ===== 统计和清理 =====

    def get_statistics(self) -> dict:
        """获取记忆统计"""
        stats = {
            "worker_id": self.worker_id,
            "short_term": {
                "count": len(self.list_short_term_keys()),
                "path": str(self.memory_dir / MemoryType.SHORT_TERM.value)
            },
            "working": {
                "active_count": len(self.list_active_tasks()),
                "total_count": len(self.list_all_tasks()),
                "path": str(self.memory_dir / MemoryType.WORKING.value)
            },
            "long_term": {
                "count": len(self.list_knowledge_topics()),
                "path": str(self.memory_dir / MemoryType.LONG_TERM.value)
            }
        }
        return stats

    def cleanup(self, older_than_days: int = 30) -> dict:
        """
        清理过期数据

        Args:
            older_than_days: 清理多少天前的数据

        Returns:
            清理结果统计
        """
        result = {
            "short_term_cleaned": 0,
            "working_cleaned": 0,
            "knowledge_cleaned": 0
        }

        now = datetime.now()
        cutoff = now.timestamp() - (older_than_days * 86400)

        # 清理短期记忆
        st_path = self.memory_dir / MemoryType.SHORT_TERM.value
        if st_path.exists():
            for f in st_path.glob("*.json"):
                if f.stat().st_mtime < cutoff:
                    f.unlink()
                    result["short_term_cleaned"] += 1

        # 清理已完成的工作记忆
        w_path = self.memory_dir / MemoryType.WORKING.value
        if w_path.exists():
            for f in w_path.glob("task_*.json"):
                try:
                    data = json.loads(f.read_text(encoding="utf-8"))
                    if data.get("status") in ["completed", "failed", "cancelled"]:
                        if f.stat().st_mtime < cutoff:
                            f.unlink()
                            result["working_cleaned"] += 1
                except Exception:
                    pass

        return result



    # ===== RFC 兼容别名 (Compatibility Aliases) =====
    # 以下方法为 RFC-20260216-AGENTIC-WORKFLOW 规定的标准接口名称

    def add_short_term(self, key: str, value: Any, ttl: int | None = None, tags: list[str] | None = None) -> bool:
        """
        添加短期记忆条目。

        store_context 的标准别名，遵循 RFC 定义的接口规范。

        Args:
            key: 记忆键名
            value: 记忆值（任意可序列化对象）
            ttl: 过期时间（秒），None 则使用默认值
            tags: 可选标签列表

        Returns:
            是否成功存储
        """
        return self.store_context(key=key, value=value, ttl=ttl, tags=tags)

    def get_short_term(self, key: str) -> Any | None:
        """
        获取短期记忆条目。

        get_context 的标准别名，遵循 RFC 定义的接口规范。

        Args:
            key: 记忆键名

        Returns:
            记忆值，不存在或过期返回 None
        """
        return self.get_context(key=key)

    def update_working_state(self, task_id: str, state: dict) -> bool:
        """
        更新工作记忆中的任务状态。

        update_task_state 的标准别名，遵循 RFC 定义的接口规范。

        Args:
            task_id: 任务唯一标识
            state: 任务状态字典

        Returns:
            是否成功更新
        """
        return self.update_task_state(task_id=task_id, state=state)

    def get_working_state(self, task_id: str) -> dict | None:
        """
        获取工作记忆中的任务状态。

        get_task_state 的标准别名，遵循 RFC 定义的接口规范。

        Args:
            task_id: 任务唯一标识

        Returns:
            任务状态字典，不存在返回 None
        """
        return self.get_task_state(task_id=task_id)

    def save_long_term(self, topic: str, content: str, tags: list[str] | None = None, importance: float = 0.5) -> bool:
        """
        保存长期知识条目。

        store_knowledge 的标准别名，遵循 RFC 定义的接口规范。

        Args:
            topic: 知识主题
            content: 知识内容
            tags: 可选标签列表
            importance: 重要性评分 (0.0-1.0)

        Returns:
            是否成功保存
        """
        return self.store_knowledge(topic=topic, content=content, tags=tags, importance=importance)

# ===== 便捷函数 =====

def create_memory_manager(
    worker_id: str,
    base_dir: Path | None = None
) -> MemoryManager:
    """
    创建记忆管理器

    Args:
        worker_id: Worker ID
        base_dir: 基础目录

    Returns:
        MemoryManager 实例
    """
    return MemoryManager(worker_id=worker_id, base_dir=base_dir)


# ===== 测试 =====

if __name__ == "__main__":
    import tempfile

    with tempfile.TemporaryDirectory() as tmpdir:
        # 创建记忆管理器
        mm = MemoryManager(
            worker_id="@Worker-Test",
            base_dir=Path(tmpdir)
        )

        # 测试短期记忆
        print("=== 测试短期记忆 ===")
        mm.store_context("test_key", {"data": "test_value"}, ttl=10)
        value = mm.get_context("test_key")
        print(f"存储值: {value}")
        print(f"键列表: {mm.list_short_term_keys()}")

        # 测试工作记忆
        print("\n=== 测试工作记忆 ===")
        mm.update_task_state("task_001", {
            "status": "running",
            "progress": 50
        })
        task = mm.get_task_state("task_001")
        print(f"任务状态: {task}")
        print(f"活跃任务: {mm.list_active_tasks()}")

        # 测试长期记忆
        print("\n=== 测试长期记忆 ===")
        mm.store_knowledge(
            topic="test_knowledge",
            content="这是一个测试知识条目",
            tags=["test", "sample"],
            importance=0.8
        )
        knowledge = mm.get_knowledge("test_knowledge")
        print(f"知识条目: {knowledge}")
        results = mm.query_knowledge("测试")
        print(f"查询结果: {results}")

        # 统计
        print("\n=== 统计 ===")
        print(f"统计: {mm.get_statistics()}")
