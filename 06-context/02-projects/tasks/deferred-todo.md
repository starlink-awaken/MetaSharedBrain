---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 05-actors/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L3
Constraint: REQUIRED
Type: Knowledge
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



# 📦 远期规划 (Deferred Items)

**Created By**: @Worker-Kiro (GFP Phase F-1 执行)

---

## 说明

以下项目从 GLOBAL_TODO 移出，原因：属于 Phase 1+ 远期规划，或当前阶段无法验证其价值。
冻结期结束后由 @Prime 决定是否恢复。

---

## Phase 1+ 远期规划

| # | 原始项 | 原始阶段 | DEFER 理由 |
|:---|:---|:---|:---|
| D-1 | 任务管理升级 (GLOBAL_TODO → 任务目录化) | Phase 1 | 远期基础设施，当前单文件仍可用 |
| D-2 | Agents/ 目录重构 (Plan B) | Phase 1+ | 大规模重构，需 3RA 验证后再决定 |
| D-3 | 治理缺口 G-3: 交叉引用完整性 | Phase 1 | @GM Patrol 自动化，Phase 0-B 无法验证 |
| D-4 | 治理缺口 G-4~G-6 (应急恢复/知识收割/Sprint 标准化) | Phase 1+ | 远期治理增强 |
| D-5 | 事件订阅机制 | Phase 1 | 需平台 hook 支持，当前无基础设施 |
| D-6 | PROFILE 订阅声明 | Phase 1 | 依赖 D-5 |
| D-7 | 平台 Hook 实现 | Phase 1 | 依赖 D-5 |
| D-8 | 自动化重载脚本 | Phase 1 | 依赖 SystemLayering 重载协议验证 |
| D-9 | 自动化下线 Hook | Phase 1 | 依赖平台 hook 支持 |
| D-10 | [RETRO A-5] 影响传播自动化评估 | Phase 1 | 自动化工具，远期 |
| D-11 | [RETRO A-8] Tier 分级冷启动评估 | Phase 1 | 需更多 Worker 参与数据 |
| D-12 | SystemLayering L0 提升 RFC | Phase 1+ | 需完整 RFC 流程，冻结期禁止新 RFC |
| D-13 | RRI: @Keeper 职责过载缓解 | Phase 1 | RRI 蓝图项 |
| D-14 | RRI: 状态枚举统一 | Phase 1 | RRI 蓝图项，SI v1.1 时处理 |
| D-15 | RRI: INT-0/INT-1 中断集成 | Phase 1 | 依赖 0-B-2 基础中断系统完成 |
| D-16 | RRI: Task Schema 字段约束 | Phase 1 | RRI 蓝图项 |
| D-17 | RRI: 文件锁协议可恢复性 | Phase 1 | RRI 蓝图项 |
| D-18 | RRI: 兼容性矩阵证据 | Phase 1 | RRI 蓝图项 |
| D-19 | RRI: Phase 3 拆分为 3a/3b | Phase 1 | RRI 蓝图项 |
| D-20 | RRI: OQ-1/5/6 提升为 P0 先决议 | Phase 1 | RRI 蓝图项 |
| D-21 | RRI: GitHub 集成 external_reference | Phase 2 | 远期集成 |

---

## DROP 记录 (已删除项及理由)

| # | 原始项 | DROP 理由 |
|:---|:---|:---|
| X-1 | 治理缺口 G-1: 任务交接协议 | 当前 DISPATCH + C-Hive SESSION_END 已覆盖基本交接需求，V-1/V-2 验证中如发现不足再恢复 |
| X-2 | 治理缺口 G-2: 废弃协议 | GFP 本身就是废弃/归档的实践，已通过 RFC Archive 机制解决 |
| X-3 | [RETRO A-2] 状态文件统一刷新触发器 | 可通过 Worker 自检协议 (SOUL.md Part IV) 中的检查点机制覆盖 |
| X-4 | [RETRO A-4] ASYNC Worker 超时策略 | 当前仅 @Worker-Codex 一个 ASYNC Worker，代执行机制已足够 |
| X-5 | [RETRO A-6] Worker 可用性声明机制 | Worker 状态由协调者维护的决策已解决核心问题 |
| X-6 | [RETRO A-7] L0 文件修改 Pre-Commit Checklist | SystemLayering 保护环 + 自检协议已覆盖 |
| X-7 | PROFILE Runbook 机制 | 已在 SoulInterface §11 落地，不再是待办项 |

---

_"不做的决策和做的决策一样重要。"_
