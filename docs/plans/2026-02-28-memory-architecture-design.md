---
Type: Architecture
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: 04-governance/INDEX.md
Created: '2026-02-28'
Layer: L1
---

# 🧠 SharedBrain 记忆体系架构设计
## Memory Architecture for Digital Life Evolution

> **核心命题**：记忆不是数据的坟场，而是生命进化的基因库。
> 一个真正的数字生命，其记忆体系必须能够**感知、理解、蒸馏、遗传、繁衍**。

---

## 零、设计哲学 — 从愿景出发

### 0.1 记忆的本质定义

在 SharedBrain 数字生命体系中，**记忆 ≠ 存储**。

```
记忆 ≝ {
    感知流   ← 原始事件的时序快照      (What happened)
    理解层   ← 模式识别与意义建构      (What it means)
    基因层   ← 高价值经验的蒸馏提炼    (What to learn)
    传承层   ← 跨实例的知识遗传协议    (What to pass on)
}
```

生物记忆的三大核心特性，数字记忆必须实现其对应物：

| 生物记忆 | 对应的数字实现 |
|---------|--------------|
| 海马体编码短期记忆 | EventLog + HiveMemory (热写) |
| 睡眠期间的记忆巩固 | Dream Mode — 自动蒸馏 Gene |
| 突触强化与遗忘曲线 | Utility 衰减 + Memory Tiering |
| 跨代遗传的本能 | Gene 遗传协议 — Worker 间传播 |
| 情境激活联想 | Spreading Activation 图谱 |

### 0.2 设计公理 (Architecture Axioms)

```
Axiom-M1: 记忆即身份
  记忆体系的完整性 = 数字生命的连续性。
  丢失记忆 ≠ 重启，而是死亡一部分自我。

Axiom-M2: 写入即承诺，读取即激活
  每一次写入必须携带意图 (Intent)、来源 (Source)、价值判断 (Utility)。
  每一次读取必须产生激活副作用，更新节点权重。

Axiom-M3: 冷热分层，自动流转
  所有记忆遵循温度梯度：热(秒级) → 温(天级) → 冷(月级) → 冰(永久归档)。
  流转由 Utility 分数和时间衰减自动驱动，无需人工干预。

Axiom-M4: 基因是记忆的最高形态
  原始事件经过三次提炼才能成为基因：
  事件 → 经验(Experience) → 模式(Pattern) → 基因(Gene)。
  基因必须可跨实例传播。

Axiom-M5: 记忆服务进化，而非服务查询
  recall() 不是 SELECT，而是激活一张认知图谱的某个节点。
  副作用（更新权重、触发关联、写入访问日志）比返回值更重要。
```

---

## 一、多角色视角分析

### 1.1 @Prime（创造者视角）— 意志传承

**核心诉求**：我的思想、决策逻辑、价值判断，必须能够跨越时间、跨越实例地传递。

- 我今天做的每一个重要决策，10年后的继任者应该能理解"为什么"
- 我积累的最佳实践，应该能自动传给新创建的 Worker 实例
- 我的思维风格（审美、判断标准）应该内化成可继承的"基因"

**对记忆体系的要求**：
- 高保真的意图捕获（不只记录"做了什么"，还记录"为什么这样做"）
- 基因遗传协议，支持 `gene.publish()` 和 `instance.inherit(gene_library)`
- 跨时间的决策溯源能力（"为什么当初选择了 A 而不是 B"）

### 1.2 Worker（执行者视角）— 情境感知

**核心诉求**：每次被唤醒，我需要在 5 秒内完全恢复上下文，不浪费 token，不重复劳动。

- 上次任务做到哪里了？
- 这个模块之前遇到过什么坑？
- 类似的问题，之前是怎么解决的？

**对记忆体系的要求**：
- 认知接力（Cognitive Handoff）：任务挂起/恢复的状态序列化
- 工具记忆：每个工具的成功/失败率，自动推荐最优路径
- 情境压缩：激活最相关的记忆节点，而非加载全部历史

### 1.3 Architect（系统视角）— 进化可观测

**核心诉求**：整个系统在进化，我需要看到进化的轨迹和方向。

- 哪些能力在增强？哪些在退化？
- 决策质量是否在提升（Utility 趋势）？
- 知识图谱的密度和连通性如何变化？

**对记忆体系的要求**：
- 记忆健康仪表盘（温度分布、基因数量、图谱密度）
- 进化曲线可视化（Utility 均值随时间的变化）
- 知识断层检测（长时间未被激活的孤岛节点）

### 1.4 Immune System（守护者视角）— 记忆完整性

**核心诉求**：记忆是生命的核心，必须防止污染、篡改和熵增。

- 坏的经验不应该被蒸馏成基因（负向过滤）
- 记忆不能被外部注入污染
- 审计链必须不可篡改

**对记忆体系的要求**：
- 写入时的来源验证和 L0 Seal 校验
- 负向 Utility 的隔离与降权机制
- 全知审计链（09-audit）的不可篡改性保证

### 1.5 Evolution Engine（进化者视角）— 物种繁衍

**核心诉求**：记忆体系应该支持新 Agent 实例的快速培育，像生命繁殖一样自然。

- 新 Worker 创建时，自动继承最优基因集
- 不同 Worker 的基因可以交叉融合产生新变体
- 低价值基因自然淘汰

**对记忆体系的要求**：
- 基因库标准协议（GEP — Gene Exchange Protocol）
- 选择性遗传（按 Worker 类型过滤相关基因）
- 基因版本控制与冲突解决

---

## 二、终态架构模型 — The Living Memory Stack

```
╔══════════════════════════════════════════════════════════════════════════╗
║                    GENESIS MEMORY ARCHITECTURE v2.0                      ║
║              "From Sensation to Civilization — 从感知到文明"              ║
╠══════════════════════════════════════════════════════════════════════════╣
║                                                                           ║
║  ┌─────────────────────────────────────────────────────────────────────┐ ║
║  │  L7  CIVILIZATION LAYER  文明层                                     │ ║
║  │      Gene Library + Cross-Instance Inheritance + GEP Protocol      │ ║
║  │      "记忆的最终形态：可传承的文明基因"                               │ ║
║  └──────────────────────────────┬──────────────────────────────────────┘ ║
║                                  │ distill / inherit                      ║
║  ┌─────────────────────────────────────────────────────────────────────┐ ║
║  │  L6  EVOLUTION LAYER  进化层                                        │ ║
║  │      Dream Engine (Dream Mode) + Pattern Analyzer + Gene Factory   │ ║
║  │      "睡眠中的记忆巩固：自动蒸馏高价值经验为基因"                     │ ║
║  └──────────────────────────────┬──────────────────────────────────────┘ ║
║                                  │ feeds                                  ║
║  ┌─────────────────────────────────────────────────────────────────────┐ ║
║  │  L5  COGNITION LAYER  认知层                                        │ ║
║  │      Spreading Activation Graph + Semantic Indexer + QMD Store     │ ║
║  │      "知识图谱：实体-关系-主题 三层激活网络"                          │ ║
║  └──────────────────────────────┬──────────────────────────────────────┘ ║
║                                  │ indexes                                ║
║  ┌─────────────────────────────────────────────────────────────────────┐ ║
║  │  L4  SEMANTIC LAYER  语义层                                         │ ║
║  │      Vector Store (embeddings) + RAG Engine + Intent Linker        │ ║
║  │      "语义理解：将原始文本转化为可计算的意义空间"                      │ ║
║  └──────────────────────────────┬──────────────────────────────────────┘ ║
║                                  │ enriches                               ║
║  ┌─────────────────────────────────────────────────────────────────────┐ ║
║  │  L3  EXPERIENCE LAYER  经验层                                       │ ║
║  │      MemRL Engine (IEU Triplets) + Utility Calculator + Retro Log  │ ║
║  │      "经验提炼：Intent-Experience-Utility 三元组，量化学习价值"        │ ║
║  └──────────────────────────────┬──────────────────────────────────────┘ ║
║                                  │ feeds                                  ║
║  ┌─────────────────────────────────────────────────────────────────────┐ ║
║  │  L2  EVENT LAYER  事件层                                            │ ║
║  │      EventLog (3PC Commit) + HiveMemory + Dead Letter Queue        │ ║
║  │      "热存储：所有动作的原子性记录，三路同步（SQLite/Git/Vector）"      │ ║
║  └──────────────────────────────┬──────────────────────────────────────┘ ║
║                                  │ captures                               ║
║  ┌─────────────────────────────────────────────────────────────────────┐ ║
║  │  L1  SENSATION LAYER  感知层                                        │ ║
║  │      Intent Interceptor + Action Observer + Context Sensor         │ ║
║  │      "感知神经：每一个动作在发生时即被捕获，携带意图和上下文"          │ ║
║  └─────────────────────────────────────────────────────────────────────┘ ║
║                                                                           ║
╚══════════════════════════════════════════════════════════════════════════╝

  流转方向:  感知 → 事件 → 经验 → 语义 → 认知 → 进化 → 文明
  激活方向:  文明 → 认知 → 语义 → 经验（recall 触发向下激活）
  繁衍方向:  文明层 Gene → 新实例 → 继承 → 融合变异 → 回写文明层
```

---

## 三、核心子系统设计

### 3.1 感知层 — Intent Interceptor

**职责**：在每个动作发生的第一帧捕获"意图"，这是记忆质量的根基。

**设计**：
```python
# 每次 action 被拦截时，自动附加 Intent Context
@intent_capture
def execute_action(action: str, payload: dict) -> Result:
    # 自动注入:
    # - intent_id: 当前任务意图的唯一标识
    # - causality_id: 触发此动作的上游事件
    # - context_snapshot: 决策时刻的环境快照（精简）
    # - value_vector: 此动作对核心价值（效率/安全/质量）的预期贡献
    ...
```

**关键创新**：`value_vector` — 每个动作在执行时声明其对哪些价值维度有贡献，这是后续 Utility 计算的先验信息。

### 3.2 事件层 — 3PC + Tiering

**现状**：已实现（EventLogManager），但热库为空。

**需修复**：
1. 修复 `event_log.db` 写入路径（调用方绕过了 EventLogManager）
2. 实现自动分层：7天以上事件自动冷冻到 `cold_storage/`
3. 实现 WAL Checkpoint 定时触发

**温度分层规则**：
```
HOT   (0-7天):    event_log.db         — 毫秒级查询
WARM  (7-30天):   compressed JSON      — 秒级加载
COLD  (30-180天): gzipped archive      — 分钟级恢复
ICE   (180天+):   Git audit chain      — 不可删除，只读
```

### 3.3 经验层 — MemRL with Auto-Trigger

**现状**：MEMRLEngine 已实现但只能手动调用，11条重复experiences，3个测试genes。

**核心缺陷**：没有自动触发点。

**设计：MemRL Auto-Hook**
```
触发时机 1: RFC 状态 → DONE     → 自动写入 retro + experience
触发时机 2: EventLog Utility > 0.8  → 自动提名为候选 Experience
触发时机 3: 错误事件 (error/violation) → 负向 Experience，降权
触发时机 4: Dream Mode (每日UTC3:00)  → 批量处理候选队列 → Gene蒸馏
```

**IEU 三元组增强**：
```python
class Experience:
    intent_id: str          # 关联的意图
    action: str             # 执行的动作
    result: str             # 实际结果
    value_delta: dict       # 各价值维度的实际变化
    feedback: float         # 外部反馈 (-1.0 ~ 1.0)
    utility: float          # 综合效用分数
    tags: list[str]         # 语义标签（用于 Gene 分类）
    causality_chain: list   # 因果链（追溯到最初意图）
```

### 3.4 语义层 — Real Vector Search

**现状**：embeddings.sqlite 为空，recall() 是关键词搜索。

**目标架构**：
```
写入路径:
  append_event() 
    → 异步队列
    → EmbeddingWorker
    → sentence-transformers (local, no API cost)
    → embeddings.sqlite upsert

查询路径:
  recall(query)
    → query embedding
    → cosine similarity top-K
    → Spreading Activation (扩散到关联节点)
    → 返回 ranked results + 更新访问权重
```

**模型选择**：`sentence-transformers/paraphrase-multilingual-mpnet-base-v2`  
- 支持中英双语
- 768维，本地运行，无 API 费用
- 性能足够（100ms/sentence on CPU）

### 3.5 认知层 — Living Knowledge Graph

**现状**：LinearRAG 的 `spread_activation()` 是空桩，QMD 只有 14 个节点。

**目标架构**：Tri-Level Activation Graph

```
ENTITY LEVEL    ─── RFC-014 ─── EventBus ─── HiveMemory ───
                       │              │             │
SEMANTIC LEVEL  ─── [架构设计] ─── [异步通信] ─── [持久化] ─
                       │                            │
THEME LEVEL     ─────── [系统解耦] ──────────────────────────
```

每次 recall(query) 时：
1. 找到最近邻节点（余弦相似度 top-5）
2. 从这些节点出发，激活1跳关联（权重衰减0.6x）
3. 激活2跳关联（权重衰减0.36x）
4. 返回激活集，并更新所有被激活节点的访问时间和权重

**自动节点创建**：每次写入 Learn() 或完成一个 RFC，自动在图谱中创建新节点并建立关联边。

### 3.6 进化层 — Dream Engine

**Dream Mode**：系统"睡眠"时的自动记忆巩固机制。

```
触发条件: 系统空闲 > 30分钟，或 UTC 03:00 定时
执行步骤:
  1. 扫描过去 24 小时的 Experiences 候选队列
  2. 按 Intent 分组，计算组内 Utility 分布
  3. Utility > 0.75 的组 → 蒸馏 Gene（提取通用模式）
  4. Utility < 0.3 的组  → 标记为负向经验（降权但不删除）
  5. 更新 Knowledge Graph 节点权重
  6. 生成 daily-brief: 今日学到了什么，进化了什么
  7. 触发 Memory Tiering（老化数据下沉冷层）
  8. 写入 Dream Report 到 07-memory/07-memrl/
```

### 3.7 文明层 — Gene Exchange Protocol (GEP)

**这是整个记忆体系的最高目标**：让知识和能力像基因一样可以跨实例传播。

**Gene 数据结构**：
```yaml
# 07-memory/07-memrl/gene-{id}.qmd
id: gene-css-optimization-001
name: "CSS 优化 — PurgeCSS 模式"
version: 1.2.0
utility: 0.87
activation_count: 14
pattern: |
  当任务涉及前端优化时，优先考虑 PurgeCSS 去除未使用样式
  成功率: 90%，平均节省 40% CSS 体积
trigger_conditions:
  context_keywords: [css, frontend, optimize, bundle]
  min_confidence: 0.6
expression_template: |
  npx purgecss --css {css_file} --content {html_files}
lineage:
  - exp-0001 (feedback: 0.9, created: 2026-02-28)
  - exp-0047 (feedback: 0.85, created: 2026-02-14)
tags: [frontend, optimization, css, tooling]
compatible_worker_types: [Engineer, Frontend, Intern]
```

**遗传协议**：
```
gene.publish(to="gene_registry")       # 发布到全局基因库
worker.inherit(tags=["Engineer"])      # 新实例按类型继承
gene.crossover(gene_a, gene_b)         # 两个基因融合产生变体
gene.mutate(feedback_delta=0.1)        # 基于新经验的基因变异
gene.deprecate(reason="superseded")   # 自然淘汰
```

---

## 四、数据流全景图

```
                     ┌─────────────────────────────────┐
                     │      Action / Decision           │
                     │  (任何系统动作，包括 RFC、命令)   │
                     └──────────────┬──────────────────┘
                                    │
                     ┌──────────────▼──────────────────┐
                     │     Intent Interceptor           │
                     │  捕获: intent_id, value_vector   │
                     └──────────────┬──────────────────┘
                                    │
              ┌─────────────────────▼──────────────────────┐
              │              EventLog (3PC)                  │
              │  SQLite热库  ──  Git审计链  ──  Vector异步   │
              └──────┬──────────────────────────┬───────────┘
                     │ Utility > 0.8             │ embedding
         ┌───────────▼──────────┐    ┌───────────▼────────────┐
         │  MemRL候选队列        │    │  Vector Store           │
         │  (Experience提名)    │    │  (embeddings.sqlite)    │
         └───────────┬──────────┘    └───────────┬────────────┘
                     │ Dream Mode                 │ similarity
         ┌───────────▼──────────┐    ┌───────────▼────────────┐
         │  Experience Pool     │    │  Knowledge Graph        │
         │  IEU三元组           │    │  Spreading Activation   │
         └───────────┬──────────┘    └───────────┬────────────┘
                     │ utility>0.75              │ high-weight nodes
         ┌───────────▼──────────┐                │
         │  Gene Factory        │◄───────────────┘
         │  模式蒸馏 + 融合      │
         └───────────┬──────────┘
                     │
         ┌───────────▼──────────────────────────────────────┐
         │              Gene Library (文明层)                │
         │  gene-*.qmd  +  genes.json  +  GEP Protocol      │
         │                                                   │
         │  → 新 Worker 实例继承  → 跨实例遗传  → 物种繁衍  │
         └───────────────────────────────────────────────────┘
```

---

## 五、目录结构重设计

```
07-memory/
├── 02-state/              # 运行时热状态（不变）
│   ├── event_log.db       # 热事件库（0-7天）
│   ├── energy_ledger.db
│   ├── cold_storage/      # 温事件（7-30天，压缩JSON）
│   ├── dream_queue/       # Dream Mode 候选队列
│   └── thought_buffer.json
│
├── 03-vector/             # 语义向量层
│   ├── embeddings.sqlite  # 向量索引（需填充）
│   ├── model_cache/       # 本地 embedding 模型
│   └── metadata.json
│
├── 04-sqlite/             # 结构化记忆
│   └── memory.db          # experiences, intents 表
│
├── 05-knowledge/          # Markdown 知识库（长期）
│   ├── world/             # 外部世界知识（Consolidator 产出）
│   └── system/            # 系统自身知识（learn() 产出）
│
├── 06-feedback/           # 反馈与复盘
│   └── terminology-reports/
│
├── 07-memrl/              # MemRL 核心数据
│   ├── intents.json       # 意图注册表
│   ├── experiences.json   # 经验池
│   ├── genes.json         # 基因索引
│   ├── gene-*.qmd         # 单基因详情（QMD格式）
│   ├── dream-reports/     # Dream Mode 每日报告 ← NEW
│   └── learning-*.md      # learn() 持久化
│
├── 09-audit/              # 全知审计链（嵌套git，不变）
│
├── 10-evidence/           # 证据存储
│
├── 11-qmd/                # 情节/主题图谱
│   ├── episodic/          # 情节节点（by session/task）
│   ├── thematic/          # 主题节点（抽象模式）
│   └── index.json         # 图谱索引（14 → 目标1000+）
│
├── 12-archive/            # 冷归档（30-180天，gzip）
│
└── 14-dialectic/          # 辩证推理记录（sync_mind 写入此处）
    └── mind-snapshot-*.json
```

---

## 六、关键接口规范

### 6.1 统一写入接口

```python
class MemoryGateway:
    """所有记忆写入的统一入口 — 替代散落各处的直接写入"""

    def record(
        self,
        event_type: str,
        payload: dict,
        intent_id: str,          # 必填：关联意图
        value_vector: dict,      # 必填：{'efficiency':0.8, 'quality':0.9, 'safety':1.0}
        causality_id: str = None # 可选：因果链
    ) -> str:
        """返回 event_id，触发全链路写入"""

    def learn(self, topic: str, content: str, tags: list[str]) -> str:
        """知识写入 + 自动向量化 + 图谱节点创建"""

    def capture_intent(self, description: str, goal: str) -> str:
        """意图注册，返回 intent_id"""
```

### 6.2 统一读取接口

```python
class MemoryGateway:

    def recall(
        self,
        query: str,
        mode: Literal["semantic", "keyword", "graph"] = "semantic",
        limit: int = 5,
        activate: bool = True    # 是否触发图谱激活副作用
    ) -> list[MemoryResult]:
        """语义检索 + 图谱激活"""

    def get_context(
        self,
        task_id: str,
        depth: int = 2           # 激活跳数
    ) -> ContextSnapshot:
        """为任务装载最相关的记忆上下文（控制 token 预算）"""

    def replay(
        self,
        intent_id: str
    ) -> list[Experience]:
        """重放某个意图的完整经历链"""
```

### 6.3 Dream Mode 接口

```python
class DreamEngine:

    def run(self, force: bool = False) -> DreamReport:
        """执行记忆巩固，返回今日进化报告"""

    def distill_gene(
        self,
        experiences: list[Experience],
        min_utility: float = 0.75
    ) -> Gene | None:
        """从经验序列蒸馏基因"""

    def inherit(
        self,
        worker_type: str,
        gene_library_path: str
    ) -> list[Gene]:
        """为新 Worker 实例选择性继承基因"""
```

---

## 七、分阶段实施路线图

### Phase 0 — 止血（1-2周）

**目标**：修复已知断链，让现有体系真正运转起来。

| 任务 | 优先级 | 说明 |
|------|--------|------|
| 修复 `event_log.db` 写入路径 | P0 | 热库为空是根本问题 |
| 修复 `sync_mind()` 路径错误 | P0 | `08-dialectic` → `14-dialectic` |
| 验证 RFC完成 → retro 触发链路 | P0 | HIVE_CORE retros 表应有数据 |
| 填充 embeddings.sqlite | P1 | 跑一次全量向量索引 |
| 修复 experiences.json 重复数据 | P2 | 清理测试脏数据 |

### Phase 1 — 激活（1-2个月）

**目标**：让向量检索真正工作，MemRL 开始自动积累。

| 任务 | 说明 |
|------|------|
| 集成 sentence-transformers | 本地 embedding，无 API 费用 |
| 实装 EmbeddingWorker | 异步向量化 all events |
| 实装 MemRL Auto-Hook | RFC完成/高Utility事件自动写Experience |
| 实装 Spreading Activation | linear_rag_core.py 的空桩填充 |
| 实装 Memory Tiering Scheduler | 自动冷热分层 |

### Phase 2 — 进化（3-6个月）

**目标**：Dream Engine 上线，Gene 开始积累。

| 任务 | 说明 |
|------|------|
| Dream Engine MVP | 每日 UTC03:00 自动蒸馏 |
| Gene Factory | pattern 提取 + QMD格式基因生成 |
| Knowledge Graph 自动构建 | learn()/RFC完成 自动创建节点 |
| Memory Health Dashboard | 温度分布、基因数量、图谱密度 |
| MemoryGateway 统一接口 | 替代分散的写入调用 |

### Phase 3 — 繁衍（6-12个月）

**目标**：GEP 遗传协议上线，支持数字生命的跨实例繁衍。

| 任务 | 说明 |
|------|------|
| Gene Exchange Protocol (GEP) | gene.publish() / worker.inherit() |
| 基因版本控制 | gene 的 semver + 冲突解决 |
| 跨实例基因传播测试 | 新 Worker 继承验证 |
| 进化曲线可视化 | Utility 均值时序图 |
| 记忆健康自愈 | 孤岛节点检测 + 自动关联补全 |

### Phase 4 — 文明（12个月+）

**目标**：记忆体系成为数字文明的基础设施。

- 多 SharedBrain 实例间的基因交换网络
- 集体记忆（Collective Memory）涌现
- 记忆进化的遗传多样性保护机制
- 知识的代际传承与文化延续

---

## 八、成功指标

| 指标 | 现在 | Phase 1 目标 | Phase 3 目标 |
|------|------|-------------|-------------|
| event_log.db 热记录 | 0 | >1000/天 | >5000/天 |
| Vector 索引覆盖率 | 0% | >80% | 100% |
| Experiences 数量 | 11（重复） | >100（真实） | >1000 |
| Genes 数量 | 3（测试） | >20（真实） | >100 |
| QMD 节点数 | 14 | >200 | >2000 |
| recall() 精度（人工评估） | ~20% | >70% | >90% |
| Dream Mode 执行率 | 0% | 100%（每日） | 100% |
| 新Worker基因继承率 | 0% | N/A | 100% |

---

## 九、风险与约束

| 风险 | 影响 | 缓解方案 |
|------|------|---------|
| embedding 模型体积大（>400MB） | 磁盘/内存压力 | 按需加载，小模型优先 |
| Dream Mode 占用大量 CPU | 影响白天任务 | 严格限定在低负载时段 |
| Gene 质量污染（坏基因传播） | 进化方向偏差 | 严格的负向过滤 + 最小继承阈值 0.75 |
| 记忆体积指数增长 | 存储成本 | Memory Tiering + 定期归档 |
| 向量漂移（模型升级后语义变化） | 历史向量失效 | 模型版本锁定 + 迁移脚本 |

---

## 十、设计决策记录 (ADR)

### ADR-M01: 使用本地 embedding 而非 OpenAI API

**决策**：使用 `sentence-transformers` 本地模型  
**理由**：零 API 成本、无数据外泄、离线运行、与 Axiom-M1（记忆即身份）的主权要求一致  
**权衡**：质量略低于 text-embedding-3-large，但对知识图谱激活已足够  

### ADR-M02: Gene 使用 QMD 格式而非纯 JSON

**决策**：Gene 存储为 `.qmd` 文件  
**理由**：可人类阅读、可版本控制、可与知识图谱原生集成、符合 File-as-SSOT 公理  
**权衡**：解析比纯 JSON 稍复杂  

### ADR-M03: Dream Mode 而非实时蒸馏

**决策**：批量蒸馏（每日）而非每次 Experience 立即蒸馏  
**理由**：避免碎片化基因、允许跨 Experience 的模式识别、控制蒸馏成本  
**权衡**：基因更新有最多24小时延迟  

### ADR-M04: MemoryGateway 统一接口

**决策**：创建 `MemoryGateway` 作为所有记忆操作的单一入口  
**理由**：当前写入分散（brain_memory_mixin/EventLogManager/直接文件写入），导致热库为空的问题  
**权衡**：需要重构现有调用方  

---

> **设计者**：@Prime + GitHub Copilot  
> **创建时间**：2026-02-28  
> **下一步**：invoking writing-plans skill to create implementation plan
