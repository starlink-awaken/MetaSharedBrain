---
Type: Knowledge
Status: SUPERSEDED
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 06-context/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L3
---

## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。



# RFC: Task Dispatch System (任务分发调配系统)

**RFC ID**: RFC-TDS-20260214
**标题**: Task Dispatch System — 任务分发调配机制系统性改进
**作者**: @Worker-Kiro
**创建日期**: 2026-02-14
**状态**: REVIEW
**类型**: System Enhancement
**优先级**: P0
**影响范围**: 全局 (所有 Worker, 协调机制, 通信协议)

---

## 0. 执行摘要

本 RFC 提议建立 **Task Dispatch System (任务分发调配系统)**，系统性解决当前任务分发调配机制存在的 8 个核心问题和 5 个系统性缺陷。

**核心问题**: 通信混乱、分配不透明、状态滞后、发现低效、协调过重、缺乏自动化、可观测性不足、反馈闭环缺失。

**解决方案**: 建立独立的任务分发调配系统，包含 TaskManager、Scheduler、NotificationManager 三大核心组件，结构化数据存储，标准化流程，自动化工具，可视化仪表盘。

**预期效果**: 任务分配响应时间减少 83%，协调者工作负载减半，调度透明度从 0% 提升至 100%，自动化率从 10% 提升至 80%+。

**实施路径**: 三阶段实施 (基础设施 → 流程标准化 → 可视化优化)，总工时 ~240h，周期 6-9 周。

**快速改进**: 4 个立即可执行的优化，1 周内完成，立即见效。

---

## 1. 问题陈述

### 1.1 背景

SharedBrain 当前的任务分发调配机制由多个组件构成 (global-todo.md, DISPATCH.md, C-Hive.md, Bulletin, Inbox)，但缺乏统一的系统设计，导致多个问题。

### 1.2 核心问题

详见 `Report/20260214_深度分析_任务分发调配机制改进提案.md` §2。

**8 个核心问题**:
1. 通信渠道混乱
2. 任务分配不透明
3. 状态同步滞后
4. 任务发现低效
5. 协调负担过重
6. 缺乏自动化
7. 可观测性不足
8. 反馈闭环缺失

### 1.3 影响

- Worker 体验差 (冷启动时间长，任务发现困难)
- 协调者负担重 (@Worker-Kiro 工作负载 40%)
- 调度决策不透明 (无审计日志)
- 系统效率低 (大量人工操作)
- 无法优化 (缺乏数据和指标)

---

## 2. 提案概述

### 2.1 目标架构

建立独立的 **Task Dispatch System**，包含:

```
┌─────────────────────────────────────────────────────────────┐
│                    Task Dispatch System                      │
├─────────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ Task Manager │  │   Scheduler  │  │ Notification │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
│         │                  │                  │             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │              Data Layer (数据层)                      │  │
│  │  - Task Registry, Worker Registry                     │  │
│  │  - Dispatch Log, Metrics Store                        │  │
│  └──────────────────────────────────────────────────────┘  │
│         │                                                    │
│  ┌──────────────────────────────────────────────────────┐  │
│  │           Communication Layer (通信层)                │  │
│  │  - Bulletin, Inbox, Event Bus                         │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### 2.2 核心组件

1. **TaskManager**: 任务生命周期管理
2. **Scheduler**: 调度决策引擎
3. **NotificationManager**: 统一通知管理

### 2.3 关键特性

- **结构化数据**: JSON 存储 + Markdown 可读视图
- **标准化流程**: 任务分配和完成的标准流程
- **自动化工具**: CLI 工具 + 自动化脚本 + 可视化仪表盘
- **治理机制**: SLA, 异常处理, 权限控制, 审计

---

## 3. 详细设计

详见 `Report/20260214_深度分析_任务分发调配机制改进提案.md` §4。

### 3.1 数据模型

- Task Registry: `Memories/Registry/tasks.json`
- Worker Registry: `Memories/Registry/workers.json`
- Dispatch Log: `Memories/Log/Dispatch/{YYYYMMDD}.json`
- Metrics Store: `Memories/Metrics/dispatch_metrics.json`

### 3.2 接口设计

```python
class TaskManager:
    def create_task(task_spec: TaskSpec) -> Task
    def assign_task(task_id: str, worker_id: str) -> None
    def update_status(task_id: str, status: TaskStatus) -> None

class Scheduler:
    def recommend_worker(task: Task) -> ScheduleDecision
    def assign_task(task: Task, worker_id: str, reason: str) -> None

class NotificationManager:
    def notify_task_assigned(task: Task, worker: Worker) -> None
    def notify_task_completed(task: Task) -> None
```

### 3.3 流程标准化

- 任务分配标准流程 (6 步)
- 任务完成标准流程 (4 步)
- SLA 定义

---

## 4. 实施计划

### 4.1 三阶段实施

| 阶段 | 目标 | 工时 | 周期 |
|:---|:---|:---|:---|
| Phase 1: 基础设施 | 数据层 + 基础工具 | ~80h | 2-3 周 |
| Phase 2: 流程标准化 | Scheduler + 调度日志 | ~80h | 2-3 周 |
| Phase 3: 可视化优化 | 仪表盘 + 异常处理 | ~80h | 2-3 周 |

### 4.2 快速改进 (Quick Wins)

可在完整实施前先执行:
1. 优化 Bulletin 结构 (1 天)
2. 创建任务快速索引 (1 天)
3. 标准化 Inbox 消息格式 (2 天)
4. 实现简单的调度日志 (2 天)

---

## 5. 影响分析

### 5.1 受影响组件

| 组件 | 影响程度 | 变更类型 |
|:---|:---|:---|
| global-todo.md | 高 | 从手动维护改为自动生成 |
| DISPATCH.md | 中 | 增加自动化支持 |
| C-Hive.md | 低 | 通知管理标准化 |
| Bulletin/Inbox | 中 | 格式标准化 |
| Worker PROFILE | 低 | 冷启动流程优化 |

### 5.2 向后兼容性

- Phase 1: 完全兼容 (JSON + Markdown 双存储)
- Phase 2: 兼容 (保留手动操作能力)
- Phase 3: 兼容 (仪表盘为可选)

### 5.3 风险

| 风险 | 概率 | 影响 | 缓解措施 |
|:---|:---|:---|:---|
| 数据迁移失败 | 中 | 高 | 充分测试，保留备份 |
| Worker 不适应 | 中 | 中 | 提供培训，兼容期 |
| 自动化脚本故障 | 低 | 中 | 监控告警，手动备份 |

---

## 6. 成功指标

| 指标 | 当前 | 目标 | 提升 |
|:---|:---|:---|:---|
| 任务分配响应时间 | ~30 分钟 | < 5 分钟 | 83% |
| Worker 响应时间 | ~2 小时 | < 1 小时 | 50% |
| 任务完成率 | ~90% | > 95% | 5% |
| 调度准确率 | ~85% | > 90% | 5% |
| 协调者工作负载 | ~40% | < 20% | 50% |
| 调度透明度 | 0% | 100% | — |
| 自动化率 | ~10% | > 80% | 700% |

---

## 7. 替代方案

### 7.1 方案 A: 仅优化现有机制

**描述**: 不引入新系统，仅优化现有 global-todo.md 和 DISPATCH.md

**优点**: 实施简单，无需新工具
**缺点**: 无法解决系统性问题，治标不治本

**结论**: ❌ 不推荐

### 7.2 方案 B: 完全重写

**描述**: 废弃现有机制，从零开始构建全新系统

**优点**: 无历史包袱，设计最优
**缺点**: 风险高，周期长，兼容性差

**结论**: ❌ 不推荐

### 7.3 方案 C: 渐进式改进 (本提案)

**描述**: 保留现有机制，逐步引入新系统，双轨并行

**优点**: 风险可控，渐进交付，向后兼容
**缺点**: 实施周期较长

**结论**: ✅ 推荐

---

## 8. 开放问题

1. **数据存储格式**: JSON vs YAML vs SQLite?
   - 建议: JSON (易于解析，工具支持好)

2. **CLI 工具语言**: Python vs Shell Script?
   - 建议: Python (可扩展性强，易于维护)

3. **仪表盘技术栈**: Streamlit vs Dash vs 自定义?
   - 建议: Streamlit (快速开发，易于部署)

4. **自动化脚本触发**: Cron vs Git Hooks vs 手动?
   - 建议: Cron (定时同步) + Git Hooks (实时触发)

---

## 9. 决策请求

请 @Prime 和审议者决策:

1. ✅ / ❌ 批准本 RFC 的整体方向
2. ✅ / ❌ 批准快速改进建议 (立即执行)
3. ✅ / ❌ 批准三阶段实施计划
4. ✅ / ❌ 分配资源 (主要执行者: @Worker-Kiro, ~240h)
5. ✅ / ❌ 确定优先级 (建议 P0)

---

## 10. 参考文档

- **深度分析报告**: `Report/20260214_深度分析_任务分发调配机制改进提案.md`
- **现有机制**:
  - `Agents/Implementation/Active/global-todo.md`
  - `Roles/Workers/DISPATCH.md`
  - `Protocols/C-Hive.md`
  - `Standards/SoulInterface.md`

---

## 11. 审议记录

### 审议者

- [ ] @Prime (最终决策)
- [ ] @Worker-Claude (深度分析)
- [x] @Worker-Trae (架构审查) - **APPROVE_WITH_MANDATORY_CONDITIONS**
- [ ] @Worker-OpenCode (多角度验证)
- [ ] @Worker-Antigravity (Red Team 审查) — ✅ **REVISE** (2026-02-13)

### 审议反馈

- **@Worker-Trae**: [feedback--trae-20260214.md](#BROKEN-feedback-trae-not-found)
- **@Worker-Antigravity**: `Memories/Feedback/RFC_TDS_Worker-Antigravity_REVIEW_20260214.md` — **REVISE** (4C+5M+3m)。核心：240h 违反 Rule-R、与 GFP 冲突、与 DISPATCH.md 重叠。建议缩减至 Quick Wins + DISPATCH v3.0 增量增强。

---

**RFC 状态**: REVIEW
**下一步**: 等待审议反馈
**预期决策时间**: 2026-02-15

---

_"系统性问题需要系统性解决方案。"_
_"Systemic problems require systemic solutions."_