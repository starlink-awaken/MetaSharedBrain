---
Status: ACTIVE
Strategy: Sovereignty
Pack: ECONOMY-v1
Version: 1.0
Owner: '@Worker-Carrier'
Authority: .conductor/tracks/governance_trust_circles_20260226/spec.md
Created: "2026-02-26"
Updated: "2026-02-26"
Layer: L3
Constraint: REQUIRED
Type: RFC
ID: RFC--TRUST
---

# RFC: 信任圆环架构与 ZK-PoA 安全强化 (Trust Circles & ZK-PoA Hardening)

## 0. 元数据

- **RFC ID**: rfc--trust-circles-zkpoa-hardening--20260226
- **提议者**: @Worker-Carrier
- **状态**: APPROVED
- **影响层级**: L2 (治理层 - 协议与权限)

## 1. 问题陈述

随着 SharedBrain 逐渐向多 Agent 协同进化，当前的身份验证体系面临以下挑战：
- **静态权限不足**: 基于 `Circle-X` 的静态权限无法适应动态任务。
- **Agent 身份污染**: 如果一个低 Circle 的 Agent 获得了一次高层操作权限，缺乏有效的时间/空间隔离。
- **ILM (就地审计) 负载**: 对每个操作的实时审计如果过于频繁，会影响执行效率。

## 2. 提议方案

### 2.1 信任圆环 (Trust Circles)
- **动态闭环**: 为每个重大 Track 自动生成一个临时的“信任圆环”。
- **上下文共享**: 仅允许圆环内的 Agent 共享该任务的敏感上下文和提权权限。
- **任务销毁**: 当 Track 完成（COMPLETED）时，圆环自动解散，所有临时权限立即撤回。

### 2.2 ZK-PoA (零知识权限证明) 强化
- **行为指纹**: 除了密钥，引入 Agent 的“操作惯性”和“技术风格”作为验证维度。
- **分层证明**: Agent 在操作 L0/L1 层时，必须生成一个证明（Proof），证明其操作逻辑已通过 `Devil's Audit` 的本地模拟。
- **ILM 拦截器**: 在 `./brain` 入口处实现物理层的强制校验。

## 3. 备选方案

- **单一管理中心**: 由一个 Master Agent 管理所有权限（单点故障风险高）。
- **完全开放**: 仅靠 `./brain audit` 异步审计（滞后性太强，无法防御实时攻击）。

## 4. 影响分析

- **安全性**: 极大地减少了权限泄露的攻击面。
- **灵活性**: 支持跨 Circle 的临时高效协作。
- **开发成本**: 实现 ZK-based 证明生成与校验逻辑较为复杂。

## 5. 实施计划

1. **Circle 动态生成引擎开发**: 实现 Track 关联的权限工厂。
2. **审计指纹收集**: 开始记录 Agent 的历史操作模式作为基准。
3. **协议更新**: 更新 `04-governance/03-standards/capability-standard.md`。

## 6. 战略董事会分析 (B.D.S.K.)

*   **Sage (战略)**: 对齐 Axiom (S2)。信任圆环本质上是系统免疫系统在多主体环境下的动态演化。
*   **Builder (技术)**: 重点在于权限申请的平滑性。MVP 应明确为“基于 Track 的临时权限上下文隔离”。
*   **Devil (风险)**: 必须防止“信任劫持”。在高风险操作前，圆环需进行“双 Agent 确认” (2-Agent Consensus)。引入“紧急信任圆环 (Emergency Ring)”。
*   **Keeper (运维)**: 引入“权限回收幂等性”检查。信任圆环的生命周期必须自动化。所有提权记录应同步至 .l0_audit.db。

---

*Link: [.conductor/tracks/governance_trust_circles_20260226/index.md](../../../../.conductor/tracks/governance_trust_circles_20260226/index.md)*

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
