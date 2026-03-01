"""
自定义异常类 - SharedBrain 系统专用

定义了系统各组件使用的异常层次结构，提供精确的错误处理和诊断。
"""
from __future__ import annotations


class SharedBrainError(Exception):
    """SharedBrain 系统基础异常类。

    所有 SharedBrain 特定的异常都应该继承自这个类。
    """

    pass


class ModuleLoadError(SharedBrainError):
    """模块加载失败异常。

    当动态加载模块失败时抛出。

    Attributes:
        module_name: 尝试加载的模块名
        symbol: 尝试获取的符号名
        original_error: 原始异常对象
    """

    def __init__(
        self,
        module_name: str,
        symbol: str | None = None,
        original_error: Exception | None = None,
    ):
        self.module_name = module_name
        self.symbol = symbol
        self.original_error = original_error

        if symbol:
            msg = f"Failed to load symbol '{symbol}' from module '{module_name}'"
        else:
            msg = f"Failed to load module '{module_name}'"

        if original_error:
            msg += f": {original_error}"

        super().__init__(msg)


class ConfigurationError(SharedBrainError):
    """配置错误异常。

    当配置文件缺失、格式错误或配置值无效时抛出。

    Attributes:
        config_file: 出问题的配置文件路径
        key: 出问题的配置键（可为 None）
    """

    def __init__(self, config_file: str, key: str | None = None) -> None:
        self.config_file = config_file
        self.key = key
        if key is not None:
            msg = f"Configuration error in '{config_file}': invalid key '{key}'"
        else:
            msg = f"Configuration error in '{config_file}'"
        super().__init__(msg)


class GovernanceViolation(SharedBrainError):
    """治理违规异常。

    当操作违反 R/T/I 约束或治理规则时抛出。

    Attributes:
        rule: 被违反的规则名称（如 Rule-R）
        code: 违规代码（如 RC3）
        reason: 违规原因描述
    """

    def __init__(self, rule: str, code: str, reason: str) -> None:
        self.rule = rule
        self.code = code
        self.reason = reason
        super().__init__(f"Governance violation [{code}] {rule}: {reason}")


class StateCorruptionError(SharedBrainError):
    """状态损坏异常。

    当检测到系统状态不一致或数据损坏时抛出。

    Attributes:
        state_file: 出问题的状态文件路径
        corruption_type: 损坏类型描述
    """

    def __init__(self, state_file: str, corruption_type: str) -> None:
        self.state_file = state_file
        self.corruption_type = corruption_type
        super().__init__(
            f"State corruption in '{state_file}': {corruption_type}"
        )


class ResourceExhaustedError(SharedBrainError):
    """资源耗尽异常。

    当系统资源（内存、磁盘、文件句柄等）耗尽时抛出。

    Attributes:
        resource_type: 资源类型（如 memory、disk）
        current_usage: 当前使用量
        limit: 允许的上限
    """

    def __init__(self, resource_type: str, current_usage: int, limit: int) -> None:
        self.resource_type = resource_type
        self.current_usage = current_usage
        self.limit = limit
        super().__init__(
            f"Resource exhausted: {resource_type} usage {current_usage} exceeds limit {limit}"
        )


class PulseError(SharedBrainError):
    """脉冲周期执行异常。

    当脉冲周期执行过程中发生错误时抛出。

    Attributes:
        phase: 失败的阶段（P1-P5）
        cycle_id: 周期标识符
        original_error: 原始异常对象
    """

    def __init__(
        self,
        phase: str,
        cycle_id: str | None = None,
        original_error: Exception | None = None,
    ) -> None:
        self.phase = phase
        self.cycle_id = cycle_id
        self.original_error = original_error

        message = f"Pulse error in phase {phase}"
        if cycle_id is not None:
            message += f" (cycle: {cycle_id})"
        if original_error is not None:
            message += f": {original_error}"

        super().__init__(message)
