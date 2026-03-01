---
Type: RFC
ID: RFC-SYSTEM
Status: ACTIVE
Strategy: Sovereignty
Pack: CORE-PRIMITIVES
Version: 1.1
Owner: '@Worker-Antigravity'
Authority: 06-context/30-areas/rfc/active/rfc-protocol.md
Created: '2026-02-17'
Updated: '2026-02-17'
Layer: L3
---

## 0. 形式化摘要 ≝

```
Rfc  system health recovery  20260217 ≝ { ... }
```



# RFC: 系统健康恢复综合治理方案 (System Health Recovery Program)

> ID: RFC-20260217-SHR

> Type: Standard (标准制定) + Action (执行方案)
> Status: REVIEW
> Author: @Worker-Antigravity
> Priority: P0 (SOUL.md S3 公理级偏离)
> Layer: L3
> Deadline: 2026-02-21

---

## 1. 背景与动因

2026-02-17 的 Neural Pulsar 心跳循环（NP-20260217-001）发现系统健康评分为 **72/100**，存在四个相互关联的治理偏离：

| # | 问题 | 违反公理 | 严重度 |
|:--|:---|:---|:---:|
| H1 | system-state.md 滞后 5 天（Last Updated: 02-12） | SOUL.md S3 (负熵) | 🔴 P0 |
| H2 | 36 个活跃 RFC，执行率仅 2.8%（1/36） | SOUL.md S3 (负熵) | 🔴 P0 |
| H3 | Week 3 三项核心任务均未启动 | Epoch Alpha 路线图 | 🟡 P1 |
| H4 | Event Log 存在双文件（`event-log.db` + `event_log.db`） | Rule-R (资源守恒) | 🟡 P1 |

**第一性原理分析**：四个问题的根源是同一个——**系统缺乏自动化的状态同步与生命周期管理机制**。state 不更新是因为没有自动触发，RFC 膨胀是因为没有 TTL，Week 3 未启动是因为没有对齐检查，Event Log 重复是因为没有命名规范校验。

---

## 2. 方案与工作包

### W1: 系统状态实时同步 (State Sync) — P0

**目标**: staleness(system-state) ≤ 1 天

| 步骤 | 行动 | 产出 |
|:---|:---|:---|
| 1.1 | 立即更新 `system-state.md` 至 2026-02-17 真实状态 | 新快照 SS-20260217-001 |
| 1.2 | 制定 **State Refresh Protocol**: 每次 Worker 会话结束前必须更新 system-state | 新 SOP 文档 |
| 1.3 | 在 `post-change-trigger.py` 中增加自动检测 state 时效的逻辑 | 脚本补丁 |

**即时交付** (system-state.md 更新内容):
- `SYSTEM_VERSION`: 升级至反映 Epoch Alpha
- `Last Updated`: 2026-02-17
- Worker 状态: @Worker-Antigravity → ACTIVE (执行本 RFC)
- 活跃任务: 本 RFC + 5 个 APPROVED RFC
- 快照历史: 追加 SS-20260217-001

### W2: RFC 生命周期收敛 (RFC Convergence) — P0

**目标**: |active_rfc| ≤ 15，DRAFT 态 TTL ≤ 7 天

| 步骤 | 行动 | 产出 |
|:---|:---|:---|
| 2.1 | 对 36 个活跃 RFC 执行三分法分类 | 分类清单 |
| 2.2 | 执行收敛操作 | 归档/合并/保留 |
| 2.3 | 引入 RFC TTL 规则 | RFC Protocol 补丁 |

**三分法决策矩阵**:

| 决策 | 条件 | 预期数量 |
|:---|:---|:---:|
| **ARCHIVE (归档)** | DRAFT 态 ≥ 3 天 + 无明确 owner 推进 | ~10 |
| **MERGE (合并)** | 主题重叠（如 Phase-3 有 2 个 RFC） | ~5 |
| **KEEP (保留)** | APPROVED/REVIEW 态 + 有明确推进计划 | ~15 |

**RFC TTL 规则** (拟追加至 RFC Protocol):
```
Rule-TTL:
  DRAFT  → 7 天未变动 → 自动标记 STALE
  STALE  → 3 天无响应 → 自动迁移至 archive/
  REVIEW → 5 天未审  → 升级提醒至 @Prime
```

### W3: Week 3 对齐与启动 (Week Alignment) — P1

**目标**: Week 3 任务正式启动，职责分配落地

| 步骤 | 行动 | 产出 |
|:---|:---|:---|
| 3.1 | 评估 Week 3 任务可行性，标记前置依赖 | 依赖图 |
| 3.2 | 对齐 Worker 可用性，更新 DISPATCH | 调度更新 |
| 3.3 | 为 [T1] Active-Zero 创建技术设计文档 | 技术 Spec |

**Week 3 任务依赖分析**:

```
[T3] Epoch Alpha 验收
  ├── [T1] Active-Zero Engine (前置: evolution engine 存在)
  │     └── 依赖: 08-infrastructure/02-systems/pao/evolution_engine.py
  └── [T2] Neural Consciousness UI (前置: VisualPrism)
        └── 依赖: 08-infrastructure/02-systems/visual_prism/
```

### W4: 记忆层统一 (Memory Unification) — P1

**目标**: Event Log 单一真实来源

| 步骤 | 行动 | 产出 |
|:---|:---|:---|
| 4.1 | 检查两个 DB 文件内容差异 | 差异报告 |
| 4.2 | 合并为 `event_log.db`（下划线为规范命名） | 统一 DB |
| 4.3 | 更新所有引用为规范路径 | 路径修复 |
| 4.4 | 在 `.editorconfig` 或治理规则中增加命名校验 | 规范补丁 |

---

## 3. 实施计划

| 阶段 | 时间 | 工作包 | 执行人 |
|:---|:---:|:---|:---|
| **Phase 0** | Day 0 (立即) | W1.1 更新 system-state.md | @Worker-Antigravity |
| **Phase 1** | Day 0-1 | W2.1-W2.2 RFC 分类与收敛 | @Worker-Antigravity |
| **Phase 2** | Day 1 | W4 Event Log 统一 | @Worker-Antigravity |
| **Phase 3** | Day 2 | W2.3 RFC TTL 规则 + W1.2 State Refresh Protocol | @Worker-Antigravity |
| **Phase 4** | Day 3-5 | W3 Week 3 对齐与启动 | @Worker-Antigravity + 其他 Worker |

---

## 4. 量化验收标准

| # | 指标 | 目标值 | 验证方式 |
|:--|:---|:---|:---|
| A1 | system-state.md 时效 | ≤ 1 天 | 检查 `Last Updated` 字段 |
| A2 | 活跃 RFC 总数 | ≤ 15 | `ls 06-context/30-areas/rfc/active/*.md | wc -l` |
| A3 | DRAFT 态 RFC 龄期 | 无 > 7 天 | 脚本扫描 Created 字段 |
| A4 | Event Log 文件数 | = 1 | `ls 07-memory/02-state/event*` |
| A5 | Week 3 [T1] 启动 | 技术 Spec 已创建 | 文件存在性检查 |
| A6 | 系统健康评分 | ≥ 85/100 | 下次 Neural Pulsar 执行 |

---

## 5. 十柱影响分析

| 支柱 | 影响 | 说明 |
|:---|:---:|:---|
| 00-origin | — | 无变更 |
| 01-philosophy | — | 无变更 |
| 02-heaven | — | L0 不可变，无触及 |
| 03-vision | 🟡 | Week 3 路线图对齐确认 |
| 04-governance | 🟢 | RFC TTL 规则新增，Protocol 补丁 |
| 05-actors | 🟡 | Worker 状态更新、Task 清单更新 |
| 06-context | 🔴 | RFC 批量归档/合并（主战场） |
| 07-memory | 🟢 | Event Log 合并、system-state 更新 |
| 08-infrastructure | 🟡 | post-change-trigger 脚本修补 |
| 09-output | 🟢 | 收敛报告产出 |
| 10-support | — | 无变更 |

---

## 6. 风险与缓解

| 风险 | 概率 | 影响 | 缓解措施 |
|:---|:---:|:---:|:---|
| RFC 归档误杀有价值提案 | 中 | 高 | 归档前 dry-run 清单，@Prime 审批后执行 |
| Event Log 合并丢数据 | 低 | 高 | 合并前 SQLite dump 差异对比 + 备份至 99-backup |
| RFC TTL 过于激进 | 中 | 中 | 首轮 TTL 设为 7 天（宽松），观察 1 周后调整 |
| Week 3 任务前置依赖不满足 | 中 | 中 | Phase 3 先评估可行性，不可行则输出阻塞报告 |

---

## 7. 与现有 RFC 的关系

| 关联 RFC | 关系 | 说明 |
|:---|:---|:---|
| `rfc--architecture-governance-hardening-program` | 互补 | 本 RFC 处理运营层面，AGHP 处理架构层面 |
| `rfc--rfc-governance-enhancement` | 依赖 | 本 RFC W2.3 (TTL 规则) 可复用其状态机定义 |
| `rfc--task-governance-system` | 互补 | 本 RFC W1 与任务全链路追溯机制对齐 |

---

## 8. 审查记录

| 日期 | 审查者 | 意见 | 状态 |
|:---|:---|:---|:---|
| 2026-02-17 | @Worker-Antigravity | 基于 NP-20260217-001 心跳发现起草 | DRAFT → REVIEW |

---

_本文档遵循 RFC Protocol v1.0 和 Document Standard v1.0_
_「治理债务不是选择题，是生存题。偿还它，系统才能继续演化。」_

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
