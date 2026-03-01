---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 04-governance/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L2
---


---


## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---


# 🔄 复盘协议 (Protocol C: Review)

**Enforced by**: @Keeper
**Maintained by**: @Keeper

---

## 0. 设计哲学

### 核心目标

Protocol C (Review) 旨在通过 **反思与总结**，实现系统的自我进化。它不仅关注"结果是否达成"，更关注"过程如何改进"。

### 适用场景

- **里程碑结束**: Phase 结束或大版本发布后。
- **重大故障**: 发生严重错误或事故后 (Post-Mortem)。
- **周期性回顾**: 定期的健康度检查。
- **任务结束**: 重要任务完成后的轻量级复盘。

---

## 1. 协议流程

### 1.1 流程概览

```mermaid
graph LR
    Start(触发复盘) --> DataCollection(数据收集)
    DataCollection --> Analysis(分析/洞察)
    Analysis --> ActionItems(改进项)
    ActionItems --> Archive(归档)
```

### 1.2 详细步骤

#### Step 1: 触发复盘 (Trigger)
- **触发条件**: 时间点到达、事件发生或人工触发。
- **产出**: 复盘通知 (Bulletin)。

#### Step 2: 数据收集 (Data Collection)
- **参与者**: 所有相关角色。
- **动作**: 回顾过程，收集客观数据 (日志、聊天记录、产出物)。
- **模型**: Keep / Drop / Start (KDS) 或 Starfish 模型。

#### Step 3: 分析与洞察 (Analysis)
- **执行者**: @Sage / @Keeper。
- **动作**:
    - 识别根本原因 (Root Cause Analysis, 5 Whys)。
    - 提炼模式 (Pattern Recognition)。
    - 评估系统健康度。

#### Step 4: 改进项生成 (Action Items)
- **执行者**: 全员。
- **动作**: 将洞察转化为可执行的 Action Items。
- **原则**: SMART 原则 (具体、可衡量、可达成、相关、有时限)。

#### Step 5: 归档 (Archive)
- **执行者**: @Keeper。
- **产出**: 复盘报告 (存入 `Memories/Feedback/` 或 `Memories/Knowledge/Retrospectives/`)。

---

## 2. 角色职责

| 角色         | 职责       | 关键动作                           |
| :----------- | :--------- | :--------------------------------- |
| **@Keeper**  | 流程主持   | 组织复盘，记录会议纪要             |
| **@Sage**    | 深度分析   | 挖掘深层原因，提炼知识             |
| **@Devil**   | 批判性反思 | 指出被忽视的问题，防止自我感觉良好 |
| **@Builder** | 改进执行   | 认领技术改进项                     |

---

## 3. 复盘类型

| 类型                    | 规模          | 频率        | 产出要求           |
| :---------------------- | :------------ | :---------- | :----------------- |
| **轻量复盘 (Light)**    | 单人/小任务   | 随时        | 简单的 KDS 列表    |
| **标准复盘 (Standard)** | 阶段性/中型   | 每周/每阶段 | 标准复盘报告       |
| **深度复盘 (Deep)**     | 重大事故/战略 | 按需        | 详细的根因分析报告 |

---

## 4. 消息格式 (Message Format)

### 4.1 复盘通知
使用 Hive Bulletin 的 `RETRO_START` (通用消息)：

```markdown
## [MSG-{ID}] RETRO_START
- **时间**: {ISO 8601}
- **主题**: {Retro Topic}
- **参与者**: {Participants}
- **时间**: {Time}
```

### 4.2 复盘报告
使用 Hive Bulletin 的 `RETRO_COMPLETE` 消息类型，并链接详细报告。