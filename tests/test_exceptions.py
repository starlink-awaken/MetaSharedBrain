"""
单元测试：自定义异常系统
测试 SharedBrain 异常层次结构和错误上下文保留
"""

import sys
from pathlib import Path

import pytest

# Add system path
sys.path.insert(0, str(Path(__file__).parent.parent / "08-infrastructure/02-systems/core"))

try:
    from exceptions import (
        ConfigurationError,
        GovernanceViolation,
        ModuleLoadError,
        PulseError,
        ResourceExhaustedError,
        SharedBrainError,
        StateCorruptionError,
    )
except ImportError:
    pytest.skip("Exceptions module not available", allow_module_level=True)


class TestSharedBrainError:
    """测试基础异常类 SharedBrainError。"""

    def test_base_exception_creation(self):
        """测试创建基础异常。"""
        error = SharedBrainError("Test error message")
        assert str(error) == "Test error message"
        assert isinstance(error, Exception)

    def test_base_exception_inheritance(self):
        """测试所有自定义异常继承自 SharedBrainError。"""
        errors = [
            ModuleLoadError("test", "TestClass", Exception("Test")),
            ConfigurationError("test.yaml", "invalid_key"),
            GovernanceViolation("Rule-R", "RC1", "test"),
            StateCorruptionError("test.db", "data_loss"),
            ResourceExhaustedError("memory", 1024, 2048),
            PulseError("P1", "cycle-001", Exception("Test")),
        ]
        for error in errors:
            assert isinstance(error, SharedBrainError)
            assert isinstance(error, Exception)


class TestModuleLoadError:
    """测试 ModuleLoadError 异常。"""

    def test_module_load_error_attributes(self):
        """测试 ModuleLoadError 保留所有上下文属性。"""
        original = ImportError("No module named 'test'")
        error = ModuleLoadError("test_module", "TestClass", original)

        assert error.module_name == "test_module"
        assert error.symbol == "TestClass"
        assert error.original_error is original
        assert "test_module" in str(error)
        assert "TestClass" in str(error)

    def test_module_load_error_message_format(self):
        """测试 ModuleLoadError 错误消息格式。"""
        error = ModuleLoadError("my_module", "MyClass", Exception("Test"))
        message = str(error)

        assert "Failed to load symbol" in message
        assert "MyClass" in message
        assert "my_module" in message

    def test_module_load_error_with_none_symbol(self):
        """测试 symbol 为 None 的情况。"""
        error = ModuleLoadError("test_module", None, Exception("Test"))
        assert error.symbol is None
        assert "test_module" in str(error)


class TestConfigurationError:
    """测试 ConfigurationError 异常。"""

    def test_configuration_error_attributes(self):
        """测试 ConfigurationError 属性。"""
        error = ConfigurationError("config.yaml", "database.host")

        assert error.config_file == "config.yaml"
        assert error.key == "database.host"
        assert "config.yaml" in str(error)
        assert "database.host" in str(error)

    def test_configuration_error_with_none_key(self):
        """测试 key 为 None 的情况。"""
        error = ConfigurationError("config.yaml", None)
        assert error.key is None
        assert "config.yaml" in str(error)


class TestGovernanceViolation:
    """测试 GovernanceViolation 异常。"""

    def test_governance_violation_attributes(self):
        """测试 GovernanceViolation 属性。"""
        error = GovernanceViolation("Rule-R", "RC3", "High context load detected")

        assert error.rule == "Rule-R"
        assert error.code == "RC3"
        assert error.reason == "High context load detected"
        assert "Rule-R" in str(error)
        assert "RC3" in str(error)

    def test_governance_violation_different_rules(self):
        """测试不同的治理规则。"""
        rules = [
            ("Rule-R", "RC1", "test"),
            ("Rule-T", "TC2", "test"),
            ("Rule-I", "IC1", "test"),
        ]
        for rule, code, reason in rules:
            error = GovernanceViolation(rule, code, reason)
            assert error.rule == rule
            assert error.code == code


class TestStateCorruptionError:
    """测试 StateCorruptionError 异常。"""

    def test_state_corruption_error_attributes(self):
        """测试 StateCorruptionError 属性。"""
        error = StateCorruptionError("event_log.db", "Missing primary key")

        assert error.state_file == "event_log.db"
        assert error.corruption_type == "Missing primary key"
        assert "event_log.db" in str(error)
        assert "Missing primary key" in str(error)

    def test_state_corruption_error_types(self):
        """测试不同的状态损坏类型。"""
        corruption_types = [
            "data_loss",
            "checksum_mismatch",
            "invalid_format",
            "missing_required_field",
        ]
        for corruption_type in corruption_types:
            error = StateCorruptionError("test.db", corruption_type)
            assert error.corruption_type == corruption_type


class TestResourceExhaustedError:
    """测试 ResourceExhaustedError 异常。"""

    def test_resource_exhausted_error_attributes(self):
        """测试 ResourceExhaustedError 属性。"""
        error = ResourceExhaustedError("memory", 1024, 2048)

        assert error.resource_type == "memory"
        assert error.current_usage == 1024
        assert error.limit == 2048
        assert "memory" in str(error)
        assert "1024" in str(error)
        assert "2048" in str(error)

    def test_resource_exhausted_different_resources(self):
        """测试不同的资源类型。"""
        resources = [
            ("memory", 1000, 2000),
            ("disk", 5000, 10000),
            ("cpu", 95, 100),
            ("connections", 100, 150),
        ]
        for resource_type, usage, limit in resources:
            error = ResourceExhaustedError(resource_type, usage, limit)
            assert error.resource_type == resource_type
            assert error.current_usage == usage
            assert error.limit == limit


class TestPulseError:
    """测试 PulseError 异常。"""

    def test_pulse_error_attributes(self):
        """测试 PulseError 属性。"""
        original = Exception("Database connection lost")
        error = PulseError("P3", "cycle-12345", original)

        assert error.phase == "P3"
        assert error.cycle_id == "cycle-12345"
        assert error.original_error is original
        assert "P3" in str(error)
        assert "cycle-12345" in str(error)

    def test_pulse_error_all_phases(self):
        """测试所有脉冲阶段。"""
        phases = ["P1", "P2", "P3", "P4", "P5"]
        for phase in phases:
            error = PulseError(phase, "test-cycle", Exception("Test"))
            assert error.phase == phase
            assert phase in str(error)

    def test_pulse_error_with_none_cycle_id(self):
        """测试 cycle_id 为 None 的情况。"""
        error = PulseError("P1", None, Exception("Test"))
        assert error.cycle_id is None
        assert "P1" in str(error)


class TestExceptionCatching:
    """测试异常捕获行为。"""

    def test_catch_specific_exception(self):
        """测试捕获特定异常。"""
        with pytest.raises(ModuleLoadError) as exc_info:
            raise ModuleLoadError("test", "Test", Exception("Test"))

        assert exc_info.value.module_name == "test"

    def test_catch_as_shared_brain_error(self):
        """测试作为 SharedBrainError 捕获。"""
        with pytest.raises(SharedBrainError):
            raise ConfigurationError("test.yaml", "test_key")

    def test_catch_as_generic_exception(self):
        """测试作为通用 Exception 捕获。"""
        with pytest.raises(Exception):  # noqa: B017
            raise GovernanceViolation("Rule-R", "RC1", "Test")

    def test_exception_hierarchy_order(self):
        """测试异常层次结构顺序。"""
        error = ModuleLoadError("test", "Test", Exception("Test"))

        # 应该能被更具体的异常捕获
        assert isinstance(error, ModuleLoadError)
        # 也能被基类捕获
        assert isinstance(error, SharedBrainError)
        # 最终能被 Exception 捕获
        assert isinstance(error, Exception)


class TestExceptionReraising:
    """测试异常重新抛出场景。"""

    def test_reraise_with_context(self):
        """测试带上下文重新抛出异常。"""
        try:
            try:
                raise ImportError("Module not found")
            except ImportError as e:
                raise ModuleLoadError("test_module", "TestClass", e) from e
        except ModuleLoadError as error:
            assert error.original_error is not None
            assert isinstance(error.original_error, ImportError)
            assert error.__cause__ is not None

    def test_error_chain_preservation(self):
        """测试错误链保留。"""
        try:
            raise ValueError("Invalid value")
        except ValueError as e:
            error = ConfigurationError("config.yaml", "test_key")
            error.__cause__ = e
            assert error.__cause__ is e
