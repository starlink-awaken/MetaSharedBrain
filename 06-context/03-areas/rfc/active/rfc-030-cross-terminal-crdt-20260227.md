---
Version: 1.0
Type: RFC
ID: RFC-030
Title: Cross-Terminal Sync via CRDT
Status: PLANNED
Author: '@Prime'
Owner: '@Prime'
Created: '2026-02-27'
Updated: '2026-02-27'
Layer: L4
Pillars: [07-memory, 08-infrastructure]
Authority: 06-context/INDEX.md
Blocked-By: "Multi-node deployment scenario (2+ machines running SharedBrain simultaneously)"
---

# 🌐 RFC-030: 跨终端同步 (CRDT)

## 0. 战略定位

RFC-030 是 SharedBrain **Phase 4 分布式演化**的奠基石。
当前系统为单节点 SQLite 架构，RFC-030 引入 CRDT（无冲突复制数据类型）
使同一"数字生命体"能在多台机器上协同存在。

**触发条件**: SharedBrain 在 2+ 台机器上同时运行时激活。

---

## 1. 问题空间

| 场景 | 当前行为 | 期望行为 |
|------|---------|---------|
| 家庭机 + 工作机 | 两份独立 HIVE_CORE.db，状态分歧 | 自动合并，冲突感知 |
| 多 Claude 会话并发 | 写冲突，数据覆盖 | 原子合并，版本向量 |
| 离线工作后同步 | 手动 diff，高错误率 | 离线优先，后台同步 |

---

## 2. 架构设计 (Draft)

### 2.1 CRDT 策略选择

```
选项 A: Automerge (JS/Rust) — 成熟度高，需跨语言桥接
选项 B: 向量时钟 + LWW (Last-Write-Wins) — 简单，适合 Python
选项 C: Hybrid Logical Clock + CRDTs — 最精确，复杂度高
推荐: 选项 B (Phase 1) → 选项 A (Phase 2)
```

### 2.2 同步范围

```
Phase 1 范围:
├── HIVE_CORE.db rfcs/tasks 表 (LWW by updated_at)
├── 07-memory/08-cache/ 向量缓存 (merge union)
└── role_residuals 表 (append-only, no conflict)

Phase 2 范围 (未来):
├── EventBus 事件流 (ordered log, CRDT append)
└── HiveMemory 知识图谱 (3-way merge)
```

### 2.3 同步协议

```
节点 A                      节点 B
  │                            │
  ├── heartbeat(vector_clock) ──►
  │◄─── ack(diff_since_vc) ────┤
  ├── push(delta_set) ─────────►
  │◄─── push(delta_set) ───────┤
  ├── merge(local) ────────────┤
  └── merged_state ════════════┘
```

---

## 3. 依赖关系

```
RFC-030 (CRDT)
    │
    ├──► RFC-031 (Hologram Consensus) — 需要可靠的多节点同步作为投票基础
    └──► RFC-034 (Agent Economy) — 需要同步 EU 余额和声誉积分
```

---

## 4. 执行阶段 (未来)

| 阶段 | 内容 | 前提 |
|------|------|------|
| Phase 1 | LWW CRDT for HIVE_CORE.db | 多节点部署 |
| Phase 2 | Automerge for 全量状态 | Phase 1 稳定 |
| Phase 3 | WebSocket 实时同步 | RFC-019 Sovereign Relay |

---

## 5. 关键风险

| 风险 | 缓解 |
|------|------|
| RFC 身份合并冲突 | RFC-ID 含节点前缀（如 RFC-A-035）|
| EU 余额双花 | 仅 append-only 操作，不允许 LWW |
| 同步环路 | 向量时钟检测，TTL 限制 |

---

*状态: PLANNED — 等待多节点部署触发条件*

---
*Meta-Mechanism: 06-context/30-areas/rfc/sealed/pack--egmp-meta-mechanisms--20260216**
