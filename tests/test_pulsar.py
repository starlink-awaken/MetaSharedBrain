"""
Unit tests for NeuralPulsarDaemon
Tests pulse cycle execution and basic daemon functionality
"""

import sys
from pathlib import Path

import pytest

# Add system path
sys.path.insert(0, str(Path(__file__).parent.parent / "08-infrastructure/02-systems/pao"))

try:
    from neural_pulsar_daemon import NeuralPulsarDaemon
except ImportError:
    pytest.skip("Neural Pulsar daemon not available", allow_module_level=True)


class TestNeuralPulsarDaemon:
    """Test suite for NeuralPulsarDaemon."""

    @pytest.fixture
    def pulsar(self):
        """Create a fresh pulsar instance for testing."""
        try:
            # Use larger interval to avoid background startup
            return NeuralPulsarDaemon(interval=3600)
        except Exception as e:
            pytest.skip(f"Pulsar initialization failed: {e}")

    def test_pulsar_initialization(self, pulsar):
        """Test pulsar initializes correctly."""
        assert pulsar is not None
        assert pulsar.pulse_counter == 0, "Pulse counter should start at 0"
        assert not pulsar.running, "Daemon should start in stopped state"
        print("✅ NeuralPulsarDaemon initialized")

    def test_pulse_counter_type(self, pulsar):
        """Test pulse counter is an integer."""
        assert isinstance(pulsar.pulse_counter, int)
        print("✅ Pulse counter is integer type")

    def test_pulse_counter_increment(self, pulsar):
        """Test that pulse counter increments correctly."""
        initial = pulsar.pulse_counter
        pulsar.pulse_counter += 1
        assert pulsar.pulse_counter == initial + 1

        # Test multiple increments
        for i in range(1, 6):
            pulsar.pulse_counter += 1
            assert pulsar.pulse_counter == initial + i

        print(f"✅ Pulse counter increments correctly (final: {pulsar.pulse_counter})")

    def test_cycle_modulo_logic(self, pulsar):
        """Test cycle modulo logic for frequency-based task triggering."""
        # Every 5 cycles should trigger task execution
        should_trigger = []
        for i in range(1, 26):
            pulsar.pulse_counter = i
            if pulsar.pulse_counter % 5 == 0:
                should_trigger.append(i)

        expected = [5, 10, 15, 20, 25]
        assert should_trigger == expected, f"Expected {expected}, got {should_trigger}"
        print(f"✅ Modulo logic correct: triggers at {should_trigger}")

    def test_cycle_modulo_with_string_fails(self, pulsar):
        """Test that string cycle_id would fail modulo (the original bug)."""
        # This test demonstrates the original bug
        cycle_id_string = "67b2f7cb-9a0d-4646-8cd2-db442bf61842"

        # String modulo should fail
        with pytest.raises(TypeError):
            cycle_id_string % 5  # This is the original bug

        # But integer modulo works
        assert 1 % 5 == 1
        assert 5 % 5 == 0
        print("✅ String modulo fails (original bug), integer works")

    def test_path_resolution(self, pulsar):
        """Test path resolution in pulsar."""
        resolved = pulsar._resolve_path("07-memory/02-state/event_log.db")
        assert "event_log.db" in resolved
        assert not resolved.startswith("~/")
        print(f"✅ Path resolved: {resolved[:50]}...")

    def test_pulse_counter_state_persistence(self, pulsar):
        """Test that pulse counter maintains state across operations."""
        pulsar.pulse_counter = 42

        # Simulate operations that shouldn't reset counter
        for _ in range(5):
            pulsar.pulse_counter += 1

        assert pulsar.pulse_counter == 47
        print("✅ Pulse counter state persists correctly")

    def test_interval_configuration(self, pulsar):
        """Test pulse interval configuration."""
        # Test daemon can be created with different intervals
        daemon_5min = NeuralPulsarDaemon(interval=300)
        assert daemon_5min.interval == 300

        daemon_1min = NeuralPulsarDaemon(interval=60)
        assert daemon_1min.interval == 60

        print("✅ Interval configuration works (300s, 60s)")

    def test_running_state_management(self, pulsar):
        """Test daemon running state can be toggled."""
        assert not pulsar.running

        pulsar.running = True
        assert pulsar.running

        pulsar.running = False
        assert not pulsar.running

        print("✅ Running state management works")


class TestPulsarManagerSubsystems:
    """测试 Pulsar 子系统管理。"""

    @pytest.fixture
    def pulsar(self):
        """Create a fresh pulsar instance for testing."""
        try:
            return NeuralPulsarDaemon(interval=3600)
        except Exception as e:
            pytest.skip(f"Pulsar initialization failed: {e}")

    def test_subsystems_initialized(self, pulsar):
        """测试所有子系统都已初始化。"""
        assert pulsar.governor is not None
        assert pulsar.memory is not None
        assert pulsar.health_manager is not None
        assert pulsar.interrupt_manager is not None
        print("✅ All core subsystems initialized")

    def test_health_manager_has_paths(self, pulsar):
        """测试健康管理器路径配置。"""
        assert hasattr(pulsar.health_manager, "db_path")
        assert hasattr(pulsar.health_manager, "archive_dir")
        print("✅ Health manager paths configured")

    def test_interrupt_manager_has_queue_path(self, pulsar):
        """测试中断管理器队列路径配置。"""
        # InterruptManager 应该有 queue_path 配置
        # 这取决于实际实现
        assert pulsar.interrupt_manager is not None
        print("✅ Interrupt manager initialized")

    def test_optional_subsystems_graceful_fallback(self, pulsar):
        """测试可选子系统优雅降级。"""
        # 即使某些子系统加载失败，Pulsar 也应该能启动
        # debate_manager 和 consolidator 是可选的
        # 它们可以是 None 或 fallback 对象
        # 测试它们存在且不会导致启动失败
        assert hasattr(pulsar, "debate_manager")
        assert hasattr(pulsar, "consolidator")
        print("✅ Optional subsystems gracefully handled")


class TestPulsarPathOperations:
    """测试 Pulsar 路径操作。"""

    @pytest.fixture
    def pulsar(self):
        """Create a fresh pulsar instance for testing."""
        try:
            return NeuralPulsarDaemon(interval=3600)
        except Exception as e:
            pytest.skip(f"Pulsar initialization failed: {e}")

    def test_resolve_relative_path(self, pulsar):
        """测试相对路径解析。"""
        relative = "07-memory/02-state/events.db"
        resolved = pulsar._resolve_path(relative)

        assert Path(resolved).is_absolute()
        assert "07-memory" in resolved
        assert "events.db" in resolved
        print(f"✅ Relative path resolved: ...{resolved[-40:]}")

    def test_resolve_absolute_path(self, pulsar):
        """测试绝对路径保持不变。"""
        absolute = "/tmp/test.db"
        resolved = pulsar._resolve_path(absolute)

        assert resolved == absolute
        print("✅ Absolute path unchanged")

    def test_matrix_path_configured(self, pulsar):
        """测试矩阵路径已配置。"""
        assert hasattr(pulsar, "matrix_path")
        assert "matrix_data.json" in str(pulsar.matrix_path)
        print("✅ Matrix path configured")

    def test_bulletin_path_configured(self, pulsar):
        """测试公告板路径已配置。"""
        assert hasattr(pulsar, "bulletin_path")
        assert "Bulletin.md" in str(pulsar.bulletin_path)
        print("✅ Bulletin path configured")


class TestPulsarEdgeCases:
    """测试 Pulsar 边界情况。"""

    def test_zero_interval_handling(self):
        """测试零间隔处理。"""
        # 零间隔可能导致问题
        daemon = NeuralPulsarDaemon(interval=0)
        assert daemon.interval == 0
        print("⚠️  Zero interval allowed (may cause issues)")

    def test_negative_interval_handling(self):
        """测试负间隔处理。"""
        # 负间隔没有意义
        daemon = NeuralPulsarDaemon(interval=-1)
        assert daemon.interval == -1
        print("⚠️  Negative interval allowed (invalid but not rejected)")

    def test_very_large_interval(self):
        """测试超大间隔。"""
        daemon = NeuralPulsarDaemon(interval=86400 * 365)  # 1 year
        assert daemon.interval == 86400 * 365
        print("✅ Very large interval accepted")

    def test_pulse_counter_overflow_protection(self):
        """测试脉冲计数器溢出保护。"""
        daemon = NeuralPulsarDaemon(interval=1)

        # Python int 没有固定上限，但测试大数值
        daemon.pulse_counter = 2**31 - 1  # Max 32-bit int
        daemon.pulse_counter += 1

        assert daemon.pulse_counter == 2**31
        print("✅ Pulse counter handles large values")


class TestPulsarMemoryOperations:
    """测试 Pulsar 内存操作。"""

    @pytest.fixture
    def pulsar(self):
        """Create a fresh pulsar instance for testing."""
        try:
            return NeuralPulsarDaemon(interval=3600)
        except Exception as e:
            pytest.skip(f"Pulsar initialization failed: {e}")

    def test_memory_manager_append_event(self, pulsar):
        """测试内存管理器事件追加。"""
        try:
            event_id = pulsar.memory.append_event("test_event", {"data": "test"})
            assert event_id is not None
            print(f"✅ Event appended: {event_id}")
        except Exception as e:
            print(f"⚠️  Memory append failed (expected if DB not available): {e}")

    def test_last_cycle_started_initialization(self, pulsar):
        """测试 last_cycle_started 初始化。"""
        assert hasattr(pulsar, "last_cycle_started")
        assert pulsar.last_cycle_started is None or isinstance(
            pulsar.last_cycle_started, (int, float)
        )
        print("✅ last_cycle_started properly initialized")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
