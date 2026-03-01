"""
单元测试：配置管理系统
测试 ConfigManager 的配置加载、访问和验证功能
"""

import os
import sys
from pathlib import Path

import pytest
import yaml

# Add system path
sys.path.insert(0, str(Path(__file__).parent.parent / "08-infrastructure/02-systems/config"))
sys.path.insert(0, str(Path(__file__).parent.parent / "08-infrastructure/02-systems/core"))

try:
    from config_manager import ConfigManager, get_config, reset_config
    from exceptions import ConfigurationError
except ImportError as e:
    pytest.skip(f"Config or exceptions module not available: {e}", allow_module_level=True)


class TestConfigManager:
    """测试 ConfigManager 基础功能。"""

    @pytest.fixture
    def sample_config_file(self, tmp_path):
        """创建测试用配置文件。"""
        config = {
            "pulsar": {
                "interval": 300,
                "timeout": 60,
                "paths": {
                    "event_db": "07-memory/02-state/event_log.db",
                    "matrix_data": "08-infrastructure/matrix.json"
                }
            },
            "governor": {
                "max_degradation_level": 3,
                "context_load_threshold": 0.8
            },
            "logging": {
                "level": "INFO",
                "file": {
                    "path": "logs/system.log"
                }
            }
        }

        config_file = tmp_path / "test_config.yaml"
        with open(config_file, 'w') as f:
            yaml.dump(config, f)

        return config_file

    def test_config_manager_initialization(self, sample_config_file, tmp_path):
        """测试配置管理器初始化。"""
        config = ConfigManager(config_file=str(sample_config_file), root_dir=tmp_path)

        assert config is not None
        assert config.config_file == sample_config_file
        assert config.root_dir == tmp_path

    def test_get_simple_value(self, sample_config_file, tmp_path):
        """测试获取简单配置值。"""
        config = ConfigManager(config_file=str(sample_config_file), root_dir=tmp_path)

        interval = config.get('pulsar.interval')
        assert interval == 300

    def test_get_nested_value(self, sample_config_file, tmp_path):
        """测试获取嵌套配置值。"""
        config = ConfigManager(config_file=str(sample_config_file), root_dir=tmp_path)

        threshold = config.get('governor.context_load_threshold')
        assert threshold == 0.8

    def test_get_deep_nested_value(self, sample_config_file, tmp_path):
        """测试获取深层嵌套配置值。"""
        config = ConfigManager(config_file=str(sample_config_file), root_dir=tmp_path)

        log_path = config.get('logging.file.path')
        assert log_path == "logs/system.log"

    def test_get_with_default(self, sample_config_file, tmp_path):
        """测试使用默认值。"""
        config = ConfigManager(config_file=str(sample_config_file), root_dir=tmp_path)

        nonexistent = config.get('nonexistent.key', default='fallback')
        assert nonexistent == 'fallback'

    def test_get_nonexistent_returns_default(self, sample_config_file, tmp_path):
        """测试不存在的键返回默认值。"""
        config = ConfigManager(config_file=str(sample_config_file), root_dir=tmp_path)

        result = config.get('does.not.exist', default=None)
        assert result is None

    def test_get_section(self, sample_config_file, tmp_path):
        """测试获取整个配置段。"""
        config = ConfigManager(config_file=str(sample_config_file), root_dir=tmp_path)

        pulsar_section = config.get_section('pulsar')
        assert isinstance(pulsar_section, dict)
        assert 'interval' in pulsar_section
        assert 'timeout' in pulsar_section
        assert pulsar_section['interval'] == 300


class TestConfigManagerEnvironmentOverride:
    """测试环境变量覆盖。"""

    @pytest.fixture
    def sample_config_file(self, tmp_path):
        """创建测试用配置文件。"""
        config = {
            "pulsar": {
                "interval": 300
            }
        }

        config_file = tmp_path / "test_config.yaml"
        with open(config_file, 'w') as f:
            yaml.dump(config, f)

        return config_file

    def test_environment_override(self, sample_config_file, tmp_path):
        """测试环境变量覆盖配置。"""
        os.environ['SHAREDBRAIN_PULSAR_INTERVAL'] = '600'

        config = ConfigManager(config_file=str(sample_config_file), root_dir=tmp_path)
        interval = config.get('pulsar.interval')

        assert interval == 600

        # 清理环境变量
        del os.environ['SHAREDBRAIN_PULSAR_INTERVAL']

    def test_environment_override_bool(self, sample_config_file, tmp_path):
        """测试环境变量布尔值解析。"""
        config = {
            "development": {
                "debug_mode": False
            }
        }

        config_file = tmp_path / "test_bool_config.yaml"
        with open(config_file, 'w') as f:
            yaml.dump(config, f)

        os.environ['SHAREDBRAIN_DEVELOPMENT_DEBUG_MODE'] = 'true'

        config = ConfigManager(config_file=str(config_file), root_dir=tmp_path)
        debug_mode = config.get('development.debug_mode')

        assert debug_mode is True

        del os.environ['SHAREDBRAIN_DEVELOPMENT_DEBUG_MODE']


class TestConfigManagerPathHandling:
    """测试路径处理功能。"""

    @pytest.fixture
    def sample_config_file(self, tmp_path):
        """创建测试用配置文件。"""
        config = {
            "paths": {
                "relative": "data/events.db",
                "absolute": "/tmp/test.db"
            }
        }

        config_file = tmp_path / "test_config.yaml"
        with open(config_file, 'w') as f:
            yaml.dump(config, f)

        return config_file

    def test_get_relative_path(self, sample_config_file, tmp_path):
        """测试获取并解析相对路径。"""
        config = ConfigManager(config_file=str(sample_config_file), root_dir=tmp_path)

        path = config.get_path('paths.relative')

        assert isinstance(path, Path)
        assert path.is_absolute()
        assert str(tmp_path) in str(path)
        assert "data/events.db" in str(path)

    def test_get_absolute_path(self, sample_config_file, tmp_path):
        """测试获取绝对路径保持不变。"""
        config = ConfigManager(config_file=str(sample_config_file), root_dir=tmp_path)

        path = config.get_path('paths.absolute')

        assert isinstance(path, Path)
        assert path.resolve() == Path("/tmp/test.db").resolve()


class TestConfigManagerValidation:
    """测试配置验证功能。"""

    @pytest.fixture
    def sample_config_file(self, tmp_path):
        """创建测试用配置文件。"""
        config = {
            "required_key_1": "value1",
            "required_key_2": "value2"
        }

        config_file = tmp_path / "test_config.yaml"
        with open(config_file, 'w') as f:
            yaml.dump(config, f)

        return config_file

    def test_validate_required_keys_success(self, sample_config_file, tmp_path):
        """测试验证必需键成功。"""
        config = ConfigManager(config_file=str(sample_config_file), root_dir=tmp_path)

        # 不应该抛出异常
        config.validate_required_keys(['required_key_1', 'required_key_2'])

    def test_validate_required_keys_failure(self, sample_config_file, tmp_path):
        """测试验证必需键失败。"""
        config = ConfigManager(config_file=str(sample_config_file), root_dir=tmp_path)

        with pytest.raises(ConfigurationError) as exc_info:
            config.validate_required_keys([
                'required_key_1',
                'required_key_2',
                'missing_key'
            ])

        assert 'missing_key' in str(exc_info.value)


class TestConfigManagerEdgeCases:
    """测试边界情况。"""

    def test_missing_config_file(self, tmp_path):
        """测试配置文件不存在。"""
        with pytest.raises(ConfigurationError):
            ConfigManager(
                config_file=str(tmp_path / "nonexistent.yaml"),
                root_dir=tmp_path
            )

    def test_invalid_yaml(self, tmp_path):
        """测试无效的 YAML 格式。"""
        config_file = tmp_path / "invalid.yaml"
        with open(config_file, 'w') as f:
            f.write("invalid: yaml: content:\n  - broken")

        with pytest.raises(ConfigurationError):
            ConfigManager(config_file=str(config_file), root_dir=tmp_path)

    def test_empty_config_file(self, tmp_path):
        """测试空配置文件。"""
        config_file = tmp_path / "empty.yaml"
        config_file.touch()

        config = ConfigManager(config_file=str(config_file), root_dir=tmp_path)

        # 空文件应该加载为空字典
        result = config.get('any.key', default='default')
        assert result == 'default'


class TestGlobalConfigSingleton:
    """测试全局配置单例。"""

    def test_get_config_singleton(self):
        """测试全局配置单例。"""
        reset_config()

        config1 = get_config()
        config2 = get_config()

        # 应该是同一个实例
        assert config1 is config2

    def test_reset_config(self):
        """测试重置全局配置。"""
        config1 = get_config()
        reset_config()
        config2 = get_config()

        # 重置后应该是新实例
        assert config1 is not config2


class TestConfigManagerReload:
    """测试配置重新加载。"""

    def test_reload_config(self, tmp_path):
        """测试重新加载配置。"""
        config_file = tmp_path / "reload_test.yaml"

        # 初始配置
        initial_config = {"key": "value1"}
        with open(config_file, 'w') as f:
            yaml.dump(initial_config, f)

        config = ConfigManager(config_file=str(config_file), root_dir=tmp_path)
        assert config.get('key') == 'value1'

        # 修改配置文件
        updated_config = {"key": "value2"}
        with open(config_file, 'w') as f:
            yaml.dump(updated_config, f)

        # 重新加载
        config.reload()
        assert config.get('key') == 'value2'


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
