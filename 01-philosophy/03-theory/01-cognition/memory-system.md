---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 01-philosophy/INDEX.md
Updated: '2026-02-14'
Source: OpenClaw/memsearch/OpenContext analysis
OpenClaw: https://github.com/0xRcusRS/OpenClaw
memsearch: "\u5FAE\u4FE1\u6587\u7AE0 - OpenClaw\u8BB0\u5FC6\u7CFB\u7EDF\u8F7B\u91CF\
  \u5316\u590D\u523B"
OpenContext: https://github.com/0xranx/OpenContext
Created: 2026-02-15
Layer: L-1
Constraint: AXIOM-LOCKED
Type: Knowledge
---
## 0. 形式化摘要 ≝

```
Memorysystem ≝ { ... }
```





---


# 记忆系统理论 (Memory System Theory)

**L-2 Mapping**: Object(Memory) × Process(Watch→Index→Search→Compact) × Pattern(记忆模式)

---

## 形式化摘要 ≝

```
MEMORY_SYSTEM ≝ ∀a ∈ Agent: ∃m ∈ Memory:
    m.type ∈ {Episodic, Semantic, Working, Procedural}
    ∧ m.representation ∈ {Markdown, Vector, Hybrid}
    ∧ persist(m) = true
    ∧ retrieve(m, query) → □Relevant(result)
```

---

## 0. 研究背景

### 0.1 研究来源

| 来源            | 类型     | 核心贡献                                    |
| :-------------- | :------- | :------------------------------------------ |
| **OpenClaw**    | 开源系统 | Markdown优先的持久化记忆架构                |
| **memsearch**   | 微信文章 | 轻量化复刻，Watch→Index→Search→Compact 流程 |
| **OpenContext** | GitHub   | 跨Agent知识复用，CLI+MCP+Skills             |

### 0.2 核心发现

> **Markdown优先原则**: 所有记忆以Markdown格式存储，向量数据库仅作为索引层。

---

## 第一章：记忆系统架构 (🔴 MANDATORY)

### 1.1 核心文件结构

| 文件         | 功能             | 约束   |
| :----------- | :--------------- | :----- |
| USER.md      | 用户偏好、设置   | 🔴 必须 |
| IDENTITY.md  | Agent身份定义    | 🔴 必须 |
| SOUL.md      | 核心价值观、使命 | 🔴 必须 |
| TOOLS.md     | 可用工具列表     | 🟠 必需 |
| HEARTBEAT.md | 心跳、状态       | 🟢 灵活 |
| MEMORY.md    | 记忆索引         | 🟢 灵活 |
| AGENTS.md    | Agent定义        | 🟢 灵活 |

### 1.2 记忆类型分层

| 类型           | 描述       | 持久化            | 检索方式 |
| :------------- | :--------- | :---------------- | :------- |
| **Episodic**   | 事件记忆   | Markdown          | 时间索引 |
| **Semantic**   | 语义知识   | Markdown + Vector | 语义搜索 |
| **Working**    | 工作上下文 | 内存              | 会话级   |
| **Procedural** | 流程记忆   | Markdown          | 步骤索引 |

---

## 第二章：记忆流转机制 (🟠 STRICT)

### 2.1 四大流程

```
Watch → Index → Search → Compact
  ↑                            ↓
  └────────── Feedback ────────┘
```

| 阶段        | 输入     | 输出          | 技术                    |
| :---------- | :------- | :------------ | :---------------------- |
| **Watch**   | 用户交互 | 原始事件      | 文件监听                |
| **Index**   | 原始事件 | 向量+文本索引 | Embedding               |
| **Search**  | 查询     | 排名结果      | Hybrid(70%向量+30%BM25) |
| **Compact** | 碎片     | 聚合记忆      | LLM摘要                 |

### 2.2 索引策略

| 策略     | 权重 | 场景       |
| :------- | :--- | :--------- |
| 向量搜索 | 70%  | 语义相似   |
| BM25     | 30%  | 关键词精确 |

---

## 第三章：跨系统映射 (⚠️ REQUIRED)

### 3.1 与 SharedBrain 对照

| OpenClaw组件 | SharedBrain对应  | 映射关系  |
| :----------- | :--------------- | :-------- |
| USER.md      | SOUL.md          | 用户意志  |
| IDENTITY.md  | Roles/PROFILE.md | 角色定义  |
| SOUL.md      | L0 三观          | 核心价值  |
| MEMORY.md    | Memories/        | 记忆存储  |
| AGENTS.md    | Workers/         | Agent定义 |

### 3.2 增量学习

| 维度      | OpenClaw   | SharedBrain    |
| :-------- | :--------- | :------------- |
| 记忆格式  | Markdown   | Markdown       |
| 索引方式  | 向量+BM25  | 待实现         |
| 跨会话    | 文件持久化 | iCloud同步     |
| Agent协作 | MCP        | Agent Protocol |

---

## 第四章：L-1 哲学映射 (⚠️ REQUIRED)

### 4.1 维度映射

| L-1 维度        | 映射内容                                |
| :-------------- | :-------------------------------------- |
| **Being**       | 记忆的本体 — 什么是记忆？               |
| **Cognition**   | 记忆的认知 — 如何获取、存储、检索？     |
| **Dynamics**    | 记忆的演化 — 记忆如何随时间变化？       |
| **Fabrication** | 记忆的生产 — 如何从碎片生成结构化记忆？ |

### 4.2 约束层级

| 标签        | 描述     | 记忆系统应用               |
| :---------- | :------- | :------------------------- |
| 🔴 MANDATORY | 核心架构 | Markdown优先、向量化索引   |
| 🟠 STRICT    | 流程规范 | Watch→Index→Search→Compact |
| ⚠️ REQUIRED  | 检索质量 | 混合搜索(70/30)            |
| 🟢 FLEXIBLE  | 扩展功能 | Compact摘要、跨系统同步    |

---

## 第五章：实现建议 (🟢 FLEXIBLE)

### 5.1 短期 (Phase 0-B)

- [ ] 建立 Memories/ 目录结构
- [ ] 实施 Markdown 存储
- [ ] 实现基本索引

### 5.2 中期 (Phase 1)

- [ ] 引入向量索引
- [ ] 实现混合搜索
- [ ] 添加 Watch 机制

### 5.3 长期 (Phase 2+)

- [ ] 实现 Compact 自动摘要
- [ ] 跨系统记忆同步
- [ ] Agent 记忆共享

---

## 参考文献

1. **OpenClaw**: https://github.com/0xRcusRS/OpenClaw
2. **memsearch**: 微信文章 - OpenClaw记忆系统轻量化复刻
3. **OpenContext**: https://github.com/0xranx/OpenContext

---

*最后更新: 2026-02-14*
*研究者: @Worker-Claude*
