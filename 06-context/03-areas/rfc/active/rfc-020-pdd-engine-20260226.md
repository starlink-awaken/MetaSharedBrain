---
Version: 1.0
Type: RFC
ID: RFC-020
Title: PDD Engine — Proposal-Driven Development Unified Workflow
Status: IMPLEMENTED
Implementation-Note: "brain_pdd_mixin.py: propose/pdd-status/close commands. HIVE_CORE.db: rfcs+tasks+retros tables. SOUL.md: pdd-status enforcement at session start."
Author: '@Prime'
Owner: '@Prime'
Created: '2026-02-26'
Updated: '2026-02-27'
Layer: L2
Pillars: [04-governance, 06-context, 10-support]
Authority: 06-context/INDEX.md
---

# 📋 RFC-020: 提案驱动开发 (PDD) 统一工作流体系

## 0. 形式化摘要 ≝

```
PDD : Workflow
内涵  ≝ {Proposal → Tasks → Retro → Archive}
规则  ≝
    (R1) propose(title) → register(HIVE_CORE.db) ∧ assign(RFC-ID)
    (R2) task(rfc_id) → track(status: pending|in_progress|done)
    (R3) close(RFC-ID) → validate(tasks_done) ∧ write(retro_stub)
    (R4) pdd-status() → dashboard(active|draft|all)
状态  🟢 IMPLEMENTED
```

---

## 1. 背景 (Context)

### 1.1 问题
SharedBrain 拥有 25+ 个 RFC 提案，分散在：
- `04-governance/01-rfc/drafts/` — 核心治理 RFC
- `06-context/30-areas/rfc/active/` — 活跃工作区 RFC
- `04-governance/02-protocols/` — 协议草稿
- `03-vision/02-strategy/` — 愿景策略文档

导致：提案难以追踪、任务与提案脱钩、无复盘机制。

### 1.2 驱动力
- 需要统一的提案生命周期管理（提出→执行→关闭）
- 需要 DB 级别的状态追踪（非仅文件）
- 需要在每次会话开始时强制执行治理检查

---

## 2. 设计 (Design)

### 2.1 核心组件

| 组件 | 位置 | 职责 |
|------|------|------|
| `brain_pdd_mixin.py` | `10-support/03-bridge/` | propose/close/pdd-status 命令逻辑 |
| `commands/governance.py` | `10-support/03-bridge/commands/` | 命令路由 |
| `HIVE_CORE.db` | 根目录 | rfcs, tasks, retros 表 |
| `SOUL.md` | 根目录 | Step 5b: 强制 `./brain pdd-status` |

### 2.2 数据模型

```sql
-- 提案注册表
rfcs(id, title, status, type, owner, layer, created_at, updated_at, file_path, description)

-- 任务追踪
tasks(id, rfc_id → rfcs, title, status, priority, created_at, updated_at)

-- 复盘存根
retros(id, rfc_id → rfcs, summary, lessons, created_at, file_path)
```

### 2.3 生命周期

```
brain propose "My Feature"
    → DB: rfcs INSERT (status=DRAFT)
    → 创建 RFC 文档模板

brain close RFC-XXX
    → 验证: 关联任务全部完成
    → DB: rfcs UPDATE (status=IMPLEMENTED)
    → DB: retros INSERT (复盘存根)

brain pdd-status [active|draft|all]
    → 渲染 RFC 仪表盘表格
```

---

## 3. 执行记录 (Implementation Evidence)

- `brain_pdd_mixin.py`: 320 行，含 `pdd_propose()`, `pdd_status()`, `pdd_close()`
- `HIVE_CORE.db`: 29 个 RFC 已注册，19 IMPLEMENTED
- `SOUL.md`: Step 5b 强制会话检查
- `./brain help`: 含 PDD 命令区块

---

## 4. 验收标准 (Acceptance Criteria)

| 标准 | 状态 |
|------|------|
| `brain propose <title>` 自动分配 RFC-ID | ✅ |
| `brain pdd-status` 渲染完整仪表盘 | ✅ |
| `brain close <RFC-ID>` 写复盘存根 | ✅ |
| HIVE_CORE.db rfcs/tasks/retros 表存在 | ✅ |
| SOUL.md 会话开始强制检查 | ✅ |
| `brain help` 含 PDD 区块 | ✅ |

---

## 5. 关闭说明 (Closure)

RFC-020 已全面实施。PDD Engine 作为 SharedBrain 的提案治理基础设施，
将持续运行并支撑所有后续 RFC 的生命周期管理。

**关闭日期**: 2026-02-27  
**负责人**: @Prime

---
*Meta-Mechanism: 06-context/30-areas/rfc/sealed/pack--egmp-meta-mechanisms--20260216**
