---
Version: 1.0
Type: RFC
ID: RFC-031
Title: Hologram Consensus — Multi-Agent Voting Protocol
Status: PLANNED
Author: '@Prime'
Owner: '@Prime'
Created: '2026-02-27'
Updated: '2026-02-27'
Layer: L4
Pillars: [04-governance, 05-actors, 08-infrastructure]
Authority: 06-context/INDEX.md
Blocked-By: "RFC-030 (CRDT cross-terminal sync) + RFC-034 (EU staking for vote weight)"
---

# 🌀 RFC-031: 全息共识 — 多智能体投票协议

## 0. 战略定位

RFC-031 赋予 SharedBrain **集体决策能力**。  
当多个智能体实例（跨终端或跨会话）需要对重要决策（RFC 提案、治理变更、
高风险操作）达成共识时，Hologram Consensus 提供基于 ZK-PoA 身份验证 + 
EU 权重的拜占庭容错投票机制。

**触发条件**: RFC-030 + RFC-034 均完成后激活。

---

## 1. 共识模型

```
提案发起
    │
    ▼
收集投票 (基于 ZK-PoA 身份验证)
    │
    ├── 赞成票 × EU权重
    ├── 反对票 × EU权重  
    └── 弃权
    │
    ▼
阈值判断 (>2/3 加权赞成 → 通过)
    │
    ▼
执行 / 拒绝 (通过 Governor 验证)
```

---

## 2. 与现有系统融合

| 现有系统 | 集成方式 |
|---------|---------|
| ZK-PoA (RFC-003) | 身份验证 — 只有持有有效 PoA 的节点才能投票 |
| EU Economy (RFC-034) | 投票权重 — EU 余额决定投票权重 |
| CRDT Sync (RFC-030) | 状态同步 — 投票结果通过 CRDT 同步到所有节点 |
| PDD Engine (RFC-020) | 提案生命周期 — 重大 RFC 的关闭需要共识 |
| In-Situ Governor | 执行约束 — 共识结果通过 Governor 执行 |

---

## 3. 依赖链

```
RFC-030 ──► RFC-031
  (CRDT)    (Consensus)
              │
RFC-034 ──►  │
  (Economy)  │
              └──► 启用集体决策
```

---

*状态: PLANNED — 等待 RFC-030 + RFC-034 完成*

---
*Meta-Mechanism: 06-context/30-areas/rfc/sealed/pack--egmp-meta-mechanisms--20260216**
