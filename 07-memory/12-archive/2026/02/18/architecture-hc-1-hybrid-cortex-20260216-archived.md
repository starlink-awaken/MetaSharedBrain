---
Type: Architecture Design
Status: DRAFT
Version: '0.1'
Owner: '@Architect-Kiro'
Authority: 02-heaven/05-fabrication/architecture.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L4
Constraint: REQUIRED
References:
- 08-infrastructure/02-systems/cortex/cortex.py
- 08-infrastructure/02-systems/cortex/hybrid/router.py
- 08-infrastructure/02-systems/cortex/hybrid/adapter.py
- 08-infrastructure/02-systems/mnemosyne/refinery.py
- 06-context/30-areas/rfc/active/rfc--synapse-v2--20260215.md
---
## 0. 形式化摘要 ≝

```
Architecture hc 1 hybrid cortex 20260216 archived ≝ { ... }
```



# Architecture Design: HC-1 Hybrid Cortex Architecture

## 0. 形式化摘要

```
HC-1 ≝ HybridCortex{
  AdaptiveLayer{L0-L4},
  ModelRouter,
  MemoryIntegration,
  ContextPipeline
}
∀layer ∈ L0-L4: supports(layer) ∧ integrates(memory)
```

---

## 1. 设计背景与问题陈述

### 1.1 现有基础设施

| 组件 | 层级 | 职责 | 状态 |
| :--- | :--- | :--- | :--- |
| **Matrix 2.0** | L3-L4 | 感知层，扫描 schema/rules/lexicon | ✅ Active |
| **Cortex** | L3 | 思考层，统一的 Sense-Think-Act 循环 | ✅ Active |
| **Mnemosyne 2.0** | L3-L4 | 记忆层，Refinery 精炼 + Shards 分片 | ✅ Active |
| **Hybrid Router** | L4 | 路由决策，基于隐私/复杂度选择模型 | ⚠️ Prototype |
| **Synapse v2** | L2-L3 | 知识图谱编译与检索 | ✅ Active |

### 1.2 问题定义

**核心问题**: 当前 Cortex 架构缺乏**分层推理能力**和**记忆整合机制**。

具体表现为：
1. **推理模式单一**: 所有任务使用相同的处理流程，无法根据任务复杂度自适应
2. **记忆割裂**: Mnemosyne 的记忆与 Cortex 的推理没有深度整合
3. **模型选择粗糙**: 当前 Router 仅基于关键词匹配，缺乏上下文感知能力
4. **上下文传递缺失**: 推理过程中无法有效利用历史上下文

### 1.3 设计目标

| 目标 | 约束 | 优先级 |
| :--- | :--- | :--- |
| L0-L4 分层推理 | 每层独立可扩展 | P0 |
| 记忆整合 | 与 Mnemosyne 2.0 无缝集成 | P0 |
| 自适应路由 | 基于上下文 + 复杂度 + 隐私 | P1 |
| 上下文管道 | 跨层上下文传递与保持 | P1 |

---

## 2. 架构设计

### 2.1 分层架构总览

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        HC-1 Hybrid Cortex Architecture                       │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  L4 ┌─────────────────────────────────────────────────────────────────┐     │
│      │              Context Pipeline (上下文管道)                       │     │
│      │  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐   │     │
│      │  │ Short-term  │→ │ Working     │→ │ Long-term Bridge    │   │     │
│      │  │ Memory      │  │ Context     │  │                     │   │     │
│      │  └─────────────┘  └─────────────┘  └─────────────────────┘   │     │
│      └─────────────────────────────────────────────────────────────────┘     │
│                                     ↓                                       │
│  L3 ┌─────────────────────────────────────────────────────────────────┐     │
│      │              Adaptive Reasoning Layer (自适应推理层)            │     │
│      │  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐   │     │
│      │  │ Intuition   │  │ Analysis    │  │ Synthesis           │   │     │
│      │  │ (L0-Heavy)  │  │ (L1-Heavy)  │  │ (L2-Heavy)          │   │     │
│      │  └─────────────┘  └─────────────┘  └─────────────────────┘   │     │
│      └─────────────────────────────────────────────────────────────────┘     │
│                                     ↓                                       │
│  L2 ┌─────────────────────────────────────────────────────────────────┐     │
│      │              Memory Integration Layer (记忆整合层)              │     │
│      │  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐   │     │
│      │  │ Mnemosyne   │  │ Synapse     │  │ Context             │   │     │
│      │  │ Bridge      │  │ Retrieval   │  │ Builder             │   │     │
│      │  └─────────────┘  └─────────────┘  └─────────────────────┘   │     │
│      └─────────────────────────────────────────────────────────────────┘     │
│                                     ↓                                       │
│  L1 ┌─────────────────────────────────────────────────────────────────┐     │
│      │              Model Router Layer (模型路由层)                     │     │
│      │  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐   │     │
│      │  │ Privacy     │  │ Complexity  │  │ Cost/Latency       │   │     │
│      │  │ Classifier  │  │ Analyzer    │  │ Optimizer          │   │     │
│      │  └─────────────┘  └─────────────┘  └─────────────────────┘   │     │
│      └─────────────────────────────────────────────────────────────────┘     │
│                                     ↓                                       │
│  L0 ┌─────────────────────────────────────────────────────────────────┐     │
│      │              Adapter Abstraction Layer (适配器抽象层)           │     │
│      │  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐   │     │
│      │  │ Ollama      │  │ Gemini      │  │ Claude              │   │     │
│      │  │ Adapter     │  │ Adapter     │  │ Adapter            │   │     │
│      │  └─────────────┘  └─────────────┘  └─────────────────────┘   │     │
│      └─────────────────────────────────────────────────────────────────┘     │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 2.2 各层详细设计

#### L0: Adapter Abstraction Layer (适配器抽象层)

**职责**: 统一不同模型的接口，屏蔽 API 差异

**设计原则**:
- **单一职责**: 每个 Adapter 只负责一种模型
- **开闭原则**: 新增模型只需添加新 Adapter，无需修改上层

**接口定义**:
```python
class ModelAdapter(ABC):
    @abstractmethod
    def complete(self, prompt: str, context: Context) -> Response:
        """同步完成"""
        pass

    @abstractmethod
    async def complete_stream(self, prompt: str, context: Context) -> AsyncIterator[str]:
        """流式完成"""
        pass

    @abstractmethod
    def get_metadata(self) -> ModelMetadata:
        """返回模型元信息"""
        pass

    @property
    def capabilities(self) -> ModelCapabilities:
        """返回模型能力集"""
        pass
```

**现有实现**:
- `OllamaAdapter`: 本地小模型 (Llama3-8B)
- `GeminiAdapter`: 云端大模型
- `ClaudeAdapter`: (待实现)

**扩展点**:
- 新增模型只需实现 `ModelAdapter` 接口

---

#### L1: Model Router Layer (模型路由层)

**职责**: 基于多维度决策选择最佳模型

**路由策略**:
```
路由决策 = f(privacy_score, complexity_score, cost_weight, latency_weight, context_quality)

决策矩阵:
┌─────────────────┬──────────┬─────────┬──────────┬────────────┐
│ 任务类型        │ 隐私     │ 复杂度  │ 延迟     │ 首选模型   │
├─────────────────┼──────────┼─────────┼──────────┼────────────┤
│ 敏感数据处理    │ HIGH     │ ANY     │ ANY      │ LOCAL      │
│ 复杂推理        │ LOW      │ HIGH    │ MEDIUM   │ CLOUD      │
│ 实时交互        │ ANY      │ LOW     │ HIGH     │ LOCAL      │
│ 批量生成        │ LOW      │ ANY     │ LOW      │ CLOUD      │
│ 知识检索        │ ANY      │ MEDIUM  │ MEDIUM   │ LOCAL      │
└─────────────────┴──────────┴─────────┴──────────┴────────────┘
```

**核心组件**:
```python
class ModelRouter:
    def __init__(self):
        self.privacy_classifier = PrivacyClassifier()
        self.complexity_analyzer = ComplexityAnalyzer()
        self.cost_optimizer = CostLatencyOptimizer()

    def route(self, prompt: str, context: Context) -> ModelAdapter:
        # 多维度评分
        privacy_score = self.privacy_classifier.classify(prompt)
        complexity_score = self.complexity_analyzer.analyze(prompt)
        cost_latency = self.cost_optimizer.calculate(context)

        # 决策
        return self._decide(privacy_score, complexity_score, cost_latency)
```

**增强点** (相比现有实现):
1. **上下文感知**: 考虑历史交互质量
2. **学习能力**: 根据任务成功率调整路由策略
3. **回退机制**: 主模型失败时自动切换到备选模型

---

#### L2: Memory Integration Layer (记忆整合层)

**职责**: 连接 Mnemosyne 记忆系统与推理引擎

**核心组件**:
```
┌────────────────────────────────────────────────────────────┐
│              Memory Integration Architecture               │
├────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────────────┐      ┌──────────────────┐          │
│  │  Mnemosyne       │      │  Synapse         │          │
│  │  Bridge          │      │  Retrieval       │          │
│  │                  │      │                  │          │
│  │  - Refinery API  │←────→│  - Graph Query  │          │
│  │  - Shard Manager │      │  - Profile Match│          │
│  └────────┬─────────┘      └────────┬─────────┘          │
│           │                          │                    │
│           └──────────┬───────────────┘                    │
│                      ↓                                     │
│           ┌──────────────────┐                            │
│           │  Context         │                            │
│           │  Builder         │                            │
│           │                  │                            │
│           │  - History       │                            │
│           │  - Relevance     │                            │
│           │  - Priority       │                            │
│           └──────────────────┘                            │
│                      ↓                                     │
│           ┌──────────────────┐                            │
│           │  Memory          │                            │
│           │  Integration     │                            │
│           │  Pipeline        │                            │
│           └──────────────────┘                            │
│                                                             │
└────────────────────────────────────────────────────────────┘
```

**接口设计**:
```python
class MemoryIntegrationLayer:
    def __init__(self, root_dir: str):
        self.mnemosyne = Refinery(root_dir)
        self.synapse = SynapseRetriever()
        self.context_builder = ContextBuilder()

    def get_relevant_context(self, query: str, session: Session) -> Context:
        # 1. 从 Synapse 检索相关知识
        knowledge = self.synapse.retrieve(query)

        # 2. 从 Mnemosyne 获取历史交互
        history = self.mnemosyne.get_history(session)

        # 3. 构建上下文
        return self.context_builder.build(query, knowledge, history)
```

---

#### L3: Adaptive Reasoning Layer (自适应推理层)

**职责**: 根据任务复杂度选择推理模式

**推理模式**:
```
┌─────────────────────────────────────────────────────────────┐
│              Adaptive Reasoning Modes                        │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Mode: Intuition (直觉模式)                                  │
│  ┌─────────────────────────────────────────────────────┐    │
│  │ Trigger: L0 任务, 简单查询, 快速响应                │    │
│  │ Model: LOCAL (Ollama)                               │    │
│  │ Context: Minimal (< 5KB)                           │    │
│  │ Example: "总结这段文字", "格式化输出"               │    │
│  └─────────────────────────────────────────────────────┘    │
│                                                              │
│  Mode: Analysis (分析模式)                                  │
│  ┌─────────────────────────────────────────────────────┐    │
│  │ Trigger: L1-L2 任务, 需要推理, 多步骤               │    │
│  │ Model: CLOUD (Gemini/Claude)                        │    │
│  │ Context: Medium (5-50KB)                           │    │
│  │ Example: "分析这段代码的问题", "比较A和B"          │    │
│  └─────────────────────────────────────────────────────┘    │
│                                                              │
│  Mode: Synthesis (综合模式)                                  │
│  ┌─────────────────────────────────────────────────────┐    │
│  │ Trigger: L2-L3 任务, 复杂推理, 创意生成             │    │
│  │ Model: CLOUD (Claude)                               │    │
│  │ Context: Full (50KB+)                              │    │
│  │ Example: "设计一个架构", "创建 RFC"                │    │
│  └─────────────────────────────────────────────────────┘    │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

**自适应决策**:
```python
class ReasoningLayer:
    def __init__(self):
        self.modes = {
            'intuition': IntuitionReasoner(),
            'analysis': AnalysisReasoner(),
            'synthesis': SynthesisReasoner()
        }

    def select_mode(self, task: Task, context: Context) -> ReasoningMode:
        complexity = self._assess_complexity(task)
        context_size = context.estimate_size()

        if complexity < 0.3 and context_size < 5KB:
            return self.modes['intuition']
        elif complexity < 0.7:
            return self.modes['analysis']
        else:
            return self.modes['synthesis']
```

---

#### L4: Context Pipeline (上下文管道)

**职责**: 管理短期记忆、工作记忆和长期记忆的桥梁

**架构**:
```
┌─────────────────────────────────────────────────────────────┐
│              Context Pipeline Architecture                   │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Input: User Prompt + Session State                         │
│                                                              │
│  ┌─────────────────────────────────────────────────────┐    │
│  │  Stage 1: Short-term Memory (STM)                  │    │
│  │  - 最近 N 轮对话 (N=5)                              │    │
│  │  - 当前任务状态                                      │    │
│  │  - 临时变量                                         │    │
│  └─────────────────────────────────────────────────────┘    │
│                         ↓                                    │
│  ┌─────────────────────────────────────────────────────┐    │
│  │  Stage 2: Working Context (WC)                     │    │
│  │  - 相关知识片段 (from Synapse)                     │    │
│  │  - 历史模式 (from Mnemosyne)                       │    │
│  │  - 任务目标                                         │    │
│  └─────────────────────────────────────────────────────┘    │
│                         ↓                                    │
│  ┌─────────────────────────────────────────────────────┐    │
│  │  Stage 3: Long-term Bridge (LTB)                   │    │
│  │  - 系统级上下文 (SOUL.md, AGENTS.md)               │    │
│  │  - 角色上下文 (当前 Worker 身份)                    │    │
│  │  - 协议上下文 (活跃 RFC, 任务状态)                  │    │
│  └─────────────────────────────────────────────────────┘    │
│                         ↓                                    │
│  Output: Consolidated Context                               │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## 3. 与现有系统的集成

### 3.1 与 Cortex 的集成

```python
class HybridCortex(Cortex):
    def __init__(self, root_dir: str = ROOT_DIR):
        super().__init__(root_dir)

        # 新增 HC-1 组件
        self.adapter_layer = AdapterLayer()
        self.router = ModelRouter()
        self.memory_layer = MemoryIntegrationLayer(root_dir)
        self.reasoning_layer = AdaptiveReasoningLayer()
        self.context_pipeline = ContextPipeline()

    def think(self):
        # 使用新的分层推理
        mode = self.reasoning_layer.select_mode(self.current_task, self.context)
        result = mode.execute(self.current_task, self.context)
        return result
```

### 3.2 与 Mnemosyne 2.0 的集成

- **记忆检索**: 通过 `MemoryIntegrationLayer` 调用 `Refinery`
- **记忆存储**: 推理结果自动写入 `Mnemosyne Shards`
- **上下文保持**: 跨会话记忆通过 `ContextPipeline` 传递

### 3.3 与 Synapse v2 的集成

- **知识检索**: 通过 `SynapseRetriever` 获取相关文档
- **上下文锚点**: 推理结果自动生成语义锚点
- **链接维护**: 推理过程中发现的引用自动记录

---

## 4. 实现计划

### Phase 1: 基础架构 (Week 1)

- [ ] 定义 `ModelAdapter` 接口规范
- [ ] 实现 `OllamaAdapter`, `GeminiAdapter`, `ClaudeAdapter`
- [ ] 增强 `ModelRouter` 支持多维度决策

### Phase 2: 记忆整合 (Week 2)

- [ ] 实现 `MemoryIntegrationLayer`
- [ ] 集成 Mnemosyne Refinery API
- [ ] 集成 Synapse Retrieval API

### Phase 3: 自适应推理 (Week 3)

- [ ] 实现 `AdaptiveReasoningLayer`
- [ ] 定义三种推理模式
- [ ] 实现自动模式选择

### Phase 4: 上下文管道 (Week 4)

- [ ] 实现 `ContextPipeline`
- [ ] 定义 STM/WC/LTB 存储
- [ ] 实现上下文压缩与优先级排序

---

## 5. 验收标准

| ID | 标准 | 验证方法 |
| :--- | :--- | :--- |
| M-1 | 支持 L0-L4 全部分层 | 代码审查 |
| M-2 | Router 决策准确率 > 80% | A/B 测试 |
| M-3 | 记忆检索延迟 < 500ms | 性能测试 |
| M-4 | 三种推理模式可切换 | 功能测试 |
| M-5 | 上下文管道正确整合三层记忆 | 集成测试 |
| M-6 | 与现有 Cortex 兼容 | 回归测试 |

---

## 6. 风险评估

| 风险 | 影响 | 缓解措施 |
| :--- | :--- | :--- |
| 模型 API 变更 | 中 | Adapter 抽象层隔离变化 |
| 记忆膨胀 | 高 | 上下文压缩 + 优先级丢弃 |
| 路由决策失误 | 中 | 回退机制 + 人工干预入口 |
| 性能瓶颈 | 高 | 分层缓存 + 异步处理 |

---

## 7. 附录

### 7.1 相关文件

- `08-infrastructure/02-systems/cortex/cortex.py` - 现有 Cortex
- `08-infrastructure/02-systems/cortex/hybrid/router.py` - 现有路由
- `08-infrastructure/02-systems/cortex/hybrid/adapter.py` - 现有适配器
- `08-infrastructure/02-systems/mnemosyne/refinery.py` - Mnemosyne
- `10-support/01-scripts/synapse.py` - Synapse v2

### 7.2 设计原则引用

- **KISS**: 每层职责单一，避免过度设计
- **YAGNI**: 仅实现当前所需功能
- **DRY**: 通用逻辑抽象到共享组件

---

*HC-1 Architecture — 分层推理，记忆整合，自适应智能。*

_— @Architect-Kiro, 2026-02-16_


---

## 🗂️ Consolidation Record

**Archived:** 2026-02-18T12:49:09.189128
**Insights Extracted:** 10
**L0 Rules Applied:** 7

### Rules Applied
- coherence_principle
- hierarchy_law
- parsimony_law
- L0_ethics-law
- L0_coverage-law
- L0_meta-rules
- L0_governance-law
