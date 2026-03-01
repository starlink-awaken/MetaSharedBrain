---
Type: Knowledge
Status: ACTIVE
Version: 1.0
Owner: '@Prime'
Created: 2026-02-18
Layer: L4
---

## 0. 形式化摘要 ≝

```
Document(INDEX) ⊢ Integrated
```

# Module Design & Implementation

SharedBrain 采用模块化设计，每个核心组件独立且紧密集成。

## 1. Systems Layer (系统层) - 02-systems

### [Governance (治理)](../../../../../README.md)
- **Design**: 基于宪法的代码约束，实现自治与合规。
- **Core Components**:
  - `InSituGovernor`: 宪法解释器与执行器。
  - `HealthManager`: 系统健康状态监控。

### [Perception (感知)](../../../../../README.md)
- **Design**: 多模态输入处理，构建系统的环境认知。
- **Core Components**:
  - `Argus`: 视觉与文本信息的提取与分析。
  - `PerceptionFilter`: 输入数据的预处理与过滤。

### [Reasoning (推理)](../../../../../README.md)
- **Design**: 混合式推理引擎，结合逻辑规则与 AI 模型。
- **Core Components**:
  - `HybridCortex`: 核心推理调度器。
  - `MetaReasoning`: 负责反思与策略优化。
  - `GenesisCortex`: 生成式内容引擎。

### [Action (行动)](../../../../../README.md)
- **Design**: 高效的执行层，连接内部决策与外部世界。
- **Core Components**:
  - `Reflex`: 快速响应模块。
  - `NeuralLink`: 外部系统交互接口。

### [Memory (记忆)](../../../../../README.md)
- **Design**: 分层存储与检索机制，模拟人类记忆模型。
- **Core Components**:
  - `Mnemosyne`: 核心记忆管理引擎。
  - `ContextManager`: 上下文窗口调度。

### [Security (安全)](../../../../../README.md)
- **Design**: 防御性编程与主动安全机制。
- **Core Components**:
  - `Antibody`: 异常检测与防御系统。
  - `SecurityProtocol`: 权限控制与审计。

### [Time (时间)](../../../../../README.md)
- **Design**: 时间感知与调度，遵循 Rule-T。
- **Core Components**:
  - `Cronos`: 时间轮与定时任务管理。

### [UI (界面)](../../../../../README.md)
- **Design**: 直观的交互界面与可视化展示。
- **Core Components**:
  - `Dashboard`: 系统状态仪表盘。
  - `CLI`: 命令行交互工具。

### [Skills (技能)](../../../../../README.md)
- **Design**: 可扩展的技能插件机制。
- **Core Components**:
  - `SkillForge`: 技能注册与管理。
  - `PAO`: 项目与任务编排。

### [Meta (元数据)](../../../../../README.md)
- **Design**: 系统的自我描述与配置。
- **Core Components**:
  - `Matrix`: 系统元数据存储。
  - `Pantheon`: 全局常量与配置。

## 2. Core Layer (核心层) - 03-core
- **Design**: 基础类型与工具库，为上层模块提供支撑。
- **Core Components**:
  - `SystemLoader`: 统一的模块加载机制。
  - `BaseTypes`: 基础数据结构与类型定义。

## 3. Implementation Details (实现细节)
每个模块均包含详细的设计文档与 API 说明，请参考对应目录下的 README.md。
模块间通过松耦合接口交互，支持独立演进与测试。

### 深入技术实现
更多关于核心机制（如治理引擎拦截流、内存架构、系统加载器原理）的详细技术文档，请参阅：
- **[Technical Implementation](./implementation.md)**: 深度解析 In-Situ Governor, System Loader 与 Neural Loop 的代码实现。