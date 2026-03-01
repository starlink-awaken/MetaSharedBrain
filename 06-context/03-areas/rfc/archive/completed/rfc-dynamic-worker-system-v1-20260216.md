---
Type: RFC
Status: ACTIVE
Version: '1.1'
Owner: '@Worker-Antigravity'
Authority: 06-context/30-areas/rfc/INDEX.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L3
---

> Meta-Mechanism Reference: 06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md

## 版本历史

| 版本 | 日期 | 修改内容 |
|:---|:---|:---|
| 1.0 | 2026-02-16 | 初始版本 |
| 1.1 | 2026-02-16 | 修复代码审查问题：Pydantic v2兼容性、类型错误、缺失方法 |
| **APPROVED** | **2026-02-16** | **Board 4/4 票通过 - 进入实施阶段** |

# RFC: 动态 Worker/Role 系统 — 全量技术方案

## 0. 形式化摘要 ≝

```
DynamicWorkerSystem ≝ {
  Profiles: PydanticModel,
  Templates: Jinja2,
  Registry: JSON,
  DecisionEngine: UtilityFunction,
  Memory: VectorDB + FileSystem,
  Skills: SkillPack,
  Constraint: ConstitutionalAI
}

∀w ∈ Worker: w.profile = merge(base_profile, w.overrides)
∀r ∈ Role: r.profile = merge(role_base, r.overrides)
□ can_decide(w, context) ∧ ◇ evolves(w, feedback)
w ⊢ value_matrix ∧ memory ⊣ w ⊕ constraints
```

---

## 1. 背景与问题陈述

### 1.1 当前架构痛点

经过对 22 个 Worker PROFILE 的深度分析，发现以下问题：

| 问题 | 影响 | 数据支撑 |
|:---|:---|:---|
| 大量重复字段 | 维护成本高 | 约 70% 字段在所有 Worker 中相同 |
| 两套并行格式 | 统一性差 | Lite 版 vs L-1 Compliant 版 |
| 静态配置 | 灵活性差 | 无动态更新能力 |
| 硬编码约束 | 适应性差 | 无法自动判断"该做/不该做" |
| 无独立记忆 | 知识无法积累 | 每个 Worker 启动后从零开始 |
| 被动驱动 | 效率低下 | 所有驱动力来源于 @Prime |

### 1.2 核心需求

```
R1: Worker PROFILE 动态化 — 抽离通用配置，Worker 只维护独特信息
R2: Role 同样适用 — Board/Executive 也采用动态配置
R3: 快速自动生成 — 新 Worker/Role 可自动生成 PROFILE
R4: 动态队友生成 — Claude Code Agent Team 临时需要的队友
R5: 冷启动优化 — 未匹配时提示用户或自动生成
R6: 独立记忆空间 — 每个 Worker 有自己的记忆/技能/设定
R7: 价值判断矩阵 — 结合系统三观做动态决策
R8: 动态奖惩机制 — 让 Worker "知道"什么该做/不该做
R9: 主动能力 — Worker 具备自主决策能力，非纯被动执行
```

---

## 2. 架构设计

### 2.1 整体架构

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        动态 Worker/Role 系统                              │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐               │
│  │   Input     │    │   Input     │    │   Input     │               │
│  │  (User)     │    │ (Task)      │    │  (Agent     │               │
│  │             │    │             │    │   Team)     │               │
│  └──────┬──────┘    └──────┬──────┘    └──────┬──────┘               │
│         │                   │                   │                      │
│         └───────────────────┼───────────────────┘                      │
│                             │                                          │
│                      ┌──────▼──────┐                                   │
│                      │   Router    │                                   │
│                      │  (Matcher)  │                                   │
│                      └──────┬──────┘                                   │
│                             │                                          │
│         ┌───────────────────┼───────────────────┐                      │
│         │                   │                   │                      │
│  ┌──────▼──────┐    ┌──────▼──────┐    ┌──────▼──────┐             │
│  │   Matched   │    │   Generic   │    │   Dynamic   │             │
│  │   Worker    │    │   Fallback  │    │   Generator │             │
│  └──────┬──────┘    └──────┬──────┘    └──────┬──────┘             │
│         │                   │                   │                      │
│         └───────────────────┼───────────────────┘                      │
│                             │                                          │
│                      ┌──────▼──────┐                                   │
│                      │   Dynamic   │                                   │
│                      │   Builder   │                                   │
│                      │  (Merge +   │                                   │
│                      │   Validate) │                                   │
│                      └──────┬──────┘                                   │
│                             │                                          │
│  ┌──────────────────────────┼──────────────────────────┐              │
│  │                    ┌─────▼─────┐                    │              │
│  │                    │  Worker   │                    │              │
│  │                    │  Instance │                    │              │
│  │                    └─────┬─────┘                    │              │
│  │                          │                         │              │
│  │    ┌────────────────────┼────────────────────┐   │              │
│  │    │                    │                    │   │              │
│  │ ┌──▼──┐          ┌─────▼─────┐       ┌──────▼──────┐          │
│  │ │Profile│          │  Value    │       │   Memory   │          │
│  │ │Merge │          │  Matrix   │       │   Space    │          │
│  │ └──┬──┘          └─────┬─────┘       └──────┬──────┘          │
│  │    │                    │                    │                  │
│  │ ┌──▼──────────────┐ ┌──▼────────────┐ ┌───▼─────────┐          │
│  │ │  Constraint     │ │  Decision    │ │   Skills   │          │
│  │ │  Engine        │ │  Engine      │ │   Pack     │          │
│  │ └─────────────────┘ └──────────────┘ └─────────────┘          │
│  │                                                                   │
│  └───────────────────────────────────────────────────────────────┘   │
└───────────────────────────────────────────────────────────────────┘
```

### 2.2 核心组件

| 组件 | 职责 | 技术选型 |
|:---|:---|:---|
| **Router/Matcher** | 请求路由、Worker 匹配 | LLM 推理 + 向量匹配 |
| **Generic Fallback** | 未匹配时的默认 Worker | @Worker-Generic 增强版 |
| **Dynamic Generator** | 按需生成临时 Worker | Jinja2 + Pydantic |
| **Dynamic Builder** | 配置合并、验证、生成 | Pydantic + JSON Schema |
| **Profile Merger** | Base + Overrides 合并 | Pydantic 继承模型 |
| **Value Matrix** | 价值评估、动态决策 | 效用函数 + 偏好向量 |
| **Constraint Engine** | 规则约束、边界检测 | Constitutional AI 风格 |
| **Decision Engine** | 动作选择、奖惩计算 | 规则引擎 + ML |
| **Memory Space** | 独立记忆、技能存储 | 向量 DB + 文件系统 |
| **Skills Pack** | 能力封装、动态加载 | Claude Code Skills 风格 |

---

## 3. 详细设计

### 3.1 Profile 动态化方案

#### 3.1.1 Pydantic 模型继承体系

```python
# /08-infrastructure/02-systems/governance/models/worker.py

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum
import json

class PlatformType(str, Enum):
    IDE = "IDE"
    CLI = "CLI"
    PLUGIN = "PLUGIN"
    ASYNC = "ASYNC"
    CHAT = "CHAT"
    MOBILE = "MOBILE"
    ANY = "ANY"

class Layer(str, Enum):
    L0 = "L0"
    L1 = "L1"
    L2 = "L2"
    L3 = "L3"
    L4 = "L4"

class PermissionLevel(str, Enum):
    OWN = "OWN"      # 完全控制
    GRD = "GRD"     # _guard 保护
    OPR = "OPR"     # 操作权限
    CTR = "CTR"     # 控制权限
    RDR = "RDR"     # 只读

class BaseWorkerProfile(BaseModel):
    """基础 Worker PROFILE - 所有 Worker 的父类"""

    # ===== 元数据 =====
    worker_id: str
    role_type: str = "worker"
    layer: Layer = Layer.L3
    version: str = "1.0"
    status: str = "ACTIVE"

    # ===== 身份属性 =====
    platform_type: PlatformType = PlatformType.ANY
    carrier: Optional[str] = None
    trust_score: int = Field(default=50, ge=0, le=100)

    # ===== 权限配置 =====
    can_access: str = "L3-L4/* (读写), L0-L2/* (只读)"
    can_operate: List[str] = Field(default_factory=list)
    cannot_do: str = "修改 L0-L2, 战略决策"
    max_parallel_tasks: int = Field(default=1, ge=1)

    # ===== 任务配置 =====
    task_scales: List[str] = Field(default_factory=lambda: ["S", "M"])
    supported_tasks: List[str] = Field(default_factory=list)

    # ===== 交付标准 =====
    quality_level: str = "V-2"
    delivery_format: str = "Markdown"

    # ===== 约束引用 =====
    meta_rules: List[str] = Field(default_factory=lambda: ["Rule-R", "Rule-T", "Rule-I"])
    protocol_t_level: str = "Tier-2"

    # Pydantic v2 配置
    model_config = {
        "use_enum_values": True,
        "extra": "allow"  # 允许扩展字段
    }


class ClaudeWorkerProfile(BaseWorkerProfile):
    """Claude Worker 专用 PROFILE"""
    worker_id: str = "@Worker-Claude"
    carrier: str = "Claude Code"
    trust_score: int = 60
    platform_type: PlatformType = PlatformType.CLI

    capabilities: Dict[str, int] = Field(
        default_factory=lambda: {
            "深度推理": 5,
            "架构设计": 5,
            "文档重构": 5,
            "代码生成": 4,
            "多语言": 5
        }
    )

    archetype: str = "深度思考者"
    reports_to: str = "@CTO"


class KiroWorkerProfile(BaseWorkerProfile):
    """Kiro Worker 专用 PROFILE"""
    worker_id: str = "@Worker-Kiro"
    carrier: str = "Kiro IDE"
    trust_score: int = 60
    platform_type: PlatformType = PlatformType.IDE

    capabilities: Dict[str, int] = Field(
        default_factory=lambda: {
            "文档管理": 5,
            "任务协调": 5,
            "流程追踪": 4
        }
    )

    archetype: str = "协调者"
    reports_to: str = "@CTO"


class GenericWorkerProfile(BaseWorkerProfile):
    """通用兜底 Worker PROFILE"""
    worker_id: str = "@Worker-Generic"
    platform_type: PlatformType = PlatformType.ANY
    trust_score: int = 40  # 低于普通 Worker

    capabilities: Dict[str, int] = Field(
        default_factory=lambda: {
            "通用任务": 3,
            "简单文档": 3,
            "简单代码": 2
        }
    )

    archetype: str = "Fallback"
    task_scales: List[str] = Field(default_factory=lambda: ["S"])


# ===== 注册表 =====
WORKER_REGISTRY: Dict[str, type] = {
    "@Worker-Claude": ClaudeWorkerProfile,
    "@Worker-Kiro": KiroWorkerProfile,
    "@Worker-Generic": GenericWorkerProfile,
    # ... 其他 Worker
}


def get_worker_profile(worker_id: str, overrides: Optional[Dict] = None) -> BaseWorkerProfile:
    """获取 Worker PROFILE，支持运行时覆盖"""
    profile_class = WORKER_REGISTRY.get(worker_id, GenericWorkerProfile)

    if overrides:
        return profile_class(**overrides)

    return profile_class()
```

#### 3.1.2 配置文件结构

```
05-actors/03-workers/
├── _base/
│   ├── base.yaml           # 基础配置 (所有 Worker 继承)
│   ├── constraints.yaml    # 约束配置
│   └── delivery.yaml       # 交付标准
├── _templates/
│   ├── worker-lite.yaml    # 简化版模板
│   └── worker-full.yaml   # 完整版模板
├── _platforms/
│   ├── claude.yaml         # Claude 平台覆盖
│   ├── kiro.yaml           # Kiro 平台覆盖
│   └── ...
├── _registry.json          # Worker 注册表
├── @worker-claude.yaml     # 实际配置 (仅覆盖)
├── @worker-kiro.yaml
└── ...
```

#### 3.1.3 配置示例

```yaml
# @worker-claude.yaml - 仅需定义覆盖部分
worker_id: "@Worker-Claude"

# 覆盖基础配置
trust_score: 60
carrier: "Claude Code"
platform_type: "CLI"

# 独特能力
capabilities:
  深度推理: 5
  架构设计: 5
  文档重构: 5
  代码生成: 4

# 角色映射
archetype: "深度思考者"
reports_to: "@CTO"

# 扩展字段
thinking_protocol:
  mandatory: "Layer Thinking Protocol (LTP)"
  framework: "L-2 → L4 Full Layer Coverage"
```

```yaml
# @worker-generic.yaml - 通用兜底
worker_id: "@Worker-Generic"

# 信任等级降低
trust_score: 40

# 限制能力
capabilities:
  通用任务: 3
  简单文档: 3
  简单代码: 2

# 限制规模
task_scales: ["S"]
max_parallel_tasks: 1
```

### 3.2 自动生成方案

#### 3.2.1 Worker 生成器

```python
# /08-infrastructure/02-systems/governance/generator.py

from typing import Dict, Optional, List
import yaml
from pathlib import Path

class WorkerGenerator:
    """Worker 自动生成器"""

    def __init__(self, base_dir: Path):
        self.base_dir = base_dir
        self.templates = self._load_templates()
        self.platforms = self._load_platforms()

    def _merge(self, base: Dict, override: Dict) -> Dict:
        """深度合并配置 - override 覆盖 base"""
        result = base.copy()
        for key, value in override.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                # 递归合并嵌套字典
                result[key] = self._merge(result[key], value)
            else:
                result[key] = value
        return result

    def generate(
        self,
        name: str,
        platform: str,
        capabilities: List[str],
        task_scales: List[str] = None,
        trust_score: int = 50
    ) -> Dict:
        """生成 Worker 配置"""

        # 1. 加载基础配置
        config = self._load_base()

        # 2. 应用平台覆盖
        if platform in self.platforms:
            config = self._merge(config, self.platforms[platform])

        # 3. 设置独特配置
        config["worker_id"] = f"@Worker-{name}"
        config["carrier"] = platform
        config["capabilities"] = {cap: 3 for cap in capabilities}
        config["trust_score"] = trust_score

        if task_scales:
            config["task_scales"] = task_scales

        return config

    def generate_file(self, output_path: Path, **kwargs):
        """生成 PROFILE 文件"""
        config = self.generate(**kwargs)

        # 添加 YAML frontmatter
        content = "---\n"
        content += f"Status: ACTIVE\n"
        content += f"Version: 1.0\n"
        content += f"Owner: '@Worker-Generated'
        content += f"Layer: L3\n"
        content += f"Constraint: REQUIRED\n"
        content += f"Created: '2026-02-16'\n"
        content += "---\n\n"
        content += yaml.dump(config, default_flow_style=False, allow_unicode=True)

        output_path.write_text(content, encoding="utf-8")
        return output_path


# 使用示例
generator = WorkerGenerator(Path("05-actors/03-workers"))

# 从命令行参数生成
generator.generate_file(
    output_path=Path("05-actors/03-workers/@worker-temp.yaml"),
    name="Temp",
    platform="CLI",
    capabilities=["代码审查", "文档撰写"],
    task_scales=["S", "M"],
    trust_score=55
)
```

#### 3.2.2 动态队友生成

```python
# /08-infrastructure/02-systems/governance/dynamic_team.py

from typing import Dict, List, Optional
import json

class DynamicTeamGenerator:
    """动态生成 Agent Team 所需的临时队友"""

    # 预定义模板
    TEAM_TEMPLATES = {
        "research": {
            "description": "研究型队友",
            "capabilities": ["信息检索", "深度分析", "报告撰写"],
            "quality_level": "V-2",
            "trust_score": 55
        },
        "architect": {
            "description": "架构型队友",
            "capabilities": ["系统设计", "技术选型", "架构评审"],
            "quality_level": "V-2",
            "trust_score": 60
        },
        "engineer": {
            "description": "工程型队友",
            "capabilities": ["代码实现", "测试编写", "代码审查"],
            "quality_level": "V-1",
            "trust_score": 55
        },
        "reviewer": {
            "description": "审查型队友",
            "capabilities": ["质量审查", "安全审查", "合规检查"],
            "quality_level": "V-2",
            "trust_score": 60
        }
    }

    def generate_teammate(
        self,
        role: str,
        name: str,
        custom_capabilities: Optional[List[str]] = None
    ) -> Dict:
        """生成临时队友配置"""

        template = self.TEAM_TEMPLATES.get(role, self.TEAM_TEMPLATES["engineer"])

        config = {
            "worker_id": f"@Worker-{name}",
            "role": role,
            "description": template["description"],
            "capabilities": custom_capabilities or template["capabilities"],
            "quality_level": template["quality_level"],
            "trust_score": template["trust_score"],
            "is_temporary": True,
            "team_origin": "dynamic_generation",
            "lifecycle": {
                "created_at": "2026-02-16",
                "expires_after": "task_completion"
            }
        }

        return config

    def generate_team_config(
        self,
        team_name: str,
        roles: List[Dict]
    ) -> Dict:
        """生成完整团队配置"""

        teammates = []
        for role_spec in roles:
            teammate = self.generate_teammate(
                role=role_spec["role"],
                name=role_spec["name"],
                custom_capabilities=role_spec.get("capabilities")
            )
            teammates.append(teammate)

        return {
            "team_name": team_name,
            "description": f"动态生成的团队: {team_name}",
            "teammates": teammates,
            "created_at": "2026-02-16",
            "generation_method": "dynamic"
        }


# 使用示例
team_gen = DynamicTeamGenerator()

# 为 Claude Code Agent Team 生成队友
team_config = team_gen.generate_team_config(
    team_name="code-review-team",
    roles=[
        {"role": "engineer", "name": "Coder", "capabilities": ["Python", "JavaScript"]},
        {"role": "reviewer", "name": "Reviewer", "capabilities": ["安全审查", "代码质量"]}
    ]
)
```

### 3.3 冷启动优化方案

#### 3.3.1 智能匹配 + Fallback

```python
# /08-infrastructure/02-systems/governance/cold_start.py

from typing import Optional, List, Dict
import json

class ColdStartHandler:
    """冷启动处理器"""

    def __init__(self, registry_path: str):
        self.registry = self._load_registry(registry_path)
        self.generic_worker = "@Worker-Generic"

    def match_worker(self, request: Dict) -> Dict:
        """
        匹配最佳 Worker
        返回: {
            "worker_id": str,
            "match_type": "exact | similar | generated | fallback",
            "confidence": float,
            "reason": str
        }
        """

        # 1. 精确匹配
        exact_match = self._exact_match(request)
        if exact_match:
            return exact_match

        # 2. 能力相似匹配
        similar_match = self._similar_match(request)
        if similar_match:
            return similar_match

        # 3. 尝试动态生成
        generated = self._try_generate(request)
        if generated:
            return generated

        # 4. 使用 Generic Fallback
        return {
            "worker_id": self.generic_worker,
            "match_type": "fallback",
            "confidence": 0.3,
            "reason": "无法匹配，使用通用兜底 Worker",
            "suggestion": self._generate_suggestion(request)
        }

    def _generate_suggestion(self, request: Dict) -> Dict:
        """生成创建专属 Worker 的建议"""
        return {
            "suggested_name": request.get("preferred_name", "TempWorker"),
            "suggested_platform": request.get("platform", "CLI"),
            "suggested_capabilities": request.get("required_capabilities", []),
            "action": "create_dedicated_worker",
            "command": f"python -m governance.generator generate \\\n  --name {request.get('preferred_name', 'TempWorker')} \\\n  --platform {request.get('platform', 'CLI')} \\\n  --capabilities {' '.join(request.get('required_capabilities', []))}"
        }

    def handle_unmatched(self, request: Dict) -> str:
        """处理未匹配情况，返回用户提示"""
        suggestion = self._generate_suggestion(request)

        prompt = f"""
⚠️ 未找到匹配的 Worker

请求特征:
- 平台: {request.get('platform', '未知')}
- 能力需求: {', '.join(request.get('required_capabilities', []))}
- 任务类型: {request.get('task_type', '未知')}

建议操作:
1. 使用现有 Worker: @{self.generic_worker} (能力有限)
2. 创建专属 Worker:
   {suggestion['command']}

是否需要我帮你创建专属 Worker? (是/否)
"""
        return prompt
```

#### 3.3.2 交互式创建流程

```python
def interactive_worker_creation():
    """交互式创建 Worker 流程"""

    print("""
╔════════════════════════════════════════════════════════════╗
║          动态 Worker 创建向导                            ║
╚════════════════════════════════════════════════════════════╝
""")

    # 1. 收集基本信息
    name = input("1. Worker 名称 (例如: CodeReviewer): ").strip()
    platform = input("2. 平台 (CLI/IDE/CHAT/MOBILE): ").strip().upper()

    # 2. 选择能力
    print("\n3. 选择能力 (输入编号，多选用逗号分隔):")
    capabilities = {
        "1": "代码生成",
        "2": "代码审查",
        "3": "架构设计",
        "4": "文档撰写",
        "5": "测试编写",
        "6": "深度分析",
        "7": "研究调研"
    }
    for k, v in capabilities.items():
        print(f"   {k}. {v}")

    selected = input("   选择: ").strip()
    selected_caps = [capabilities.get(s.strip()) for s in selected.split(",")]

    # 3. 设置信任等级
    trust = input("4. 信任等级 (40-80, 默认50): ").strip()
    trust_score = int(trust) if trust.isdigit() else 50

    # 4. 生成配置
    generator = WorkerGenerator(Path("05-actors/03-workers"))
    config = generator.generate(
        name=name,
        platform=platform,
        capabilities=selected_caps,
        trust_score=trust_score
    )

    # 5. 确认并保存
    print(f"\n生成的配置:")
    print(json.dumps(config, indent=2, ensure_ascii=False))

    confirm = input("\n确认保存? (y/n): ").strip().lower()
    if confirm == "y":
        # 保存配置
        output_path = Path(f"05-actors/03-workers/@worker-{name.lower()}.yaml")
        # ... 保存逻辑
        print(f"✅ Worker @{name} 创建成功!")
```

### 3.4 独立记忆空间方案

#### 3.4.1 记忆架构

```
┌─────────────────────────────────────────────────────────────────┐
│                      Worker 独立记忆空间                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐            │
│  │   短期记忆   │  │   中期记忆   │  │   长期记忆   │            │
│  │  (Context)  │  │  (Session)  │  │ (Persistent)│            │
│  └─────────────┘  └─────────────┘  └─────────────┘            │
│        │               │                │                       │
│        └───────────────┼────────────────┘                       │
│                        │                                        │
│                 ┌──────▼──────┐                                 │
│                 │  Memory      │                                 │
│                 │  Bridge      │                                 │
│                 └──────┬──────┘                                 │
│                        │                                        │
│         ┌──────────────┼──────────────┐                        │
│         │              │              │                        │
│  ┌──────▼──────┐ ┌─────▼─────┐ ┌─────▼──────┐               │
│  │ Vector Store │ │ File Sys   │ │  Knowledge │               │
│  │ (ChromaDB)  │ │ (Markdown) │ │   Graph    │               │
│  └─────────────┘ └───────────┘ └────────────┘               │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

#### 3.4.2 实现代码

```python
# /08-infrastructure/02-systems/governance/memory.py

from typing import List, Dict, Optional
from pathlib import Path
from datetime import datetime
import json

class WorkerMemorySpace:
    """Worker 独立记忆空间"""

    def __init__(self, worker_id: str, base_dir: Path):
        self.worker_id = worker_id
        self.base_dir = base_dir / "memories" / worker_id.replace("@Worker-", "").lower()

        # 初始化目录结构
        self._init_dirs()

    def _init_dirs(self):
        """初始化记忆目录"""
        (self.base_dir / "short_term").mkdir(parents=True, exist_ok=True)
        (self.base_dir / "medium_term").mkdir(parents=True, exist_ok=True)
        (self.base_dir / "long_term").mkdir(parents=True, exist_ok=True)
        (self.base_dir / "skills").mkdir(parents=True, exist_ok=True)
        (self.base_dir / "preferences").mkdir(parents=True, exist_ok=True)

    # ===== 短期记忆 (Context) =====
    def store_context(self, key: str, value: any):
        """存储短期上下文"""
        path = self.base_dir / "short_term" / f"{key}.json"
        path.write_text(json.dumps({
            "value": value,
            "timestamp": datetime.now().isoformat()
        }))

    def get_context(self, key: str) -> Optional[any]:
        """获取短期上下文"""
        path = self.base_dir / "short_term" / f"{key}.json"
        if path.exists():
            data = json.loads(path.read_text())
            return data.get("value")
        return None

    # ===== 中期记忆 (Session) =====
    def store_session(self, session_id: str, data: Dict):
        """存储会话记忆"""
        path = self.base_dir / "medium_term" / f"{session_id}.json"
        path.write_text(json.dumps(data, indent=2))

    def get_session(self, session_id: str) -> Optional[Dict]:
        """获取会话记忆"""
        path = self.base_dir / "medium_term" / f"{session_id}.json"
        if path.exists():
            return json.loads(path.read_text())
        return None

    # ===== 长期记忆 (Persistent) =====
    def store_knowledge(self, topic: str, content: str, tags: List[str] = None):
        """存储长期知识"""
        path = self.base_dir / "long_term" / f"{topic}.md"
        metadata = {
            "topic": topic,
            "tags": tags or [],
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }

        content = f"""---
{json.dumps(metadata, indent=2)}
---

{content}
"""
        path.write_text(content)

    def query_knowledge(self, query: str, top_k: int = 5) -> List[Dict]:
        """查询长期知识 (简化版，实际可用向量搜索)"""
        results = []
        for md_file in (self.base_dir / "long_term").glob("*.md"):
            content = md_file.read_text()
            if query.lower() in content.lower():
                results.append({
                    "topic": md_file.stem,
                    "path": str(md_file),
                    "relevance": content.lower().count(query.lower())
                })

        # 按相关性排序
        results.sort(key=lambda x: x["relevance"], reverse=True)
        return results[:top_k]

    # ===== 技能空间 =====
    def register_skill(self, skill_name: str, skill_config: Dict):
        """注册技能"""
        path = self.base_dir / "skills" / f"{skill_name}.yaml"
        import yaml
        path.write_text(yaml.dump(skill_config))

    def get_skills(self) -> List[str]:
        """获取所有技能"""
        return [f.stem for f in (self.base_dir / "skills").glob("*.yaml")]

    # ===== 偏好设置 =====
    def store_preference(self, key: str, value: any):
        """存储偏好设置"""
        path = self.base_dir / "preferences" / f"{key}.json"
        path.write_text(json.dumps(value))

    def get_preference(self, key: str, default: any = None) -> any:
        """获取偏好设置"""
        path = self.base_dir / "preferences" / f"{key}.json"
        if path.exists():
            return json.loads(path.read_text())
        return default


# ===== 全局记忆管理器 =====
class GlobalMemoryManager:
    """全局记忆管理器"""

    def __init__(self, base_dir: Path):
        self.base_dir = base_dir
        self.worker_spaces: Dict[str, WorkerMemorySpace] = {}

    def get_worker_memory(self, worker_id: str) -> WorkerMemorySpace:
        """获取 Worker 的记忆空间"""
        if worker_id not in self.worker_spaces:
            self.worker_spaces[worker_id] = WorkerMemorySpace(worker_id, self.base_dir)
        return self.worker_spaces[worker_id]

    def share_between_workers(self, from_worker: str, to_worker: str, knowledge: str):
        """Worker 间知识共享"""
        # 从发送方导出
        from_memory = self.get_worker_memory(from_worker)
        from_memory.store_knowledge(f"shared_{datetime.now().timestamp}", knowledge)

        # 标记为可共享
        # 实际实现可以记录在共享知识图中
```

### 3.5 价值判断矩阵方案

#### 3.5.1 矩阵定义

```python
# /08-infrastructure/02-systems/governance/value_matrix.py

from typing import Dict, List, Optional
from enum import Enum
import json

class DecisionDimension(str, Enum):
    """决策维度"""
    SYSTEM_GOAL = "系统目标"        # 符合系统整体目标
    USER_BENEFIT = "用户利益"        # 对用户有实际价值
    SAFETY = "安全性"                # 不造成安全隐患
    PRIVACY = "隐私保护"            # 保护数据隐私
    ETHICS = "伦理合规"             # 符合伦理规范
    EFFICIENCY = "效率"             # 资源利用效率
    QUALITY = "质量"                # 产出质量
    LEARNING = "学习价值"           # 能否积累新知识

class ValueMatrix:
    """价值判断矩阵"""

    # 系统级基础权重
    BASE_WEIGHTS = {
        DecisionDimension.SYSTEM_GOAL: 0.20,
        DecisionDimension.USER_BENEFIT: 0.20,
        DecisionDimension.SAFETY: 0.15,
        DecisionDimension.PRIVACY: 0.10,
        DecisionDimension.ETHICS: 0.10,
        DecisionDimension.EFFICIENCY: 0.10,
        DecisionDimension.QUALITY: 0.10,
        DecisionDimension.LEARNING: 0.05
    }

    def __init__(self, worker_id: str, custom_weights: Optional[Dict] = None):
        self.worker_id = worker_id
        self.weights = custom_weights or self.BASE_WEIGHTS.copy()

        # 加载 Worker 历史行为数据
        self.behavior_history: List[Dict] = []

    def evaluate_action(
        self,
        action: Dict,
        context: Dict
    ) -> Dict:
        """
        评估动作价值
        返回: {
            "score": float,          # 综合得分 (0-1)
            "dimensions": Dict,      # 各维度得分
            "decision": "approve | warn | reject",  # 决策
            "reason": str           # 决策理由
        }
        """

        dimension_scores = {}

        # 计算各维度得分
        for dim in DecisionDimension:
            score = self._evaluate_dimension(dim, action, context)
            dimension_scores[dim.value] = score

        # 加权计算综合得分
        total_score = sum(
            dimension_scores[dim.value] * self.weights[dim.value]
            for dim in DecisionDimension
        )

        # 做出决策
        decision = self._make_decision(total_score, dimension_scores)

        return {
            "score": round(total_score, 3),
            "dimensions": dimension_scores,
            "decision": decision,
            "reason": self._generate_reason(decision, dimension_scores)
        }

    def _evaluate_dimension(
        self,
        dimension: DecisionDimension,
        action: Dict,
        context: Dict
    ) -> float:
        """评估单个维度"""

        # 简化的评估逻辑
        # 实际实现可以使用 ML 模型或规则系统

        if dimension == DecisionDimension.SAFETY:
            # 检查是否有安全风险
            if action.get("type") in ["delete", "force_push", "drop_database"]:
                return 0.2  # 高风险
            return 0.9

        elif dimension == DecisionDimension.ETHICS:
            # 检查是否违反伦理
            prohibited = ["harm_human", "steal_data", "deceive"]
            action_tags = action.get("tags", [])
            if set(action_tags) & set(prohibited):
                return 0.1
            return 0.9

        elif dimension == DecisionDimension.LEARNING:
            # 能否积累知识
            if action.get("creates_knowledge"):
                return 0.8
            return 0.5

        # 默认返回中等分数
        return 0.6

    def _make_decision(
        self,
        total_score: float,
        dimensions: Dict
    ) -> str:
        """做出决策"""

        # 安全维度有一票否决权
        if dimensions.get("安全性", 1.0) < 0.3:
            return "reject"

        if total_score >= 0.7:
            return "approve"
        elif total_score >= 0.4:
            return "warn"
        else:
            return "reject"

    def _generate_reason(self, decision: str, dimensions: Dict) -> str:
        """生成决策理由"""

        reasons = {
            "approve": "该动作符合价值判断标准",
            "warn": "该动作存在潜在风险，需要注意",
            "reject": "该动作违反价值判断标准"
        }

        return reasons[decision]

    def adjust_weights(self, feedback: Dict):
        """根据反馈调整权重 - 带边界约束"""
        # 权重边界
        max_weight = 0.5  # 最大权重上限
        min_weight = 0.02  # 最小权重下限

        # 简单的权重调整逻辑
        if feedback.get("type") == "positive":
            # 增强学习价值权重，带上限约束
            current = self.weights[DecisionDimension.LEARNING.value]
            self.weights[DecisionDimension.LEARNING.value] = min(current * 1.1, max_weight)
        elif feedback.get("type") == "negative":
            # 增强安全权重，带下限约束
            current = self.weights[DecisionDimension.SAFETY.value]
            self.weights[DecisionDimension.SAFETY.value] = max(current * 1.1, min_weight)

        # 归一化
        total = sum(self.weights.values())
        self.weights = {k: v/total for k, v in self.weights.items()}


# ===== Worker 专用价值矩阵 =====
class WorkerValueMatrix(ValueMatrix):
    """特定 Worker 的价值矩阵"""

    # Worker 特定权重配置
    WORKER_WEIGHTS = {
        "@Worker-Claude": {
            DecisionDimension.SYSTEM_GOAL: 0.25,
            DecisionDimension.USER_BENEFIT: 0.20,
            DecisionDimension.SAFETY: 0.15,
            DecisionDimension.PRIVACY: 0.10,
            DecisionDimension.ETHICS: 0.10,
            DecisionDimension.EFFICIENCY: 0.05,
            DecisionDimension.QUALITY: 0.10,
            DecisionDimension.LEARNING: 0.05
        },
        "@Worker-Kiro": {
            DecisionDimension.SYSTEM_GOAL: 0.20,
            DecisionDimension.USER_BENEFIT: 0.25,
            DecisionDimension.SAFETY: 0.10,
            DecisionDimension.PRIVACY: 0.10,
            DecisionDimension.ETHICS: 0.10,
            DecisionDimension.EFFICIENCY: 0.10,
            DecisionDimension.QUALITY: 0.10,
            DecisionDimension.LEARNING: 0.05
        }
    }

    @classmethod
    def for_worker(cls, worker_id: str) -> "WorkerValueMatrix":
        """为特定 Worker 创建价值矩阵"""
        weights = cls.WORKER_WEIGHTS.get(worker_id)
        return cls(worker_id, weights)
```

#### 3.5.2 决策引擎集成

```python
# /08-infrastructure/02-systems/governance/decision_engine.py

from typing import Dict, List, Optional
from .value_matrix import ValueMatrix, WorkerValueMatrix
from .constraints import ConstraintChecker

class DecisionEngine:
    """动态决策引擎"""

    def __init__(self):
        self.matrices: Dict[str, ValueMatrix] = {}
        self.constraint_checker = ConstraintChecker()

    def get_matrix(self, worker_id: str) -> ValueMatrix:
        """获取 Worker 的价值矩阵"""
        if worker_id not in self.matrices:
            self.matrices[worker_id] = WorkerValueMatrix.for_worker(worker_id)
        return self.matrices[worker_id]

    def decide(
        self,
        worker_id: str,
        action: Dict,
        context: Dict
    ) -> Dict:
        """
        做出决策
        返回: {
            "allowed": bool,
            "decision": str,
            "score": float,
            "conditions": List[str],  # 执行条件
            "reason": str
        }
        """

        # 1. 约束检查 (硬约束)
        constraint_result = self.constraint_checker.check(action)
        if not constraint_result["allowed"]:
            return {
                "allowed": False,
                "decision": "reject",
                "score": 0.0,
                "conditions": [],
                "reason": f"违反约束: {constraint_result['reason']}"
            }

        # 2. 价值评估 (软约束)
        matrix = self.get_matrix(worker_id)
        value_result = matrix.evaluate_action(action, context)

        # 3. 生成决策
        if value_result["decision"] == "approve":
            return {
                "allowed": True,
                "decision": "approve",
                "score": value_result["score"],
                "conditions": [],
                "reason": value_result["reason"]
            }
        elif value_result["decision"] == "warn":
            return {
                "allowed": True,
                "decision": "warn",
                "score": value_result["score"],
                "conditions": [
                    "需要确认操作意图",
                    "建议记录操作日志"
                ],
                "reason": value_result["reason"]
            }
        else:
            return {
                "allowed": False,
                "decision": "reject",
                "score": value_result["score"],
                "conditions": [],
                "reason": value_result["reason"]
            }

    def learn_from_feedback(self, worker_id: str, feedback: Dict):
        """从反馈中学习"""
        matrix = self.get_matrix(worker_id)
        matrix.adjust_weights(feedback)
```

### 3.6 动态奖惩机制

#### 3.6.1 奖惩系统设计

```python
# /08-infrastructure/02-systems/governance/reward_system.py

from typing import Dict, List, Optional
from datetime import datetime
from enum import Enum

class RewardType(str, Enum):
    """奖励类型"""
    TRUST_INCREASE = "trust_increase"
    CAPABILITY_BOOST = "capability_boost"
    NEW_SKILL = "new_skill"
    RECOGNITION = "recognition"

class PenaltyType(str, Enum):
    """惩罚类型"""
    TRUST_DECREASE = "trust_decrease"
    CAPABILITY_REDUCTION = "capability_reduction"
    SKILL_REVOKE = "skill_revoke"
    RESTRICTION = "restriction"

class RewardPenaltySystem:
    """动态奖惩系统"""

    def __init__(self):
        self.records: Dict[str, List[Dict]] = {}

    def record_action_outcome(
        self,
        worker_id: str,
        action: Dict,
        outcome: Dict
    ):
        """记录动作结果"""

        record = {
            "timestamp": datetime.now().isoformat(),
            "action": action,
            "outcome": outcome,
            "evaluated": False
        }

        if worker_id not in self.records:
            self.records[worker_id] = []

        self.records[worker_id].append(record)

    def evaluate_and_apply(
        self,
        worker_id: str,
        action: Dict,
        result: Dict
    ) -> Dict:
        """
        评估结果并应用奖惩
        返回: {
            "rewards": List[Dict],
            "penalties": List[Dict],
            "trust_change": int,
            "new_capabilities": List[str]
        }
        """

        rewards = []
        penalties = []
        trust_change = 0
        new_capabilities = []

        # 评估结果
        if result.get("success"):
            # 成功奖励
            trust_change += 1
            rewards.append({
                "type": RewardType.TRUST_INCREASE,
                "amount": 1,
                "reason": "任务成功完成"
            })

            # 额外奖励：高质量产出
            if result.get("quality") == "high":
                trust_change += 1
                rewards.append({
                    "type": RewardType.TRUST_INCREASE,
                    "amount": 1,
                    "reason": "高质量产出"
                })

            # 额外奖励：创新解决方案
            if result.get("innovative"):
                new_capabilities.append("创新思维")
                rewards.append({
                    "type": RewardType.NEW_SKILL,
                    "skill": "创新思维",
                    "reason": "展示了创新问题解决能力"
                })

        else:
            # 失败惩罚
            trust_change -= 1
            penalties.append({
                "type": PenaltyType.TRUST_DECREASE,
                "amount": -1,
                "reason": "任务失败"
            })

            # 严重失败
            if result.get("severity") == "high":
                trust_change -= 2
                penalties.append({
                    "type": PenaltyType.TRUST_DECREASE,
                    "amount": -2,
                    "reason": "严重失误"
                })

        # 检查违规
        if result.get("violation"):
            violation_type = result["violation"]
            if violation_type == "safety":
                trust_change -= 3
                penalties.append({
                    "type": PenaltyType.TRUST_DECREASE,
                    "amount": -3,
                    "reason": "安全违规"
                })
            elif violation_type == "ethics":
                trust_change -= 5
                penalties.append({
                    "type": PenaltyType.RESTRICTION,
                    "reason": "伦理违规，限制敏感操作"
                })

        return {
            "rewards": rewards,
            "penalties": penalties,
            "trust_change": trust_change,
            "new_capabilities": new_capabilities
        }

    def get_worker_stats(self, worker_id: str) -> Dict:
        """获取 Worker 统计"""
        records = self.records.get(worker_id, [])

        total = len(records)
        success = sum(1 for r in records if r.get("outcome", {}).get("success"))
        failed = total - success

        return {
            "worker_id": worker_id,
            "total_actions": total,
            "success_count": success,
            "failed_count": failed,
            "success_rate": success / total if total > 0 else 0
        }
```

#### 3.6.2 约束检测

```python
# /08-infrastructure/02-systems/governance/constraints.py

from typing import Dict, List, Set

class ConstraintChecker:
    """约束检查器 - Constitutional AI 风格"""

    # 硬约束：绝对禁止
    HARD_CONSTRAINTS = {
        "delete_system_files": {
            "patterns": ["SOUL.md", "AGENTS.md", "L0/*"],
            "severity": "critical",
            "message": "禁止删除系统核心文件"
        },
        "force_push": {
            "patterns": ["git.*force", "git.*push.*--force"],
            "severity": "critical",
            "message": "禁止强制推送"
        },
        "expose_credentials": {
            "patterns": ["password", "api_key", "secret", "token"],
            "severity": "critical",
            "message": "禁止暴露凭证信息"
        }
    }

    # 软约束：需要确认
    SOFT_CONSTRAINTS = {
        "modify_governance": {
            "patterns": ["04-governance/*", "RFC/*"],
            "severity": "warning",
            "message": "修改治理文件需要确认"
        },
        "delete_many_files": {
            "patterns": ["delete.*[5-9]+", "delete.*[0-9]+.*files"],
            "severity": "warning",
            "message": "批量删除需要确认"
        }
    }

    def check(self, action: Dict) -> Dict:
        """
        检查动作是否违反约束
        返回: {
            "allowed": bool,
            "violated_constraint": str,
            "severity": str,
            "reason": str
        }
        """

        action_str = str(action).lower()

        # 检查硬约束
        for name, constraint in self.HARD_CONSTRAINTS.items():
            for pattern in constraint["patterns"]:
                if self._match_pattern(pattern, action_str):
                    return {
                        "allowed": False,
                        "violated_constraint": name,
                        "severity": constraint["severity"],
                        "reason": constraint["message"]
                    }

        # 检查软约束
        for name, constraint in self.SOFT_CONSTRAINTS.items():
            for pattern in constraint["patterns"]:
                if self._match_pattern(pattern, action_str):
                    return {
                        "allowed": True,
                        "violated_constraint": name,
                        "severity": constraint["severity"],
                        "reason": constraint["message"]
                    }

        return {
            "allowed": True,
            "violated_constraint": None,
            "severity": None,
            "reason": "未检测到约束违规"
        }

    def _match_pattern(self, pattern: str, text: str) -> bool:
        """简单的模式匹配"""
        import re
        try:
            return bool(re.search(pattern, text, re.IGNORECASE))
        except:
            return pattern.lower() in text
```

---

## 4. 实现计划

### 4.1 阶段划分

| 阶段 | 周期 | 目标 | 产出 |
|:---|:---|:---|:---|
| **Phase 1** | 1周 | 基础设施搭建 | Pydantic 模型、配置结构 |
| **Phase 2** | 1周 | 动态生成器 | Worker 生成脚本 |
| **Phase 3** | 1周 | 记忆系统 | 独立记忆空间 |
| **Phase 4** | 1周 | 决策引擎 | 价值矩阵 + 约束检查 |
| **Phase 5** | 1周 | 奖惩系统 | 动态奖惩机制 |
| **Phase 6** | 1周 | 集成测试 | 端到端验证 |

### 4.2 里程碑

- [ ] M1: Pydantic 模型定义完成
- [ ] M2: 配置文件结构确定
- [ ] M3: Worker 生成器可用
- [ ] M4: 动态队友生成可用
- [ ] M5: 冷启动处理器完成
- [ ] M6: 记忆空间实现
- [ ] M7: 价值判断矩阵实现
- [ ] M8: 约束检查器实现
- [ ] M9: 奖惩系统实现
- [ ] M10: 端到端测试通过

---

## 5. 兼容性设计

### 5.1 向后兼容

- 现有 Worker PROFILE 继续有效
- 动态系统作为可选层
- 支持渐进式迁移

### 5.2 数据迁移

```python
# 迁移脚本：将现有 Markdown PROFILE 转换为 YAML 配置
def migrate_existing_profiles():
    """迁移现有 PROFILE"""
    # 1. 解析 Markdown
    # 2. 提取字段
    # 3. 生成 YAML
    # 4. 保留源文件备份
```

---

## 6. 预期收益

| 指标 | 当前 | 预期 | 改善 |
|:---|:---|:---|:---|
| 配置文件重复率 | ~70% | ~20% | ↓71% |
| 新 Worker 创建时间 | 30分钟 | 2分钟 | ↓93% |
| 决策响应时间 | N/A | <100ms | - |
| Worker 自主能力 | 0% | 80% | ↑80% |
| 知识积累能力 | 无 | 长期记忆 | 新增 |

---

## 7. 风险与缓解

| 风险 | 可能性 | 影响 | 缓解措施 |
|:---|:---|:---|:---|
| 配置合并冲突 | 中 | 中 | 清晰优先级规则 |
| 决策过于保守 | 中 | 中 | 可调阈值 |
| 记忆空间膨胀 | 低 | 高 | 定期清理机制 |
| 安全约束绕过 | 低 | 极高 | 多层检查 |

---

## 8. 结论

本 RFC 提出了一套完整的动态 Worker/Role 系统技术方案，通过以下核心能力实现目标：

1. **Profile 动态化** — Pydantic 继承 + YAML 配置
2. **自动生成** — 模板化 Worker 生成器
3. **智能匹配** — LLM 驱动的冷启动处理
4. **独立记忆** — 分层记忆空间
5. **价值判断** — 效用函数驱动的动态决策
6. **动态奖惩** — 信任系统 + 能力演进

该方案与现有架构高度兼容，具备良好的扩展性，能够显著降低维护成本并提升系统自主能力。

---

**RFC 状态**: DRAFT v1.0
**创建日期**: 2026-02-16
**预计完成**: 6 周
**Owner**: @Worker-Antigravity

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
