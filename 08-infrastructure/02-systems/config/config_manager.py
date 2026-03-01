"""
🔧 配置管理器 - 统一配置加载和访问

集中管理 SharedBrain 系统配置，支持 YAML 配置文件和环境变量覆盖。

Features:
    - YAML 配置文件加载与自动发现
    - 嵌套配置访问（点号表示法）
    - 环境变量覆盖（SHAREDBRAIN_ 前缀）
    - 配置验证和默认值
    - 路径自动解析（相对→绝对）
    - 全局单例模式
    - 配置重加载支持

Typical Usage:
    # 方式 1: 使用全局单例（推荐）
    >>> from config_manager import get_config
    >>> config = get_config()
    >>> interval = config.get('pulsar.interval', default=300)
    >>> db_path = config.get_path('pulsar.paths.event_db')

    # 方式 2: 创建新实例
    >>> from config_manager import ConfigManager
    >>> config = ConfigManager('/path/to/config.yaml')
    >>> pulsar_config = config.get_section('pulsar')

    # 方式 3: 环境变量覆盖
    >>> export SHAREDBRAIN_PULSAR_INTERVAL=600
    >>> interval = config.get('pulsar.interval')  # 返回 600

Configuration Priority (从高到低):
    1. 环境变量（SHAREDBRAIN_* 前缀）
    2. YAML 配置文件
    3. 方法参数中的默认值

Authority: 04-governance/03-standards/configuration-management.md
Documentation: CONFIGURATION.md
"""

import logging
import os
from pathlib import Path
from typing import Any

import yaml
from exceptions import ConfigurationError

logger = logging.getLogger(__name__)


class ConfigManager:
    """配置管理器，提供统一的配置访问接口。

    该类负责加载、解析和访问 SharedBrain 系统配置。支持：
    - YAML 格式配置文件
    - 环境变量覆盖
    - 嵌套配置访问（点号表示法）
    - 路径自动解析
    - 配置验证

    Attributes:
        config_file (Path): 配置文件路径
        root_dir (Path): SharedBrain 根目录
        _config (Dict): 加载的配置字典

    Example:
        >>> config = ConfigManager()
        >>> # 获取简单值
        >>> interval = config.get('pulsar.interval', default=300)
        >>> # 获取路径值（自动解析为绝对路径）
        >>> path = config.get_path('pulsar.paths.event_db')
        >>> # 获取整个配置段
        >>> pulsar = config.get_section('pulsar')
        >>> # 验证必需配置
        >>> config.validate_required_keys(['pulsar.interval', 'logging.level'])
    """

    def __init__(self, config_file: str | None = None, root_dir: Path | None = None):
        """初始化配置管理器。

        Args:
            config_file: 配置文件路径，默认使用系统配置
            root_dir: SharedBrain 根目录，默认自动检测
        """
        self.root_dir = root_dir or self._detect_root_dir()

        if config_file is None:
            config_file = str(
                self.root_dir / "08-infrastructure/02-systems/config/system-config.yaml"
            )

        self.config_file = Path(config_file)
        self._config: dict[str, Any] = {}

        # 缓存配置 (LRU)
        self._cache: dict[str, Any] = {}
        self._max_cache_size = 256  # 缓存最多 256 个键
        self._cache_hits = 0
        self._cache_misses = 0

        self._load_config()

    def _detect_root_dir(self) -> Path:
        """自动检测 SharedBrain 根目录。

        自动检测逻辑：
            1. 从当前文件位置开始向上查找
            2. 查找包含 SOUL.md 标记文件的目录
            3. 若未找到，返回当前工作目录

        Returns:
            Path: SharedBrain 根目录路径

        Note:
            此方法在 ConfigManager 初始化时自动调用，无需手动调用。
            通过查找 SOUL.md 标记文件来识别 SharedBrain 根目录。
        """
        # 尝试从当前文件位置推断
        current = Path(__file__).resolve()

        # 向上查找包含 SOUL.md 的目录
        for parent in [current.parent] + list(current.parents):
            if (parent / "SOUL.md").exists():
                return parent

        # 后备方案：使用当前工作目录
        return Path.cwd()

    def _load_config(self) -> None:
        """加载配置文件。

        从 YAML 文件读取配置并解析。在初始化和 reload() 时调用。

        Raises:
            ConfigurationError: 配置文件不存在、格式错误或读取失败时

        Side Effects:
            - 更新 self._config
            - 记录加载日志（INFO 级别）
            - 记录配置键列表（DEBUG 级别）

        Note:
            此为私有方法，由类内部调用。通常不需要直接调用。
            若要重新加载配置，使用 reload() 公共方法。
        """
        if not self.config_file.exists():
            raise ConfigurationError(
                str(self.config_file),
                None
            )

        try:
            with open(self.config_file, encoding='utf-8') as f:
                self._config = yaml.safe_load(f) or {}

            logger.info(f"Configuration loaded from {self.config_file}")
            logger.debug(f"Configuration keys: {list(self._config.keys())}")

        except yaml.YAMLError as e:
            raise ConfigurationError(
                str(self.config_file),
                f"YAML parse error: {e}"
            ) from e
        except Exception as e:
            raise ConfigurationError(
                str(self.config_file),
                f"Failed to load config: {e}"
            ) from e

    def get(self, key: str, default: Any = None) -> Any:
        """获取配置值，支持点号表示法访问嵌套配置。

        优先级顺序（从高到低）：
            1. 环境变量 (SHAREDBRAIN_<KEY_PATH_UPPERCASE>)
            2. YAML 配置文件
            3. 方法参数中的默认值

        Args:
            key (str): 配置键，使用点号分隔嵌套层级。
                例如: 'pulsar.interval' 访问 config['pulsar']['interval']
            default (Any): 默认值，配置不存在时返回。默认为 None

        Returns:
            Any: 配置值或默认值。
                类型会根据配置文件和环境变量自动转换（int, float, bool, str）

        Raises:
            None: 始终返回值，不抛异常（使用默认值作为后备）

        Example:
            # 获取整数配置
            >>> interval = config.get('pulsar.interval')
            300

            # 获取布尔配置
            >>> enabled = config.get('governor.backup.enabled', default=True)
            True

            # 使用默认值
            >>> custom = config.get('custom.setting', default='fallback')
            'fallback'

            # 环境变量覆盖
            >>> os.environ['SHAREDBRAIN_PULSAR_INTERVAL'] = '600'
            >>> interval = config.get('pulsar.interval')
            600

        Note:
            环境变量命名规则：
            - 将 key 转换为大写
            - 将点号 (.) 替换为下划线 (_)
            - 前缀 SHAREDBRAIN_

            例如: 'pulsar.interval' → 'SHAREDBRAIN_PULSAR_INTERVAL'
        """
        # 检查缓存 (只缓存不带环境变量覆盖的值)
        cache_key = key
        env_key = f"SHAREDBRAIN_{key.replace('.', '_').upper()}"
        env_value = os.environ.get(env_key)

        # 如果有环境变量覆盖，跳过缓存（因为它可能随时改变）
        if env_value is None and cache_key in self._cache:
            self._cache_hits += 1
            logger.debug(f"Cache hit for key '{key}'")
            return self._cache[cache_key]

        if env_value is not None:
            logger.debug(f"Using environment override: {env_key}={env_value}")
            return self._parse_env_value(env_value)

        # 记缓存未命中
        self._cache_misses += 1

        # 从配置字典中获取
        value = self._get_nested(self._config, key.split('.'))

        if value is None:
            logger.debug(f"Configuration key '{key}' not found, using default: {default}")
            # 不缓存 None（缺失的值不缓存）
            return default

        # 添加到缓存
        self._add_to_cache(cache_key, value)

        return value

    def _get_nested(self, config: dict, keys: list) -> Any:
        """递归获取嵌套配置值。

        该辅助方法实现嵌套字典访问，支持任意深度的键路径。

        Args:
            config (Dict): 要访问的配置字典（或其子级）
            keys (list): 键路径列表，例如 ['pulsar', 'timeout']

        Returns:
            Any: 找到的值，或 None 如果键路径不存在

        Example:
            # 内部使用示例
            >>> config_dict = {'pulsar': {'interval': 300, 'timeout': 60}}
            >>> self._get_nested(config_dict, ['pulsar', 'interval'])
            300
            >>> self._get_nested(config_dict, ['pulsar', 'missing'])
            None

        Note:
            此为私有方法，由 get() 方法调用。不应直接使用。
        """
        if not keys:
            return config

        key = keys[0]
        if not isinstance(config, dict) or key not in config:
            return None

        if len(keys) == 1:
            return config[key]

        return self._get_nested(config[key], keys[1:])

    def _add_to_cache(self, key: str, value: Any) -> None:
        """添加值到 LRU 缓存。

        如果缓存满了，会移除最早添加的项。

        Args:
            key: 缓存键
            value: 缓存值

        Note:
            此方法自动管理缓存大小。
        """
        self._cache[key] = value

        # 简单的 LRU: 如果缓存超过限制，清空一半
        if len(self._cache) > self._max_cache_size:
            # 保留新的一半
            items = list(self._cache.items())
            keep_count = self._max_cache_size // 2
            self._cache = dict(items[-keep_count:])
            logger.debug(f"Cache size exceeded {self._max_cache_size}, cleaned up")

    def get_cache_stats(self) -> dict[str, Any]:
        """获取缓存统计信息。

        Returns:
            Dict: 包含缓存统计信息的字典
                - hits: 缓存命中次数
                - misses: 缓存未命中次数
                - size: 当前缓存大小
                - hit_rate: 缓存命中率 (%)

        Example:
            >>> stats = config.get_cache_stats()
            >>> print(f"缓存命中率: {stats['hit_rate']:.1f}%")
        """
        total = self._cache_hits + self._cache_misses
        hit_rate = (self._cache_hits / total * 100) if total > 0 else 0

        return {
            'hits': self._cache_hits,
            'misses': self._cache_misses,
            'size': len(self._cache),
            'hit_rate': hit_rate
        }

    def clear_cache(self) -> None:
        """清除缓存。

        手动清除所有缓存的配置值。reload() 方法会自动调用此方法。

        Example:
            >>> config.clear_cache()
            >>> stats = config.get_cache_stats()
            >>> assert stats['size'] == 0
        """
        self._cache.clear()
        logger.debug("Configuration cache cleared")

    def _parse_env_value(self, value: str) -> Any:
        """解析环境变量值，尝试转换为适当类型。

        环境变量总是字符串，该方法尝试自动推断正确的类型。

        转换规则（按顺序尝试）：
            1. 布尔值: 'true', 'yes', '1' → True; 'false', 'no', '0' → False
            2. 整数: 匹配 int() 规则
            3. 浮点数: 匹配 float() 规则
            4. 字符串: 无法转换时返回原字符串

        Args:
            value (str): 来自环境变量的字符串值

        Returns:
            Any: 转换后的值（bool, int, float 或 str）

        Example:
            >>> self._parse_env_value('true')
            True
            >>> self._parse_env_value('300')
            300
            >>> self._parse_env_value('3.14')
            3.14
            >>> self._parse_env_value('hello')
            'hello'

        Note:
            此为私有方法，由 get() 方法调用。不应直接使用。
            所有比较都是不区分大小写的。
        """
        # 布尔值
        if value.lower() in ('true', 'yes', '1'):
            return True
        if value.lower() in ('false', 'no', '0'):
            return False

        # 整数
        try:
            return int(value)
        except ValueError:
            pass

        # 浮点数
        try:
            return float(value)
        except ValueError:
            pass

        # 字符串
        return value

    def get_path(self, key: str, default: str | None = None) -> Path:
        """获取路径配置并解析为绝对路径。

        该方法自动处理相对路径到绝对路径的转换，相对路径以 SharedBrain
        根目录为基准。

        Args:
            key (str): 配置键
            default (Optional[str]): 默认路径字符串。如果未提供且配置不存在，
                                     会抛出 ConfigurationError

        Returns:
            Path: 解析后的绝对路径对象（已调用 .resolve()）

        Raises:
            ConfigurationError: 配置键不存在且未提供默认值时

        Example:
            # 配置中的相对路径自动转换
            >>> path = config.get_path('pulsar.paths.event_db')
            PosixPath('/Users/xxx/SharedBrain/07-memory/02-state/event_log.db')

            # 使用默认值
            >>> custom_path = config.get_path(
            ...     'custom.db_path',
            ...     default='custom/db.sqlite'
            ... )
            PosixPath('/Users/xxx/SharedBrain/custom/db.sqlite')

            # 已是绝对路径时直接使用
            >>> abs_path = config.get_path('archive.absolute_path')
            PosixPath('/data/archive')

        Note:
            返回的路径已调用 .resolve() 处理，消除所有 . 和 .. 符号。
        """
        path_str = self.get(key, default)

        if path_str is None:
            raise ConfigurationError(
                str(self.config_file),
                f"Path configuration '{key}' is required but not found"
            )

        path = Path(path_str)

        # 如果是相对路径，相对于 root_dir 解析
        if not path.is_absolute():
            path = self.root_dir / path

        return path.resolve()

    def get_section(self, section: str) -> dict[str, Any]:
        """获取整个配置段。

        用于获取特定主题（如 'pulsar', 'governor'）的所有配置项。

        Args:
            section (str): 配置段名称。例如: 'pulsar', 'logging', 'performance'

        Returns:
            Dict[str, Any]: 配置段字典，若不存在返回空字典 {}

        Example:
            # 获取整个 pulsar 配置
            >>> pulsar_config = config.get_section('pulsar')
            {
                'interval': 300,
                'timeout': 60,
                'paths': {
                    'event_db': '07-memory/02-state/event_log.db',
                    'matrix_data': '06-context/20-projects/matrix.json'
                }
            }

            # 获取 logging 配置
            >>> logging_config = config.get_section('logging')
            {
                'level': 'INFO',
                'console': True,
                'file': '/var/log/sharedbrain.log'
            }

            # 获取不存在的配置段
            >>> empty = config.get_section('nonexistent')
            {}

        Note:
            此方法总是返回字典，不会抛异常。为 None 或非字典值时返回 {}。
        """
        section_config = self._config.get(section, {})

        if not isinstance(section_config, dict):
            logger.warning(f"Configuration section '{section}' is not a dict")
            return {}

        return section_config

    def reload(self) -> None:
        """重新加载配置文件。

        该方法会从磁盘重新读取配置文件。用于在运行时更新配置，
        或在配置文件被外部修改后同步本地状态。

        自动清除已缓存的配置值。

        Raises:
            ConfigurationError: 配置文件不存在或解析失败时

        Example:
            >>> config = get_config()
            >>> # 修改配置文件...
            >>> config.reload()  # 从磁盘重新加载
            >>> new_value = config.get('pulsar.interval')

        Note:
            - 此操作会覆盖内存中的当前配置
            - 环境变量已被设置，reload() 不会改变它们的优先级
            - 多线程环境下应谨慎使用
            - 自动清除缓存以确保返回最新数据
        """
        logger.info("Reloading configuration...")
        self._load_config()
        self.clear_cache()

    def validate_required_keys(self, required_keys: list) -> None:
        """验证必需的配置键是否存在。

        在应用启动时调用该方法，确保所有必需的配置项都已配置。
        如果缺少任何必需键，会抛出 ConfigurationError。

        Args:
            required_keys (list): 必需的配置键列表。可使用点号表示法。

        Raises:
            ConfigurationError: 缺少任何必需配置时，包含缺失键列表

        Example:
            # 验证必需配置
            >>> required = [
            ...     'pulsar.interval',
            ...     'pulsar.timeout',
            ...     'logging.level'
            ... ]
            >>> config.validate_required_keys(required)
            # 如果都存在，正常返回; 否则抛出 ConfigurationError

            # 在应用启动时使用
            >>> try:
            ...     config.validate_required_keys(['pulsar.interval', 'db.host'])
            ... except ConfigurationError as e:
            ...     logger.error(f"配置验证失败: {e}")
            ...     sys.exit(1)

        Note:
            - 即使配置值为 False 或 0，也认为存在
            - 只有配置不存在或为 None 时才视为缺失
            - 使用 .get() 检查，所以环境变量覆盖也会被考虑
        """
        missing_keys = []

        for key in required_keys:
            if self.get(key) is None:
                missing_keys.append(key)

        if missing_keys:
            raise ConfigurationError(
                str(self.config_file),
                f"Missing required configuration keys: {', '.join(missing_keys)}"
            )

    def get_all(self) -> dict[str, Any]:
        """获取所有配置（调试用）。

        返回加载的配置的完整副本。通常用于调试、日志输出或配置验证。

        Returns:
            Dict[str, Any]: 配置字典的完整副本

        Warning:
            此方法返回副本，修改该副本不会影响实际配置。
            若要修改配置，应修改配置文件并调用 reload()。

        Example:
            >>> all_config = config.get_all()
            >>> print(f"加载的配置段: {list(all_config.keys())}")
            加载的配置段: ['pulsar', 'governor', 'logging', 'memory', ...]
        """
        return self._config.copy()

    def __repr__(self) -> str:
        return f"ConfigManager(config_file={self.config_file})"


# 全局单例配置管理器
_global_config: ConfigManager | None = None


def get_config() -> ConfigManager:
    """获取全局配置管理器单例。

    这是访问 SharedBrain 配置的推荐方式。首次调用时会自动初始化
    单例，后续调用始终返回同一实例。

    Returns:
        ConfigManager: 全局单例配置管理器实例

    Example:
        # 标准用法
        >>> from config_manager import get_config
        >>> config = get_config()
        >>> interval = config.get('pulsar.interval', default=300)

        # 多次调用返回同一实例
        >>> config1 = get_config()
        >>> config2 = get_config()
        >>> assert config1 is config2  # True

    Note:
        单例在第一次调用时使用默认配置文件路径初始化。
        若需自定义配置路径，应在 get_config() 前调用 reset_config()
        然后传入自定义 ConfigManager。

    See Also:
        reset_config(): 重置全局单例（主要用于测试）
    """
    global _global_config

    if _global_config is None:
        _global_config = ConfigManager()

    return _global_config


def reset_config() -> None:
    """重置全局配置管理器（主要用于测试）。

    清除全局单例实例，使得下一个 get_config() 调用会创建新实例。
    通常在单元测试中使用，以确保每个测试都使用干净的配置状态。

    Example:
        # 测试中使用
        >>> from config_manager import get_config, reset_config
        >>>
        >>> def test_config():
        ...     reset_config()  # 清除任何旧状态
        ...     config = get_config()  # 创建新实例
        ...     assert config.get('pulsar.interval') == 300
        ...     reset_config()  # 清理

    Warning:
        不要在生产代码中使用此函数，会破坏单例模式的优势。
        仅在测试、调试或需要强制重新初始化时使用。
    """
    global _global_config
    _global_config = None
