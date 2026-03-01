---
Status: ACTIVE
Strategy: Sovereignty
Pack: ECONOMY-v1
Version: 1.0
Owner: '@Worker-Carrier'
Authority: .conductor/tracks/economics_freeze_mechanics_20260226/spec.md
Created: "2026-02-26"
Updated: "2026-02-26"
Layer: L3
Constraint: REQUIRED
Type: RFC
ID: RFC--ECONOMIC
---

# RFC: 经济冻结机制与 Nectar 循环精炼 (Economic Freeze & Nectar Refinement)

## 0. 元数据

- **RFC ID**: rfc--economic-freeze-nectar-refinement--20260226
- **提议者**: @Worker-Carrier
- **状态**: APPROVED
- **影响层级**: L2 (治理层), L4 (基础设施层)

## 1. 问题陈述

当前 SharedBrain 的经济系统在应对极端算力波动或突发性高熵任务时，缺乏弹性的资源调度手段。
- **资源挤兑**: 当多个 Agent 竞争有限的 EU 算力配额时，缺乏自动的隔离与冷却机制。
- **激励钝化**: Nectar 奖励目前主要基于任务数量，未充分考虑产出的“架构相干性 (Coherence)”和“知识复用率”。

## 2. 提议方案

### 2.1 经济冻结 (Economic Freeze) 机制
- **触发条件**: 当系统全局熵值 (Global Entropy) 连续 3 个 Pulsar 周期超过 0.85，或核心 L0 服务负载 > 90% 时。
- **动作**: 
    - 锁定所有非关键性任务的 EU 质押，禁止新任务入队。
    - 进入“冷却期”，优先保障 L0 审计与免疫系统运行。
- **解除**: 熵值降至 0.6 以下。

### 2.2 Nectar 循环精炼
- **共识权重**: 将 Nectar 奖励公式调整为 `Reward = Base * Coherence_Score * Reusability_Factor`。
- **Nectar 销毁**: 执行失败的任务，其质押的 EU 将被部分销毁而非回退，作为对抗无效操作的物理惩罚。

## 3. 备选方案

- **软限制**: 仅通过消息提醒 Agent 自主限流（难以应对恶意或失控的 Agent）。
- **静态配额**: 给每个 Circle 固定配额（缺乏灵活性，可能导致资源闲置）。

## 4. 影响分析

- **稳定性**: 显著提升极端情况下的系统存活率。
- **性能**: 冻结期间非核心操作会有明显延迟。
- **兼容性**: 需要更新 `./brain` 的资源结算逻辑。

## 5. 实施计划

1. **测试环境模拟**: 在 Sandbox 中模拟高熵压力测试。
2. **逻辑注入**: 在 `08-infrastructure/` 中实现冻结控制器。
3. **协议更新**: 更新 `04-governance/03-standards/economic-standard.md`。

## 6. 战略董事会分析 (B.D.S.K.)

*   **Sage (战略)**: 对齐 Rule-R，将资源视为生命能量而非简单数值。资源冻结本质上是系统的“冥想”或“休眠”期，是系统对抗外部压力、维护内部稳定的必然演化。
*   **Builder (技术)**: 核心逻辑需在 L0 Auditor 监控下运行，防止冻结逻辑被绕过。MVP 阶段应仅针对非核心 Circle (7-10) 实施，并为 L0/L1 预留 5% 的“绝对保留区”。
*   **Devil (风险)**: 必须防止“冻结死锁”，即冻结逻辑本身因资源枯竭而无法运行。引入“分层解冻”和“防攻击冷却时间”，确保修复脚本拥有执行优先级。
*   **Keeper (运维)**: 冻结日志需强制同步至 3PC 备份。任何在冻结期间被挂起的任务，需具备“状态快照”以便解冻后无缝恢复。

---

*Link: [.conductor/tracks/economics_freeze_mechanics_20260226/index.md](../../../../.conductor/tracks/economics_freeze_mechanics_20260226/index.md)*

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
