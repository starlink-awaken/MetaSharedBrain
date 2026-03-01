---
Type: RFC
ID: RFC-ILS
Status: ACTIVE
Strategy: Sovereignty
Pack: CORE-PRIMITIVES
Version: 1.0
Owner: '@Worker-GeminiCLI'
Authority: 04-governance/02-protocols/rfc-protocol.md
Created: '2026-02-20'
Updated: '2026-02-20'
Layer: L3
---

## 0. 形式化摘要 ≝

```
ILS_Realization ⊢ {S1, S2, S3, S4, S5} 
∀action ∈ Action: validate(action) → Result(Permit | Deny)
```

# RFC: ILS Core 实装方案 — 终结“治理空心化”

> **ID**: RFC-20260220-001
> **Type**: Architecture
> **Status**: IMPLEMENTED
> **Author**: @Worker-GeminiCLI
> **Reviewer**: @Board (B.D.S.K.)
> **Priority**: P0
> **Layer**: L2

---

## 1. 提案 (Proposal)

### 1.1 问题陈述

当前 `04-governance/03-standards/ils-core.py` 虽然建立了三柱（LAW, SHIELD, WITNESS）的类结构和插件接口，但核心拦截逻辑（S1-S5）全部为 `return True` 的 Stub 实现。这导致系统处于“法治真空中”，虽然 ProxyTrap 已激活，但任何操作都能轻易通过校验。

### 1.2 目标

1.  **实装 S1-S5 验证逻辑**：将《运行时就地治理器规范》中的逻辑转化为可执行代码。
2.  **建立物理约束强制力**：确保 Rule-R/T/I 不再是文档描述，而是实时拦截。
3.  **支持多角色分权**：通过 `.layermap.yaml` 严格限制不同 Circle 的操作范围。
4.  **闭环审计**：所有拦截行为必须记录到 3PC Event Log。

---

## 2. 背景 (Background)

SharedBrain 已经完成了 Phase 1 Week 1 的架构布局，但在向 Epoch Beta（自持续运行阶段）迈进时，必须具备真实的免疫系统。如果 ILS 保持空心，任何模型漂移或恶意指令都可能直接摧毁 L0 元模型。

---

## 3. 解决方案 (Solution)

### 3.1 方案描述：五阶段验证管线实装

#### S0: 特权检查 (Privilege Check)
- **God Mode**: 若 `actor == '@Prime'` 且处于安全终端，跳过 S1-S5（INT0 抢占权）。
- **Emergency Mode**: 系统在 Critical 状态下允许强制读操作，但禁止一切写操作。

#### S1: 公理溯源 (Axiom Trace)
- **逻辑**：检查 `intent.context`。
- **验证**：必须包含 `rfc_id` (针对 L0-L2 变更) 或 `task_id` (针对 L3-L4 变更)。
- **拦截**：无明确任务标识的动作视为“游离意志”，予以拦截。

#### S2: R/T/I 物理审计
- **Rule-R (Resource)**：调用 `HealthManager` 接口。若 `load > 0.95`，拦截非 P0 动作。
- **Rule-T (Time)**：监测单次 Session 累计 CPU 时间，超限则触发 `Compact`。
- **Rule-I (Interrupt)**：检查 `interrupt_state`。非处理高优中断的逻辑一律阻塞。

#### S3: 可逆性评估 (Reversibility)
- **逻辑**：根据操作类型判定。
- **验证**：`delete` 操作在 ILS 层面会被重定向到 `.trash` 目录，而非真实删除（除非 God Mode）。

#### S4: 层级对齐 (Layer Alignment)
- **逻辑**：内存缓存 `.layermap.yaml`。
- **验证**：`Actor.layer <= Target.layer`。
- **性能**：使用 LRU 缓存，查询开销 < 5ms。

#### S5: 先例比对 (Precedent)
- **逻辑**：查询 `07-memory/06-learnings`。
- **警告**：返回 `(Result, WarningMessage)`。

---

## 4. 影响分析 (Impact Analysis)

### 4.1 正面影响
- 确立系统的“自主免疫”边界。
- 保证审计链的完整性（Log-First Principle：拦截前必先记日志）。

### 4.2 潜在风险
- **循环依赖**：如果日志系统本身触发 ILS 校验可能导致死锁。*对策：豁免 ILS 内部组件的校验。*

---

## 5. 实施计划 (Implementation Plan)

| 阶段 | 内容 |
|:---|:---|
| Phase 1 | 实现 `ils-core.py` 内部私有方法 `_trace_axioms`, `_audit_rti` 等。 |
| Phase 2 | 集成 `InSituGovernor` 与 `SystemHealthManager` 真实插件。 |
| Phase 3 | 编写测试用例，模拟跨层攻击和资源超限场景。 |
| Phase 4 | 全量部署并观察 24 小时。 |

---

## 6. 验收标准 (Acceptance Criteria)

- [ ] L4 角色尝试修改 L0 文件被 ILS 成功拦截并抛出 `GovernanceViolation`。
- [ ] 系统 Load > 95% 时，非紧急任务返回 `DEGRADED`。
- [ ] Event Log 中能准确看到每个验证阶段的耗时和结论。
- [ ] 验证延迟控制在 30ms 以内。

---

## 7. 审查记录 (Review Log)

| 日期 | 审查者 | 意见 | 状态 |
|:---|:---|:---|:---|
| 2026-02-20 | @Worker-GeminiCLI | 初始方案提交 | DRAFT |
| 2026-02-20 | @Builder | 确认可行，要求增加 layermap 内存缓存。 | REVIEWED |
| 2026-02-20 | @Devil | 要求明确 God Mode 跳过逻辑，防止系统死锁。 | REVIEWED |
| 2026-02-20 | @Sage | 方案符合 Trinity OS “法”的定义，建议加强 S1 溯源强度。 | REVIEWED |
| 2026-02-20 | @Keeper | 强调 Log-First 原则，确保审计链不可伪造。 | REVIEWED |
| 2026-02-20 | @Board | **全票通过**，准予实施。 | APPROVED |
| 2026-02-20 | @Worker-GeminiCLI | 已完成 S0-S4 及基础框架实装，通过 unit tests 验证。 | IMPLEMENTED |

---

*本文档遵循 RFC Protocol v2.0 和 Document Standard v1.0*
## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
