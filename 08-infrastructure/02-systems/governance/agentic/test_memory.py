"""
Unit tests for MemoryManager - 三层记忆系统
基于 RFC-20260216-AGENTIC-WORKFLOW 的测试用例
"""

import tempfile
import time
from pathlib import Path

from memory import MemoryManager, MemoryType


class TestShortTermMemory:
    """短期记忆测试（带TTL）"""

    def test_add_and_get_short_term(self):
        """测试添加和获取短期记忆"""
        with tempfile.TemporaryDirectory() as tmpdir:
            mm = MemoryManager(worker_id="test-worker", base_dir=Path(tmpdir), short_term_ttl=3600)

            # 添加短期记忆
            result = mm.add_short_term("test_key", {"data": "test_value"}, tags=["test"])
            assert result is True

            # 获取短期记忆
            value = mm.get_short_term("test_key")
            assert value is not None
            assert value["data"] == "test_value"

    def test_short_term_ttl_expiration(self):
        """测试短期记忆TTL过期"""
        with tempfile.TemporaryDirectory() as tmpdir:
            mm = MemoryManager(
                worker_id="test-worker",
                base_dir=Path(tmpdir),
                short_term_ttl=3600,  # 默认1小时
            )

            # 添加短期记忆，设置短TTL（1秒）
            result = mm.add_short_term("expiring_key", "will_expire", ttl=1)
            assert result is True

            # 立即获取应该成功
            value = mm.get_short_term("expiring_key")
            assert value == "will_expire"

            # 等待TTL过期
            time.sleep(1.5)

            # 过期后获取应返回None
            expired_value = mm.get_short_term("expiring_key")
            assert expired_value is None

    def test_short_term_with_tags(self):
        """测试带标签的短期记忆"""
        with tempfile.TemporaryDirectory() as tmpdir:
            mm = MemoryManager(worker_id="test-worker", base_dir=Path(tmpdir))

            tags = ["important", "session"]
            result = mm.add_short_term("tagged_key", {"info": "data"}, tags=tags)
            assert result is True

            # 通过 list_short_term_keys 验证
            keys = mm.list_short_term_keys()
            assert "tagged_key" in keys

    def test_short_term_nonexistent_key(self):
        """测试获取不存在的短期记忆"""
        with tempfile.TemporaryDirectory() as tmpdir:
            mm = MemoryManager(worker_id="test-worker", base_dir=Path(tmpdir))

            value = mm.get_short_term("nonexistent_key")
            assert value is None

    def test_short_term_overwrite(self):
        """测试覆盖已有短期记忆"""
        with tempfile.TemporaryDirectory() as tmpdir:
            mm = MemoryManager(worker_id="test-worker", base_dir=Path(tmpdir))

            # 第一次添加
            mm.add_short_term("overwrite_key", {"version": 1})
            value1 = mm.get_short_term("overwrite_key")
            assert value1["version"] == 1

            # 覆盖
            mm.add_short_term("overwrite_key", {"version": 2})
            value2 = mm.get_short_term("overwrite_key")
            assert value2["version"] == 2


class TestWorkingMemory:
    """工作记忆测试（任务状态）"""

    def test_update_and_get_working_state(self):
        """测试更新和获取工作状态"""
        with tempfile.TemporaryDirectory() as tmpdir:
            mm = MemoryManager(worker_id="test-worker", base_dir=Path(tmpdir))

            # 更新工作状态
            task_state = {"status": "running", "progress": 50, "description": "Test task"}
            result = mm.update_working_state("task_001", task_state)
            assert result is True

            # 获取工作状态
            state = mm.get_working_state("task_001")
            assert state is not None
            assert state["status"] == "running"
            assert state["progress"] == 50
            assert state["description"] == "Test task"

    def test_update_working_state_incremental(self):
        """测试增量更新工作状态"""
        with tempfile.TemporaryDirectory() as tmpdir:
            mm = MemoryManager(worker_id="test-worker", base_dir=Path(tmpdir))

            # 初始状态
            mm.update_working_state("task_002", {"status": "running", "progress": 0})

            # 增量更新
            mm.update_working_state("task_002", {"status": "running", "progress": 50})
            state1 = mm.get_working_state("task_002")
            assert state1["progress"] == 50

            # 继续更新
            mm.update_working_state("task_002", {"status": "completed", "progress": 100})
            state2 = mm.get_working_state("task_002")
            assert state2["status"] == "completed"
            assert state2["progress"] == 100

    def test_working_state_nonexistent_task(self):
        """测试获取不存在的工作状态"""
        with tempfile.TemporaryDirectory() as tmpdir:
            mm = MemoryManager(worker_id="test-worker", base_dir=Path(tmpdir))

            state = mm.get_working_state("nonexistent_task")
            assert state is None

    def test_list_active_tasks(self):
        """测试列出活跃任务"""
        with tempfile.TemporaryDirectory() as tmpdir:
            mm = MemoryManager(worker_id="test-worker", base_dir=Path(tmpdir))

            # 创建活跃任务
            mm.update_working_state("active_task_1", {"status": "running"})
            mm.update_working_state("active_task_2", {"status": "pending"})
            # 创建已完成任务
            mm.update_working_state("completed_task", {"status": "completed"})

            active_tasks = mm.list_active_tasks()
            assert len(active_tasks) == 2
            task_ids = [t.get("task_id") for t in active_tasks]
            assert "active_task_1" in task_ids or "task_active_task_1" in task_ids

    def test_delete_task_state(self):
        """测试删除任务状态"""
        with tempfile.TemporaryDirectory() as tmpdir:
            mm = MemoryManager(worker_id="test-worker", base_dir=Path(tmpdir))

            mm.update_working_state("task_to_delete", {"status": "running"})
            assert mm.get_working_state("task_to_delete") is not None

            result = mm.delete_task_state("task_to_delete")
            assert result is True
            assert mm.get_working_state("task_to_delete") is None


class TestLongTermMemory:
    """长期记忆测试（知识存储）"""

    def test_save_long_term(self):
        """测试保存长期知识"""
        with tempfile.TemporaryDirectory() as tmpdir:
            mm = MemoryManager(worker_id="test-worker", base_dir=Path(tmpdir))

            result = mm.save_long_term(
                topic="python_tips",
                content="Use list comprehensions for cleaner code.",
                tags=["python", "coding"],
                importance=0.8,
            )
            assert result is True

            # 验证文件已创建
            knowledge = mm.get_knowledge("python_tips")
            assert knowledge is not None
            assert "list comprehensions" in knowledge["content"]
            assert "python" in knowledge["tags"]

    def test_query_knowledge_by_keyword(self):
        """测试通过关键词查询知识"""
        with tempfile.TemporaryDirectory() as tmpdir:
            mm = MemoryManager(worker_id="test-worker", base_dir=Path(tmpdir))

            # 保存多条知识
            mm.save_long_term(
                topic="python_basics",
                content="Python is a programming language.",
                tags=["python", "programming"],
            )
            mm.save_long_term(
                topic="javascript_basics",
                content="JavaScript is used for web development.",
                tags=["javascript", "web"],
            )
            mm.save_long_term(
                topic="python_advanced",
                content="Python decorators are powerful.",
                tags=["python", "advanced"],
            )

            # 查询包含 "python" 的知识
            results = mm.query_knowledge("python")
            assert len(results) >= 2  # 至少两条 python 相关

            # 验证结果内容
            topics = [r["topic"] for r in results]
            assert "python_basics" in topics or "python_advanced" in topics

    def test_query_knowledge_by_tag(self):
        """测试通过标签过滤查询"""
        with tempfile.TemporaryDirectory() as tmpdir:
            mm = MemoryManager(worker_id="test-worker", base_dir=Path(tmpdir))

            mm.save_long_term(topic="topic_a", content="Content A", tags=["tag1", "tag2"])
            mm.save_long_term(topic="topic_b", content="Content B", tags=["tag2", "tag3"])

            # 通过标签过滤
            results = mm.query_knowledge("Content", tags=["tag2"])
            assert len(results) >= 2

    def test_query_knowledge_top_k(self):
        """测试查询结果数量限制"""
        with tempfile.TemporaryDirectory() as tmpdir:
            mm = MemoryManager(worker_id="test-worker", base_dir=Path(tmpdir))

            # 保存多条知识
            for i in range(10):
                mm.save_long_term(
                    topic=f"topic_{i}", content=f"Test content number {i}", tags=["test"]
                )

            # 限制返回数量
            results = mm.query_knowledge("Test", top_k=3)
            assert len(results) <= 3

    def test_get_knowledge_nonexistent(self):
        """测试获取不存在的知识"""
        with tempfile.TemporaryDirectory() as tmpdir:
            mm = MemoryManager(worker_id="test-worker", base_dir=Path(tmpdir))

            knowledge = mm.get_knowledge("nonexistent_topic")
            assert knowledge is None

    def test_delete_knowledge(self):
        """测试删除知识"""
        with tempfile.TemporaryDirectory() as tmpdir:
            mm = MemoryManager(worker_id="test-worker", base_dir=Path(tmpdir))

            mm.save_long_term(topic="to_delete", content="This will be deleted", tags=["temp"])
            assert mm.get_knowledge("to_delete") is not None

            result = mm.delete_knowledge("to_delete")
            assert result is True
            assert mm.get_knowledge("to_delete") is None


class TestMemoryManagerUtilities:
    """记忆管理器工具方法测试"""

    def test_get_statistics(self):
        """测试获取统计信息"""
        with tempfile.TemporaryDirectory() as tmpdir:
            mm = MemoryManager(worker_id="test-worker", base_dir=Path(tmpdir))

            # 添加一些数据
            mm.add_short_term("stat_key", {"data": "value"})
            mm.update_working_state("stat_task", {"status": "running"})
            mm.save_long_term("stat_topic", "Knowledge content")

            stats = mm.get_statistics()
            assert "worker_id" in stats
            assert "short_term" in stats
            assert "working" in stats
            assert "long_term" in stats

    def test_cleanup(self):
        """测试清理过期数据"""
        with tempfile.TemporaryDirectory() as tmpdir:
            mm = MemoryManager(worker_id="test-worker", base_dir=Path(tmpdir))

            # 添加数据
            mm.add_short_term("cleanup_key", "value")
            mm.update_working_state("cleanup_task", {"status": "completed"})

            # 执行清理（清理30天前的数据）
            result = mm.cleanup(older_than_days=30)
            assert "short_term_cleaned" in result
            assert "working_cleaned" in result

    def test_directory_structure(self):
        """测试目录结构初始化"""
        with tempfile.TemporaryDirectory() as tmpdir:
            mm = MemoryManager(worker_id="test-worker", base_dir=Path(tmpdir))

            # 验证目录已创建
            short_term_path = mm.memory_dir / MemoryType.SHORT_TERM.value
            working_path = mm.memory_dir / MemoryType.WORKING.value
            long_term_path = mm.memory_dir / MemoryType.LONG_TERM.value

            assert short_term_path.exists()
            assert working_path.exists()
            assert long_term_path.exists()


class TestSecurityValidation:
    """安全性测试"""

    def test_path_traversal_prevention(self):
        """测试路径遍历攻击防护 - store_context会捕获异常并返回False"""
        with tempfile.TemporaryDirectory() as tmpdir:
            mm = MemoryManager(worker_id="test-worker", base_dir=Path(tmpdir))

            # 尝试路径遍历攻击 - 应返回False（异常被捕获）
            result = mm.add_short_term("../../../etc/passwd", "malicious")
            assert result is False

            result = mm.add_short_term("..\\\\..\\\\..\\\\windows\\\\system32", "malicious")
            assert result is False

    def test_empty_key_prevention(self):
        """测试空键防护 - store_context会捕获异常并返回False"""
        with tempfile.TemporaryDirectory() as tmpdir:
            mm = MemoryManager(worker_id="test-worker", base_dir=Path(tmpdir))

            result = mm.add_short_term("", "value")
            assert result is False

    def test_special_characters_in_key(self):
        """测试键中的特殊字符处理"""
        with tempfile.TemporaryDirectory() as tmpdir:
            mm = MemoryManager(worker_id="test-worker", base_dir=Path(tmpdir))

            # 包含路径分隔符的键应该被安全处理
            result = mm.add_short_term("key/with/slashes", "value")
            assert result is True

            # 验证可以正常获取
            value = mm.get_short_term("key/with/slashes")
            assert value == "value"


class TestWorkerIdNormalization:
    """Worker ID 规范化测试"""

    def test_worker_id_normalization(self):
        """测试Worker ID规范化（移除特殊字符）"""
        with tempfile.TemporaryDirectory() as tmpdir:
            mm = MemoryManager(worker_id="@Worker-Test-Worker", base_dir=Path(tmpdir))

            # 验证目录路径已规范化
            assert (
                "worker-test-worker" in str(mm.memory_dir).lower()
                or "test-worker" in str(mm.memory_dir).lower()
            )
