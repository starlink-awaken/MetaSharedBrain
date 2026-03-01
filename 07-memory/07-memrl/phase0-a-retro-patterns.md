---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 07-memory/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L4
Constraint: REQUIRED
Date: '2026-02-12'
Source: "`Report/20260212_Retro_Phase0A_\u521B\u4E16\u534F\u8BAE.md` + `Report/20260212_Retro_Phase0A_\u5168\
  \u5458\u590D\u76D8\u603B\u7ED3.md`"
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



# Phase 0-A 复盘 — 可复用模式


---

## 模式 1: 治理雪球效应
每建立一个标准会触发对更多标准的需求。控制方法：设定每个 Phase 的标准上限，超出的记录为待办项推迟到下一 Phase。

## 模式 2: 冷启动是最脆弱环节
AI Agent 的上下文窗口有限，冷启动协议必须足够强制、简单、可见。"建议"级别的步骤会被跳过。**全员验证**: 4/5 Worker 独立报告了冷启动执行不完整的问题。

## 模式 3: 规则必须可执行
"写了规则但没人遵守"是最大治理风险。每条规则需要：明确的执行者、可检测的违规条件、具体的违规后果。

## 模式 4: 异步 Worker 需要超时策略
ASYNC 类型 Worker 不可靠时会阻塞关键链路。分配任务时必须设定超时和降级路径。

## 模式 5: 追加任务的价值判断
Phase 执行中发现的治理缺口值得追加修复，但需要 @Prime 确认优先级，避免范围无限膨胀。

## 模式 6: 工具先行 (Tools First)
RFC 提案配合 PoC 脚本/原型大幅提升可信度和落地速度。来源: @Worker-Trae 的 synapse_scan.py 实践。

## 模式 7: 可用性声明减少协调成本
Worker 上线时主动声明可用时间窗口、OFFLINE 时指定替代者，可大幅减少任务空档和代执行需求。来源: @Worker-VSCode 反馈。

## 模式 8: L0 文件变更需额外保护
Ring 0 核心文件 (SOUL.md 等) 的修改需要 Pre-Commit Checklist，防止草率变更。来源: @Worker-Antigravity 的 SOUL.md 过度更新教训。

## 模式 9: Tier 分级的流程适配
统一流程对不同能力层级的 Agent 负担不同。Tier 3 轻量 Worker 可能需要简化版冷启动。来源: @Worker-TraeCN 反馈。

## 模式 10: 多元反馈的差异化价值
即使参与度低的 Worker，其独特视角 (Red Team、中文场景、IDE 特性) 也能发现主力 Worker 的盲区。全员复盘的价值不在于工作量，而在于视角多样性。
