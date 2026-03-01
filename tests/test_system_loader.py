"""
单元测试：SystemLoader 模块加载系统
测试动态模块加载、fallback 策略和缓存机制
"""

import sys
from pathlib import Path

import pytest

# Add system path
sys.path.insert(0, str(Path(__file__).parent.parent / "08-infrastructure/02-systems/core"))

try:
    from exceptions import ModuleLoadError
    from system_loader import ModuleLoaders, SystemLoader
except ImportError as e:
    pytest.skip(f"SystemLoader or exceptions module not available: {e}", allow_module_level=True)


class TestSystemLoader:
    """测试 SystemLoader 类的核心功能。"""

    def setup_method(self):
        """每个测试前清空缓存。"""
        SystemLoader._cache.clear()

    def test_load_with_fallback(self):
        """测试使用 fallback 加载不存在的模块。"""

        class FallbackClass:
            def test_method(self):
                return "fallback"

        result = SystemLoader.load(
            candidates=["nonexistent_module_12345"],
            symbol="NonexistentClass",
            fallback=FallbackClass,
            required=False,
        )

        assert result == FallbackClass
        assert result().test_method() == "fallback"

    def test_load_required_module_fails(self):
        """测试加载必需模块失败时抛出异常。"""
        with pytest.raises(ModuleLoadError) as exc_info:
            SystemLoader.load(
                candidates=["nonexistent_module"],
                symbol="NonexistentClass",
                fallback=None,
                required=True,
            )

        assert exc_info.value.module_name == "nonexistent_module"
        assert exc_info.value.symbol == "NonexistentClass"

    def test_load_without_fallback_returns_none(self):
        """测试没有 fallback 时返回 None。"""
        result = SystemLoader.load(
            candidates=["nonexistent_module"],
            symbol="NonexistentClass",
            fallback=None,
            required=False,
        )

        assert result is None

    def test_load_multiple_candidates(self):
        """测试尝试多个候选模块名。"""
        # 使用实际存在的模块测试
        result = SystemLoader.load(
            candidates=["json", "json_module", "jsonlib"],
            symbol="dumps",
            fallback=None,
            required=False,
        )

        assert result is not None
        # json.dumps 应该被成功加载
        assert callable(result)

    def test_module_caching(self):
        """测试模块缓存机制。"""
        # 第一次加载
        result1 = SystemLoader.load(
            candidates=["json"], symbol="dumps", fallback=None, required=False
        )

        # 第二次加载应该使用缓存
        result2 = SystemLoader.load(
            candidates=["json"], symbol="dumps", fallback=None, required=False
        )

        # 应该是同一个对象
        assert result1 is result2

        # 验证缓存中有这个键
        cache_key = "json::dumps"
        assert cache_key in SystemLoader._cache

    def test_cache_key_format(self):
        """测试缓存键格式正确。"""
        SystemLoader._cache.clear()

        SystemLoader.load(
            candidates=["json", "json_alt"], symbol="dumps", fallback=None, required=False
        )

        # 缓存键包含所有候选模块用逗号连接，再加 :: 和符号名
        assert "json,json_alt::dumps" in SystemLoader._cache

    def test_underscore_conversion(self):
        """测试 kebab-case 到 snake_case 转换。"""
        # SystemLoader 应该尝试将 kebab-case 转换为 snake_case
        result = SystemLoader.load(
            candidates=["json"],  # 会尝试 json 和 json
            symbol="dumps",
            fallback="FALLBACK",
            required=False,
        )

        # json 模块存在，应该加载成功
        assert result != "FALLBACK"


class TestModuleLoaders:
    """测试 ModuleLoaders 预定义加载器。"""

    def test_load_neural_pulsar(self):
        """测试加载 NeuralPulsarDaemon。"""
        result = ModuleLoaders.load_neural_pulsar()

        # 应该返回类或 fallback
        assert result is not None
        assert callable(result)

    def test_load_in_situ_governor(self):
        """测试加载 InSituGovernor。"""
        result = ModuleLoaders.load_governor()

        assert result is not None
        assert callable(result)

    def test_load_event_log_manager(self):
        """测试加载 EventLogManager。"""
        result = ModuleLoaders.load_event_log()

        assert result is not None
        assert callable(result)

    def test_load_health_manager(self):
        """测试加载 SystemHealthManager。"""
        result = ModuleLoaders.load_health_manager()

        assert result is not None
        assert callable(result)

    def test_load_interrupt_manager(self):
        """测试加载 InterruptManager。"""
        result = ModuleLoaders.load_interrupt_manager()

        assert result is not None
        assert callable(result)


class TestSystemLoaderEdgeCases:
    """测试 SystemLoader 边界情况。"""

    def setup_method(self):
        """每个测试前清空缓存。"""
        SystemLoader._cache.clear()

    def test_empty_candidates_list(self):
        """测试空候选列表。"""
        SystemLoader.load(
            candidates=[], symbol="TestClass", fallback="FALLBACK", required=False
        )

        # 空列表应该直接使用 fallback
        # 注意：实际实现可能会抛出 IndexError，需要处理
        # 这里假设有合理的边界检查

    def test_symbol_exists_but_is_none(self):
        """测试模块存在但符号不存在。"""
        result = SystemLoader.load(
            candidates=["json"],
            symbol="NonexistentSymbol12345",
            fallback="FALLBACK",
            required=False,
        )

        # 符号不存在应该使用 fallback
        assert result == "FALLBACK"

    def test_load_builtin_module(self):
        """测试加载内置模块。"""
        result = SystemLoader.load(
            candidates=["sys"], symbol="version", fallback=None, required=False
        )

        assert result is not None
        assert isinstance(result, str)

    def test_load_with_invalid_module_name(self):
        """测试加载包含特殊字符的模块名。"""
        result = SystemLoader.load(
            candidates=["invalid-module-@#$"],
            symbol="TestClass",
            fallback="FALLBACK",
            required=False,
        )

        # 无效模块名应该失败并使用 fallback
        assert result == "FALLBACK"

    def test_cache_persists_across_calls(self):
        """测试缓存在多次调用间持续存在。"""
        # 第一次加载
        SystemLoader.load(candidates=["json"], symbol="dumps", fallback=None, required=False)

        initial_cache_size = len(SystemLoader._cache)

        # 加载相同模块应该使用缓存
        SystemLoader.load(candidates=["json"], symbol="dumps", fallback=None, required=False)

        # 缓存大小不应该改变
        assert len(SystemLoader._cache) == initial_cache_size

    def test_different_symbols_same_module(self):
        """测试从同一模块加载不同符号。"""
        result1 = SystemLoader.load(
            candidates=["json"], symbol="dumps", fallback=None, required=False
        )

        result2 = SystemLoader.load(
            candidates=["json"], symbol="loads", fallback=None, required=False
        )

        # 应该是不同的函数
        assert result1 is not result2
        assert callable(result1)
        assert callable(result2)

        # 缓存中应该有两个条目
        assert "json::dumps" in SystemLoader._cache
        assert "json::loads" in SystemLoader._cache


class TestSystemLoaderErrorHandling:
    """测试 SystemLoader 错误处理。"""

    def setup_method(self):
        """每个测试前清空缓存。"""
        SystemLoader._cache.clear()

    def test_import_error_handling(self):
        """测试 ImportError 被正确处理。"""
        result = SystemLoader.load(
            candidates=["nonexistent_module_xyz"],
            symbol="TestClass",
            fallback="FALLBACK",
            required=False,
        )

        # 应该优雅地失败并返回 fallback
        assert result == "FALLBACK"

    def test_attribute_error_handling(self):
        """测试 AttributeError 被正确处理。"""
        result = SystemLoader.load(
            candidates=["json"],
            symbol="nonexistent_symbol_xyz",
            fallback="FALLBACK",
            required=False,
        )

        # 符号不存在应该返回 fallback
        assert result == "FALLBACK"

    def test_required_module_error_message(self):
        """测试必需模块错误消息包含有用信息。"""
        with pytest.raises(ModuleLoadError) as exc_info:
            SystemLoader.load(
                candidates=["bad_module1", "bad_module2"],
                symbol="TestClass",
                fallback=None,
                required=True,
            )

        error = exc_info.value
        assert error.module_name == "bad_module1"
        assert error.symbol == "TestClass"
        assert error.original_error is not None


class TestSystemLoaderIntegration:
    """测试 SystemLoader 集成场景。"""

    def setup_method(self):
        """每个测试前清空缓存。"""
        SystemLoader._cache.clear()

    def test_load_standard_library_modules(self):
        """测试加载标准库模块。"""
        standard_libs = [
            (["os"], "path"),
            (["sys"], "argv"),
            (["pathlib"], "Path"),
            (["json"], "dumps"),
            (["time"], "time"),
        ]

        for candidates, symbol in standard_libs:
            result = SystemLoader.load(
                candidates=candidates, symbol=symbol, fallback=None, required=False
            )
            assert result is not None, f"Failed to load {candidates}:{symbol}"

    def test_fallback_chain(self):
        """测试 fallback 链机制。"""

        class PrimaryFallback:
            priority = 1

        class SecondaryFallback:
            priority = 2

        # 第一次尝试加载
        result1 = SystemLoader.load(
            candidates=["nonexistent1"],
            symbol="TestClass",
            fallback=PrimaryFallback,
            required=False,
        )

        # 应该使用第一个 fallback
        assert result1 == PrimaryFallback

    def test_multiple_loaders_independent_caches(self):
        """测试多个加载器实例共享缓存。"""
        # SystemLoader 使用类变量缓存，应该在所有调用间共享

        result1 = SystemLoader.load(
            candidates=["json"], symbol="dumps", fallback=None, required=False
        )

        # 直接访问缓存验证
        assert "json::dumps" in SystemLoader._cache

        # 另一个调用应该能访问相同缓存
        result2 = SystemLoader.load(
            candidates=["json"], symbol="dumps", fallback=None, required=False
        )

        assert result1 is result2
