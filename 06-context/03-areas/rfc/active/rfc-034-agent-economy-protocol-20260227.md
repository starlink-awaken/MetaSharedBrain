---
Version: 1.0
Type: RFC
ID: RFC-034
Title: Agent Economy Protocol v1 — EU Staking + Reputation + Resonance Budget
Status: PLANNED
Author: '@Prime'
Owner: '@Prime'
Created: '2026-02-26'
Updated: '2026-02-27'
Layer: L2
Pillars: [05-actors, 08-infrastructure]
Authority: 06-context/INDEX.md
Merges: [RFC-004, RFC-005, RFC-006]
Blocked-By: "Multi-agent coordination scenario: 2+ persistent agents running concurrently with task routing"
---

# 💰 RFC-034: 智能体经济协议 v1

## 0. 战略定位

RFC-034 合并了三个早期提案（RFC-004/005/006），构建 SharedBrain 的**内生经济系统**。  
经济激励将驱动智能体行为：高质量输出获得 EU 奖励，低质量被扣除。  
这是从"被动执行"到"主动优化"的关键跃迁。

**触发条件**: 2+ 个持久性智能体同时运行 + 任务路由需要激励对齐时激活。

---

## 1. 三原则融合

### 1.1 RFC-004: EU 质押 (EU Staking)

```
智能体质押 EU → 承诺完成任务质量目标
任务成功 → 解锁质押 + 奖励
任务失败 → 惩没部分质押
```

### 1.2 RFC-005: 共鸣预算 (Resonance Budget)

```
每个会话有有限 EU 预算
高质量交互 → 预算续期
低价值输出 → 预算消耗
强制资源感知的智能体行为
```

### 1.3 RFC-006: 对数声誉 (Logarithmic Reputation)

```
声誉 ∝ log(累积高质量交互次数)
声誉决定: 任务优先级 / EU 铸造速率 / 投票权重 (RFC-031)
对数曲线防止老账户垄断
```

---

## 2. 现有基础

RFC-034 不是从零开始。现有组件已就位：

| 组件 | 状态 | 位置 |
|------|------|------|
| NectarLedger (EU 账本) | ✅ IMPLEMENTED | `cortex/economy_ledger.py` |
| WelfareSubscriber | ✅ IMPLEMENTED | `hive/subscribers/welfare_subscriber.py` |
| EconomySubscriber | ✅ IMPLEMENTED | `hive/subscribers/economy_subscriber.py` |
| ZK-PoA 身份验证 | ✅ IMPLEMENTED | `hive/zk_poa.py` |

**Phase 1 仅需**: 连接任务完成 → EU mint 信号链。

---

## 3. 执行阶段

| 阶段 | 内容 | 前提 |
|------|------|------|
| Phase 1 | 任务成功 → EU mint，失败 → 扣除 | 多智能体任务路由 |
| Phase 2 | EU 质押机制 + 声誉计算 | Phase 1 稳定 |
| Phase 3 | 共鸣预算 + RFC-031 投票权重集成 | RFC-031 完成 |

---

## 4. 与架构的融合点

```
任务完成信号
    │
    ▼
EconomySubscriber.on_task_complete()
    │
    ├── EU mint → NectarLedger
    ├── 声誉更新 → HIVE_CORE.db reputation_log
    └── 触发 welfare_service 预算刷新
```

---

*状态: PLANNED — 等待多智能体场景触发*

---
*Meta-Mechanism: 06-context/30-areas/rfc/sealed/pack--egmp-meta-mechanisms--20260216**
