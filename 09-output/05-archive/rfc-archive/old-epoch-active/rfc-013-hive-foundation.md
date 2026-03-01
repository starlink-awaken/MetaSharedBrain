---
Type: RFC
Status: DRAFT
Version: 1.0
Owner: '@Worker-Antigravity'
Created: 2026-02-19
ID: RFC-013
Layer: L3
Authority: 06-context/INDEX.md
---


# RFC-013: Hive Mind Foundation — Multi-Role Autonomy & Self-Organization

## 1. 摘要 (Summary)
SharedBrain 目前处于功能成熟期，但组织治理仍偏向“中心化干预”。本 RFC 提议建立 **Hive Mind (蜂巢意志)** 基座体系，实现从系统层面到角色层面的全链路自治。通过引入“数字合议制 (Digital Holacracy)”、量化 OKR 指标、以及自动化的分工与激励闭环，将 SharedBrain 打造为一个自我博弈、自发熵减的自组织生态系统。

## 2. 蜂巢基座架构 (Hive Pillars)

### 2.1. 组织意志 (Strategic Alignment - L1/L2)
- **OKR-Chain**: 自动将 L1 Vision (愿景) 转化为 L2 层的季度目标与关键结果。
- **KPI: Coherence Contribution Index (CCI)**: 量化每个 Agent 对系统一致性的实质贡献。

### 2.2. 角色自治 (Role Autonomy - L3)
- **Dynamic Roles**: 基于 `05-actors` 的角色定义不再是静态的，而是包含“职责范围、权限配额、EU 钱包、信用积分”的动态实体。
- **Self-Selection**: Worker 基于 `BiddingEngine` (RFC-008) 自发领用 `GLOBAL_TODO` 中的任务。

### 2.3. 过程控制 (Operational Governance - L2/L4)
- **Automated Workflow Hub**: 实现从任务发布 -> 竞价分发 -> 3PC 提交 -> 自动审批 (Consensus) -> 归档的全自动流水线。
- **Constraint Matrix**: 每一项操作受 `ProxyTrap` (物理) 与 `EthicEngine` (逻辑) 的双重硬约束。

## 3. 激励与奖惩 (Reward & Punishment)
- **Energy Rebates**: 完成高 Taste 代码或高一致性增益任务的 Worker 获得 EU 奖励。
- **Entropy Tax**: 对产生冗余代码或引起系统抖动的行为征收惩罚性 EU。
- **Pruning Mechanism**: 长期 CCI 低于阈值的 Worker 或技能将被自动“冷冻”或“注销”。

## 4. 实施路径
1. **[T1]**: 建立 `04-governance/05-hive-org/` 组织元数据中心。
2. **[T2]**: 升级 `allocator.py` 为 `hive_orchestrator.py`。
3. **[T3]**: 将 OKR 评分逻辑集成至 `pulsar.py` 的 P5 (Evolution) 阶段。

## 5. 验收标准
- [ ] 系统能够自发在无人工指令下处理 `GLOBAL_TODO` 中的 P2 任务。
- [ ] 实现了基于 CCI 的自动 Worker 优胜劣汰。

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
