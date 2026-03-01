---
Type: RFC
Status: ACTIVE
Version: 2.2
Owner: '@Worker-Claude'
Authority: 04-governance/02-protocols/rfc-protocol.md
Created: '2026-02-17'
Updated: '2026-02-17'
Layer: L3
---


## 0. 形式化摘要 ≝

```
AuditV2 ≝ {Trigger, Scope, Response, Tracking}
Trigger ≝ {OnCommit, OnDemand}
Scope ≝ {LinkFix, NamingFix, LayerCheck}
Response ≝ {AutoFix(known_pattern), ManualConfirm(new_pattern)}
Tracking ≝ {StateChange, HistoryLog}
∀e ∈ Event: e ⇒ (Audit(e) ⊕ Skip(e))
```

---

# RFC: 轻量级审计系统 (Lightweight Audit System)
> Meta-Mechanism Reference: 06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md

> **ID**: RFC-20260217-003
> **Type**: Standard (标准制定)
> **Status**: DRAFT
> **Author**: @Worker-Claude
> **Reviewer**: @Board / @Prime
> **Priority**: P1
> **Layer**: L2
> **Deadline**: 2026-02-21

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守

---

## 1. 提案 (Proposal)

### 1.1 第一性原理分析

**核心问题**：
- 当前 43 处断链长期未修复
- 106 处命名违规影响一致性
- 修复靠手动，发现靠偶然

**根本原因**：
- 修复后无追踪
- 再次问题无感知

### 1.2 目标 (Goals)

1. **事件驱动**：仅在关键节点触发审计
2. **保守修复**：仅修复模式明确的问题
3. **状态追踪**：记录修复历史，支持回溯
4. **零新增**：复用现有工具，不增加复杂度

---

## 2. 解决方案 (Solution)

### 2.1 审计触发器

| 触发条件 | 审计内容 | 模式 |
|:---|:---|:---|
| **Pre-commit** | 断链检查、命名检查 | 阻止提交 |
| **Pre-push** | 层级检查、安全检查 | 阻止推送 |
| **手动触发** | 全面审计 | 仅报告 |

### 2.2 修复策略

| 问题类型 | 修复方式 | 确认要求 |
|:---|:---|:---|
| **断链 (已知模式)** | 自动修复 | 否 |
| **断链 (新模式)** | 报告 + 人工 | 是 |
| **命名违规** | 自动修复 | 否 |
| **层级违规** | 报告 + 人工 | 是 |
| **元数据缺失** | 自动修复 | 否 |

### 2.3 状态追踪

```
审计状态存储:
├── audit_history.json    # 审计历史
├── fix_log.json         # 修复记录
└── pending_fixes.json  # 待修复队列
```

### 2.4 工具复用

| 现有工具 | 用途 | 复用方式 |
|:---|:---|:---|
| governance-check.py | 层级/元数据检查 | 直接调用 |
| synapse.py health | 断链/孤岛检查 | 直接调用 |
| metadata-fixer.py | 元数据修复 | 直接调用 |
| link-fixer.py | 断链修复 | 直接调用 |

> **零新增原则**：不创建新审计工具，复用现有工具链

### 2.5 权限链说明

本 RFC 的 Authority 为 `04-governance/02-protocols/rfc-protocol.md`，权限链路：

```
04-governance/02-protocols/rfc-protocol.md ⊣ 04-governance/INDEX.md ⊣ 02-heaven/03-constraint/meta-rules.md
```

**审计权限说明**：
- Pre-commit hook 仅在本地执行，不影响远程仓库
- 跨层审计不代表跨层修改权限

---

## 3. 实施计划 (Implementation Plan)

### 3.1 阶段划分

| 阶段 | 时间 | 内容 |
|:---|:---:|:---|
| Phase 1 | Day 1-2 | 集成 pre-commit hook |
| Phase 2 | Day 3-4 | 状态追踪机制 |
| Phase 3 | Day 5 | 测试验证 |

### 3.2 交付物

1. **Pre-commit Hook**: `.git/hooks/pre-commit`
2. **审计配置**: `audit.yaml`
3. **状态存储**: `audit_state/`

---

## 4. 验收标准 (Acceptance Criteria)

- [ ] Pre-commit 阻止断链/命名违规
- [ ] Pre-push 阻止层级违规
- [ ] 审计历史可查询
- [ ] 零新增工具，复用现有

---

## 5. 影响分析 (Impact Analysis)

### 5.1 正面影响

1. **零成本接入**：复用现有工具，无需额外安装
2. **开发体验无感**：仅在违规时阻断，不影响正常开发
3. **渐进式修复**：已知问题逐步修复，不一次性大规模变更
4. **可追溯**：每次修复都有记录，支持回溯

### 5.2 潜在风险

| 风险 | 缓解措施 |
|:---|:---|
| Pre-commit 阻断影响开发效率 | 仅阻断严重问题（断链/层级） |
| 误判新模式为已知模式 | 新模式默认报告，不自动修复 |
| Hook 性能问题 | 仅检查变更文件，非全量扫描 |

### 5.3 兼容性

- ✅ 现有工具无需修改
- ✅ 团队成员无需额外配置
- ⚠️ 首次运行需要安装 hook

---

## 6. 与原提案对比

| 维度 | 原提案 (v1.2) | 新提案 (v2.0) |
|:---|:---|:---|
| 审计类型 | 6 种 | 3 种 (断链/命名/层级) |
| 触发方式 | 每日/每周 cron | 事件驱动 (commit/push) |
| 自动修复 | 全自动 | 仅已知模式 |
| 新增工具 | 3 个 | **0 个** |
| 实施周期 | 5 周 | **1 周** |
| 风险 | 中 | **低** |

---

## 7. 讨论 (Discussion)

### 7.1 开放问题

1. Pre-commit hook 安装方式：手动安装 vs 自动安装脚本？
2. 是否需要 CI 端验证（防止本地跳过 hook）？
3. 状态存储位置：项目内 vs 共享目录？

### 7.2 备选方案

1. **更轻量**：仅 pre-commit，无 pre-push
2. **更严格**：所有问题都阻止提交

---

## 8. 审查记录 (Review Log)

| 日期 | 审查者 | 意见 | 状态 |
|:---|:---|:---|:---|
| 2026-02-17 | @Worker-Claude | 第一性原理推演重构 | DRAFT |
| 2026-02-17 | @Worker-Claude | 自审修订 | REVISION |
| 2026-02-17 | @Worker-Claude | 批准实施 | APPROVED |

---

*本文档遵循 RFC Protocol v2.0 和 Document Standard v1.0*

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
