---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 04-governance/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L2
Constraint: STRICT
Review: "\u56DE\u987E\u76EE\u6807\u4E0E\u7ED3\u679C\u3002"
Analyze: "\u6839\u672C\u539F\u56E0\u5206\u6790 (5 Whys)\u3002"
Insight: "\u63D0\u70BC\u6D1E\u5BDF\u3002"
Learnings: "\u5B66\u5230\u7684\u77E5\u8BC6 (P0)\u3002"
---

---


## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---


# 🔄 复盘标准 (Retrospective Standard)

**Enforced by**: @Keeper → Pre-Genesis: @Worker-Kiro (协调者)
**Maintained by**: @Keeper → Pre-Genesis: @Worker-Kiro

---

## 0. 定义 (Definition) — 设计哲学

### 核心公理

**没有复盘的执行等于没有学习。**

SharedBrain 的价值观明确：质量优于效率，长期主义但务实。复盘是将短期执行转化为长期知识的唯一可靠机制。每一次重大任务完成后，系统必须停下来回顾：做对了什么、做错了什么、下次怎么做得更好。

### 与 META_RULES 的关系

```
Rule-R (资源守恒): 复盘消耗资源，但产出的知识是未来决策的杠杆
Rule-T (时间相对性): 复盘占用人类注意力，必须高效、结构化、有产出
Rule-I (中断优先级): 复盘不可被低级中断打断，但 INT-0/INT-1 例外
```

### 与现有标准的关系

| 标准              | 关系                                            |
| :---------------- | :---------------------------------------------- |
| SoulInterface §10 | 复盘是任务生命周期的最后一环 (DELIVERY → RETRO) |
| MemoryManagement  | 复盘产出写入 `Memories/Learnings/`              |
| GovernanceOps     | 复盘标准本身遵循运营保障清单                    |
| C-Hive            | 复盘完成后发布 RETRO_COMPLETE 公告              |

---

## 1. 规范 (Specification) — 触发条件 (When to Retrospect)

### 1.1 强制触发 (Mandatory)

以下场景必须执行复盘，不可跳过：

| 触发事件          | 复盘规模            | 主持人           | 说明                   |
| :---------------- | :------------------ | :--------------- | :--------------------- |
| Phase 完成        | 全面复盘 (Full)     | Phase 主要负责人 | Phase 0-A, 0-B, 1 等   |
| 里程碑达成 (M-级) | 标准复盘 (Standard) | 里程碑负责人     | M2, M3, M4 等          |
| 重大 RFC 实施完成 | 标准复盘 (Standard) | RFC 提案人       | 影响 Ring 0-1 的 RFC   |
| 严重事故处理完成  | 事故复盘 (Incident) | 事故处理负责人   | V-3/V-4 违规、系统故障 |

### 1.2 可选触发 (Optional)

- 个人觉得学到了新东西。
- 发现了一个值得记录的 Pattern。
- 完成了一个复杂的 Task。

---

## 2. 复盘流程 (Retrospective Process)

标准复盘流程 (Standard Flow):

1.  **Prepare (准备)**: 收集数据，Timeline，Feedback。
2.  **Conduct (执行)**:
    - **Review**: 回顾目标与结果。
    - **Analyze**: 根本原因分析 (5 Whys)。
    - **Insight**: 提炼洞察。
        > **LPP 触发**: 如洞察具有普遍性，可标记"需提炼"，触发 LPP (Layer Promotion Protocol) 将经验归纳为高层级资产。
3.  **Record (记录)**: 撰写复盘报告 (存储于 `Memories/Learnings/`)。
4.  **Action (行动)**: 创建 Action Items (转化为新的 Task 或 RFC)。

### 2.1 产出物格式

复盘报告应包含：
- **基本信息**: 参与者、时间、对象。
- **What went well**: 做的好的。
- **What went wrong**: 做的不好的。
- **Learnings**: 学到的知识 (P0)。
- **Action Items**: 后续行动。

---

## 3. 运营保障 (GovernanceOps)

> 依据 `Standards/GovernanceOps.md` §1 运营保障清单

| #    | 维度     | 声明                            |
| :--- | :------- | :------------------------------ |
| O-1  | 执行者   | @GM Patrol                      |
| O-2  | 监督者   | @Prime                          |
| O-3  | 触发条件 | 任务结束时                      |
| O-4  | 违规后果 | V-3 降级 (未复盘视为任务未完成) |
| O-5  | 资源需求 | 复盘会议时间 / Token            |
| O-6  | 权限需求 | 写入 Memories/Learnings         |
| O-7  | 过渡方案 | Pre-Genesis: 依靠任务负责人自觉 |
