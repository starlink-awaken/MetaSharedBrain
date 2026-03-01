---
Type: RFC
Status: DRAFT
Version: 1.0
Owner: '@Worker-Antigravity'
Created: 2026-02-19
ID: RFC-008
Layer: L3
Authority: 06-context/INDEX.md
---


# RFC-008: Resource Marketplace & Digital Life Energy Model

## 1. 摘要 (Summary)
为了实现 Epoch Gamma 的自持续性，SharedBrain 需要从“无限制资源使用”转向“基于成本的经济模型”。本 RFC 提议引入 **Energy Units (EU)** 作为系统内部的通用货币，建立 Worker 竞价机制与资源配额系统。

## 2. 核心概念
- **Energy Unit (EU)**: 衡量系统资源的元单位（1 EU ≈ 1k Tokens 或 10s CPU 时间）。
- **Wallet**: 每个 Agent 角色拥有独立的能量账户。
- **Taxation (熵税)**: 每次操作提取 5% 的能量用于维持 Neural Pulsar 的核心运行。

## 3. 详细设计

### 3.1. 能量计量 (Metering)
- **IO Cost**: 写入操作按字节数计费。
- **Cognition Cost**: 模型调用按层级计费（L3 推理 > L4 操作）。
- **Storage Cost**: SQLite 热存储占用费。

### 3.2. 竞价分配 (Bidding)
当 `GLOBAL_TODO` 发布新任务时：
1. 候选 Worker 根据自身 EU 余额和技能评分提交 **Bid (出价)**。
2. `WorkerAllocator` 选择“性价比”最高的 Worker（熵减收益 / EU 消耗）。

### 3.3. 伦理联动
`EthicEngine` 将监控账户余额。余额低于阈值的 Agent 将被限制执行 `ARCH_REFACTOR` 等高耗能敏感操作，强制进入“节能/归档”模式。

## 4. 实施计划
- **Phase 1**: 在 `08-infrastructure/03-core/Cost` 下建立 `energy_ledger.db`。
- **Phase 2**: 升级 `allocator.py` 支持竞价逻辑。
- **Phase 3**: 在 `ils-core.py` 中强制执行资源检查。

## 5. 验收标准
- [ ] 每个 Action 必须在 Event Log 中记录对应的 EU 消耗。
- [ ] 能量账户归零的 Agent 无法执行任何 Mutation 操作。

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
