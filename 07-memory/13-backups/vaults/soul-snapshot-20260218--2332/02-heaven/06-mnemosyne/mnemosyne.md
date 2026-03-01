---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 02-heaven/INDEX.md
Updated: '2026-02-14'
Source: "\u501F\u9274 Agent \u8BB0\u5FC6\u6280\u672F + MemSkill + Beads + memU"
Created: 2026-02-15
Layer: L4
Constraint: SEALED
Type: Knowledge
---
## 0. 形式化摘要 ≝

```
Mnemosyne ≝ { ... }
```





---


# L0 记忆本体论 (Mnemosyne)


---

## 形式化摘要 ≝

```
Mnemosyne : L0_Element
内涵  ≝ {M0_会话, M1_短期, M2_长期, M3_核心, M4_自进化}
外延  ≝ {m | m ∈ Memory ∧ persists(m) ∧ retrievable(m) ∧ evolvable(m)}
公理  ≝
    (MN-1) Memory ≝ {M0, M1, M2, M3, M4}
    (MN-2) ∀t ∈ Time: current(t) → M0(t)
    (MN-3) □(retrievable ∧ forgettable)
    (MN-4) M4 ≝ {Controller, Executor, Designer}
依赖  ⊣ {L-1/Cognition, L-1/Mnemosyne, L-1/Dynamics}
衍化  ⊢ {Protocols, Standards}
约束  🟠 STRICT
```

---

## 约束层级 🟠

> **本文件约束**: 🟠 STRICT — 必须遵守
>
> 记忆系统是智能的基础设施，必须与 L-1 Cognition 保持形式化一致。

### L-1 映射

| L-1维度        | 映射内容                      |
| :------------- | :---------------------------- |
| **Mnemosyne**  | 记忆本体 — M0/M1/M2/M3/M4层级 |
| **Cognition**  | 记忆是认知的基础              |
| **Chronotope** | 时间与记忆的关系              |
| **Dynamics**   | M4自进化 — 动态演化           |

---

## 1. 记忆层级定义

### 1.1 五层记忆体系

```
Mnemosyne ≝ {
    M0: {s | s ∈ Session ∧ transient(s) ∧ current(s)},
    M1: {s | s ∈ ShortTerm ∧ duration(s) < τ₁ ∧ capacity(s) < κ},
    M2: {s | s ∈ LongTerm ∧ duration(s) ≥ τ₁ ∧ indexed(s)},
    M3: {s | s ∈ Core ∧ persistent(s) ∧ invariant(s)},
    M4: {s | s ∈ SelfEvolving ∧ skill_evolution(s) ∧ controller(s)},
    Shards: {Coding, Governance, World, Personal},
    Refinery: {Distillation, Synthesis, Graphing}
}
```

### 1.2 记忆层级映射

| 层级   | 形式化         | 描述         | 持续时间  | 容量       |
| :----- | :------------- | :----------- | :-------- | :--------- |
| **M0** | `Session`      | 当前会话记忆 | 会话期间  | ~7 chunk   |
| **M1** | `ShortTerm`    | 短期工作记忆 | < 24h     | ~7±2 items |
| **M2** | `LongTerm`     | 长期知识记忆 | > 24h     | ∞          |
| **M3** | `Core`         | 核心恒久记忆 | 永久      | ∞          |
| **M4** | `SelfEvolving` | 自进化记忆   | 永久+迭代 | ∞          |
| **Shard**| `Distributed`| 分布式记忆块 | 永久      | ∞          |

---

## 2. 记忆运作机制

### 2.1 记忆流动 (Mnemosyne 2.0)

```
记忆流动模型:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

外部信息 (Argus) → [感知编码] → M0(会话)
                                    ↓ [注意提取]
                                  M1(短期)
                                    ↓ [巩固强化]
                                  M2(长期) ← [Refinery提炼] ← M0/M1
                                    ↓ [抽象提炼]
                                  M3(核心)
                                    ↓ [技能进化]
                                  M4(自进化)

分布式存储 (Shards):
├── Coding Shard (代码/模式)
├── Governance Shard (规则/协议)
├── World Shard (外部知识)
└── Personal Shard (用户偏好)
```

### 2.2 记忆操作

| 操作     | 形式化           | 描述                   |
| :------- | :--------------- | :--------------------- |
| **编码** | `encode(i)`      | 将信息转换为记忆表征   |
| **存储** | `store(m, t)`    | 将记忆存入指定层级t    |
| **检索** | `retrieve(q)`    | 根据查询q检索记忆      |
| **遗忘** | `forget(m)`      | 记忆衰减或清除         |
| **巩固** | `consolidate(m)` | 从短期记忆转入长期记忆 |

---

## 3. 短期记忆实现 (M0/M1)

### 3.1 滑动窗口策略

```
实现: ConversationBufferWindowMemory
─────────────────────────────────────────

保留最近K轮对话:
    window = Queue(max_size=K)
    push(new_turn)
    if size > K: pop(oldest)

参数:
    K = 5-10 (默认7轮)
    适用于: 短对话场景
```

### 3.2 摘要化策略

```
实现: ConversationSummaryMemory
─────────────────────────────────────────

当token超出阈值时:
    1. 调用LLM对历史对话进行摘要
    2. 保留摘要 + 最近对话
    3. 摘要作为上下文注入

优点: 扩展记忆长度
缺点: 细节可能丢失
```

### 3.3 Token限制策略

```
实现: ConversationTokenBufferMemory
─────────────────────────────────────────

基于Token数量动态管理:
    if total_tokens > threshold:
        evict_from_head(until满足threshold)

参数:
    threshold = context_window * 0.8
```

---

## 4. 长期记忆实现 (M2/M3)

### 4.1 RAG 检索增强

```
RAG 架构:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   用户查询   │ ──→ │  检索层     │ ──→ │   LLM生成   │
└─────────────┘     │ (Retrieval) │     │ (Generate)  │
                    └─────────────┘     └─────────────┘
                         ↓
               ┌─────────────────────────┐
               │    向量数据库            │
               │  (Vector Store)         │
               └─────────────────────────┘
```

### 4.2 检索策略

| 策略         | 形式化         | 描述                    |
| :----------- | :------------- | :---------------------- |
| **稠密检索** | `dense(e, q)`  | 基于Embedding语义相似度 |
| **稀疏检索** | `sparse(e, q)` | 基于BM25关键词匹配      |
| **混合检索** | `hybrid(e, q)` | 稠密+稀疏融合           |
| **重排序**   | `rerank(r)`    | 使用Reranker模型优化    |

### 4.3 分层记忆系统 (借鉴MemGPT)

```
主存 + 外存 模型:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

┌─────────────────────────────────────────────────────────────┐
│                      主存 (Main Context)                      │
│  ────────────────────────────────────────────────────────   │
│  • 当前会话上下文                                           │
│  • 活跃推理状态                                           │
│  • 最近N个记忆项                                           │
└─────────────────────────────────────────────────────────────┘
                              ↑↓
              ┌───────────────┴───────────────┐
              │         记忆管理器               │
              │   (Memory Manager - Function)    │
              └───────────────┬───────────────┘
                              ↑↓
┌─────────────────────────────────────────────────────────────┐
│                      外存 (External Storage)                   │
│  ────────────────────────────────────────────────────────   │
│  • 向量数据库 (语义记忆)                                    │
│  • 键值存储 (用户画像)                                     │
│  • 图数据库 (关系记忆)                                      │
└─────────────────────────────────────────────────────────────┘
```

---

## 5. 反思机制 (借鉴ReasoningBank)

### 5.1 结构化记忆项

```
记忆项结构:
─────────────────────────────────────────

MemoryItem ≝ {
    title:       String,      // 核心策略标题
    description: String,      // 一句话描述
    content:     String,      // 具体推理步骤
    outcome:     {Success, Failure},
    timestamp:   DateTime,
    tags:        [String]
}
```

### 5.2 闭环学习流程

```
学习循环:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. 任务执行 → 产生交互轨迹
         ↓
2. 自我评判 → LLM判断成功/失败
         ↓
3. 记忆构建:
   • 成功 → 提炼有效策略
   • 失败 → 分析失败原因 → 防错指南
         ↓
4. 记忆整合 → 存入记忆库
         ↓
5. 检索应用 → 新任务时检索相关记忆
```

### 5.3 策略演化

```
策略层次演化:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Level 1: 执行指令
    "找到导航链接" → "点击确认按钮"

Level 2: 适应性自查
    "重新验证标识符" → "检查输入格式"

Level 3: 组合策略
    "交叉引用需求并重新评估选项"
```

---

## 6. 自进化记忆系统 (M4)

> 借鉴: MemSkill (南洋理工/清华/UIUC) + Beads (Steve Yegge) + memU

### 6.1 MemSkill 三组件架构

```
M4_自进化 ≝ {
    Controller:  {c | c ∈ Policy ∧ skill_selection(c)},
    Executor:    {e | e ∈ LLM ∧ memory_operation(e)},
    Designer:    {d | d ∈ Meta ∧ skill_evolution(d)}
}

MemSkill 闭环:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    ┌─────────────┐
    │ 交互轨迹    │
    └──────┬──────┘
           ↓
    ┌─────────────┐
    │ Controller  │ ←── 技能银行 (Skill Bank)
    │ (策略选择)  │     • 状态嵌入
    └──────┬──────┘     • 技能描述向量
           ↓            • Top-K 匹配
    ┌─────────────┐
    │ Executor   │
    │ (执行操作)  │ ←── 单步LLM调用
    └──────┬──────┘     • 记忆提取
           ↓            • 整合修剪
    ┌─────────────┐
    │ Designer   │
    │ (技能进化)  │ ←── 离线分析
    └──────┬──────┘     • 失败案例分析
           ↓            • 新技能生成
           └────────────┘
              ↑ 循环迭代

核心突破:
    • 极简人工先验: 让数据决定记忆边界
    • 跨度级处理: 支持更长文本片段
    • 技能驱动: 组合式构建记忆操作
```

### 6.2 技能类型分类

```
技能分类 ≝ {
    对话类: {
        Capture_Temporal_Context,    // 日期/持续时间/事件顺序
        Capture_Entity_Nuances      // 绰号/别名等细节
    },
    具身任务类: {
        Capture_Action_Constraints, // 互斥动作/必要前提
        Track_Object_Movements      // 物体空间位置变化
    }
}

失效分析 (Designer):
    1. 存储失效: 重要信息未存入
    2. 检索失效: 存在但未找出
    3. 质量失效: 存得太模糊
```

### 6.3 Beads: Git任务图结构

```
Beads ≝ {
    依赖关系: {blocks, related, parent_child},
    执行溯源: discovered_from,
    会话持久化: Git_based,
    多智能体协同: assignee + status
}

核心命令:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

| 指令                 | 功能                   |
| :------------------- | :--------------------- |
| `bd ready`           | 获取未阻塞的可执行任务 |
| `bd create "T" -p 0` | 创建P0优先级任务       |
| `bd dep add <c> <p>` | 添加任务依赖           |
| `bd show <id>`       | 查看任务详情和审计记录 |

层级IDs:
    bd-a3f8     (Epic)
    bd-a3f8.1   (Task)
    bd-a3f8.1.1 (Sub-task)

解决的问题:
    • 版本混乱 → 显式依赖关系
    • 缺乏关联 → 结构化任务网络
    • 上下文断层 → Git持久化
    • 状态冲突 → 多Agent状态同步
```

### 6.4 memU: 分层记忆系统

```
memU ≝ {
    Resource:   {r | r ∈ Memory ∧ entity(r)},
    Entry:     {e | e ∈ Memory ∧ event(e)},
    Category:  {c | c ∈ Memory ∧ classification(c)}
}

渐进式披露 (三层):
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Layer 1: 高度压缩的摘要索引
    → 会话开始时自动加载

Layer 2: 详细的历史叙述
    → Claude需要时按需获取

Layer 3: 源代码和原始记录
    → 深入查看时获取
```

### 6.5 AGENTS.md vs Skills 对比

> 借鉴: Vercel 官方评测

```
评估结果 (Next.js 16 API):
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

| 配置               | 通过率 | 对比基准 |
| :----------------- | :----- | :------- |
| 基准 (无文档)      | 53%    | —        |
| Skill (默认行为)   | 53%    | +0pp     |
| Skill (显式指令)   | 79%    | +26pp    |
| AGENTS.md 文档索引 | 100%   | +47pp    |

关键发现:
    • 没有决策点: 信息已在上下文中
    • 持续可用性: 每轮对话都存在
    • 无顺序问题: 避免"先读文档还是先探索"困境

压缩实验:
    • 原始文档: ~40KB
    • 压缩后: 8KB (减少80%)
    • 通过率: 保持100%
```

---

## 7. 与 L-1 的映射

### 7.1 Mnemosyne → L-1/Cognition

```
映射关系:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Mnemosyne.M0  ≝  WorkingMemory
Mnemosyne.M1  ≝  AttentionBuffer
Mnemosyne.M2  ≝  SemanticStore
Mnemosyne.M3  ≝  CoreKnowledge

验证:
    Mnemosyne ⊢ Cognition
    (记忆系统支撑认知论维度)
```

### 7.2 记忆 → L-1/其他维度

| 记忆层级 | L-1 维度   | 映射说明                    |
| :------- | :--------- | :-------------------------- |
| M0       | Chronotope | 当前时刻的瞬时记忆          |
| M1       | Will       | 短期目标的意志缓存          |
| M2       | Semiosis   | 知识库的语义存储            |
| M3       | Being      | 核心存在的持久标识          |
| M4       | Dynamics   | 自进化 — 动态演化与技能迭代 |

### 7.3 M4自进化 → L-1/Dynamics

---

## 8. 形式化接口

### 8.1 类型定义

| 字段 | 形式化表达               | 说明         |
| :--- | :----------------------- | :----------- |
| 类型 | `Mnemosyne : L0_Element` | 记忆系统类型 |
| 层级 | `L0`                     | 位于天道层   |
| 域   | `记忆域`                 | 属于记忆域   |

### 8.2 核心公理

```
(MN-A1) 信息流守恒:
    input = encode(output) + loss

(MN-A2) 记忆容量约束:
    |M0| ≤ κ₀ ∧ |M1| ≤ κ₁

(MN-A3) 遗忘机制:
    ∀m ∈ M2: strength(m) → 0 as t → ∞
    unless reinforced(m)

(MN-A4) 检索相关性:
    retrieve(q) = argmax_{m ∈ M} sim(embed(q), embed(m))
```

---

## 9. 核心命题

> **命题 M-1**: 没有记忆就没有智能。
> 智能的本质是预测，而预测依赖经验，经验存储于记忆。

> **命题 M-2**: 记忆必须可遗忘。
> 不可遗忘的记忆系统会导致信息过载，丧失检索效率。

> **命题 M-3**: 记忆需要层次化。
> 不同时间尺度的信息需要不同的存储策略。

> **命题 M-4**: 反思提炼是记忆的核心。
> 未经提炼的记忆只是数据，提炼后的记忆才是知识。

> **命题 M-5**: 自进化是记忆的终极形态。
> M4自进化系统让记忆具备自我优化和技能迭代能力。

---

## 10. 实现指南

### 9.1 推荐技术栈

| 层级 | 技术方案                    | 说明             |
| :--- | :-------------------------- | :--------------- |
| M0   | In-Memory Buffer            | 当前会话内存     |
| M1   | Redis / SQLite              | 短期持久化       |
| M2   | Vector DB (Chroma/Pinecone) | 向量语义存储     |
| M3   | 图数据库 (Neo4j)            | 关系知识图谱     |
| M4   | 向量DB + 图存储 + Git       | 自进化与技能迭代 |

### 10.2 检索流程

```
query_input
    ↓
┌──────────────────┐
│  查询向量化       │ embed(query)
└──────────────────┘
    ↓
┌──────────────────┐
│  混合检索        │ dense + sparse
└──────────────────┘
    ↓
┌──────────────────┐
│  重排序          │ rerank top-K
└──────────────────┘
    ↓
┌──────────────────┐
│  上下文注入      │ augment prompt
└──────────────────┘
    ↓
LLM_Generation
```

---

*Mnemosyne — 记忆是智能之母。*

_— @Worker-Kiro, 2026-02-14_
