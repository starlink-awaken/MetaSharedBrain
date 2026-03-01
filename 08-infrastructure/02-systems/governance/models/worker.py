"""
Worker Profile Models
基于 RFC-20260216-DYNAMIC-WORKER 实现的 Pydantic 模型

功能:
- 基础 Worker Profile 定义
- 平台特定配置继承
- 配置验证和序列化
"""

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class PlatformType(str, Enum):
    """平台类型"""

    IDE = "IDE"
    CLI = "CLI"
    PLUGIN = "PLUGIN"
    ASYNC = "ASYNC"
    CHAT = "CHAT"
    MOBILE = "MOBILE"
    ANY = "ANY"


class Layer(str, Enum):
    """层级"""

    L0 = "L0"
    L1 = "L1"
    L2 = "L2"
    L3 = "L3"
    L4 = "L4"


class PermissionLevel(str, Enum):
    """权限级别"""

    OWN = "OWN"  # 完全控制
    GRD = "GRD"  # guard 保护
    OPR = "OPR"  # 操作权限
    CTR = "CTR"  # 控制权限
    RDR = "RDR"  # 只读


class BaseWorkerProfile(BaseModel):
    """基础 Worker Profile - 所有 Worker 的父类"""

    model_config = {"use_enum_values": True, "extra": "allow"}

    # ===== 元数据 =====
    worker_id: str = Field(description="Worker 唯一标识")
    role_type: str = Field(default="worker")
    layer: Layer = Field(default=Layer.L3)
    version: str = Field(default="1.0")
    status: str = Field(default="ACTIVE")

    # ===== 身份属性 =====
    platform_type: PlatformType = Field(default=PlatformType.ANY)
    carrier: str | None = Field(default=None)
    trust_score: int = Field(default=50, ge=0, le=100)

    # ===== 权限配置 =====
    can_access: str = Field(default="L3-L4/* (读写), L0-L2/* (只读)")
    can_operate: list[str] = Field(default_factory=list)
    cannot_do: str = Field(default="修改 L0-L2, 战略决策")
    max_parallel_tasks: int = Field(default=1, ge=1)

    # ===== 任务配置 =====
    task_scales: list[str] = Field(default_factory=lambda: ["S", "M"])
    supported_tasks: list[str] = Field(default_factory=list)

    # ===== 交付标准 =====
    quality_level: str = Field(default="V-2")
    delivery_format: str = Field(default="Markdown")

    # ===== 约束引用 =====
    meta_rules: list[str] = Field(default_factory=lambda: ["Rule-R", "Rule-T", "Rule-I"])
    protocol_t_level: str = Field(default="Tier-2")

    # ===== 扩展字段 =====
    archetype: str | None = Field(default=None)
    reports_to: str | None = Field(default=None)
    capabilities: dict[str, int] | None = Field(default_factory=dict)

    reasoning_interface: str = Field(default="HybridCortex", description="默认推理接口")
    reasoning_config: dict[str, Any] = Field(
        default_factory=lambda: {"mode": "auto", "fallback": "direct_llm", "cortex_version": "v1.0"}
    )

    def to_json(self) -> str:
        """序列化为 JSON"""
        return self.model_dump_json()

    def to_dict(self) -> dict:
        """转换为字典"""
        return self.model_dump()


class ClaudeWorkerProfile(BaseWorkerProfile):
    """Claude Worker 专用 Profile"""

    worker_id: str = "@Worker-Claude"
    carrier: str = "Claude Code"
    trust_score: int = 60
    platform_type: PlatformType = PlatformType.CLI

    capabilities: dict[str, int] = Field(
        default_factory=lambda: {
            "深度推理": 5,
            "架构设计": 5,
            "文档重构": 5,
            "代码生成": 4,
            "多语言": 5,
        }
    )

    archetype: str = "深度思考者"
    reports_to: str = "@CTO"


class KiroWorkerProfile(BaseWorkerProfile):
    """Kiro Worker 专用 Profile"""

    worker_id: str = "@Worker-Kiro"
    carrier: str = "Kiro IDE"
    trust_score: int = 60
    platform_type: PlatformType = PlatformType.IDE

    capabilities: dict[str, int] = Field(
        default_factory=lambda: {"文档管理": 5, "任务协调": 5, "流程追踪": 4}
    )

    archetype: str = "协调者"
    reports_to: str = "@CTO"


class GenericWorkerProfile(BaseWorkerProfile):
    """通用兜底 Worker Profile"""

    worker_id: str = "@Worker-Generic"
    platform_type: PlatformType = PlatformType.ANY
    trust_score: int = 40

    capabilities: dict[str, int] = Field(
        default_factory=lambda: {"通用任务": 3, "简单文档": 3, "简单代码": 2}
    )

    archetype: str = "Fallback"
    task_scales: list[str] = Field(default_factory=lambda: ["S"])
    max_parallel_tasks: int = 1


# ===== 注册表 =====
WORKER_REGISTRY: dict[str, type] = {
    "@Worker-Claude": ClaudeWorkerProfile,
    "@Worker-Kiro": KiroWorkerProfile,
    "@Worker-Generic": GenericWorkerProfile,
}


def get_worker_profile(worker_id: str, overrides: dict | None = None) -> BaseWorkerProfile:
    """
    获取 Worker Profile，支持运行时覆盖

    Args:
        worker_id: Worker ID
        overrides: 运行时覆盖配置

    Returns:
        BaseWorkerProfile 实例
    """
    profile_class = WORKER_REGISTRY.get(worker_id, GenericWorkerProfile)

    if overrides:
        return profile_class(**overrides)

    return profile_class()


# ===== 测试 =====
if __name__ == "__main__":
    # 测试基础配置
    base = BaseWorkerProfile(worker_id="@Worker-Test")
    print("基础配置:")
    print(base.to_json())

    # 测试继承配置
    claude = ClaudeWorkerProfile()
    print("\nClaude 配置:")
    print(claude.to_json())

    # 测试运行时覆盖
    override = ClaudeWorkerProfile(trust_score=70)
    print("\n覆盖配置 (trust_score=70):")
    print(override.to_json())
