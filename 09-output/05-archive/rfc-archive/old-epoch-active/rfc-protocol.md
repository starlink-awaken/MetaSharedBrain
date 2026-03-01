---
Type: Knowledge
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 04-governance/INDEX.md
Created: 2026-02-15
Updated: '2026-02-15'
Layer: L3
---


## 0. 形式化摘要 ≝

```
Rfcprotocol ≝ { ... }
```

---

# 📜 RFC 协议 (Request for Comments Protocol) — L2 治理层

**L1 标准**: [文档标准](../../../../04-governance/03-standards/document-standard.md)

---

## 形式化摘要 ≝

```
RFC_Protocol : Protocol ⊂ Dynamics
内涵  ≝ {PreCheck, Drafting, BoardReview, Consensus, Deployment}
外延  ≝ {p | p ∈ Workflow ∧ governs(p, SystemEvolution)}
公理  ≝
    (P1) ∀rfc ∈ RFC: reasoning_score(rfc) ≥ 0.60 ⊢ Protocol-T
    (P2) ∀rfc ∈ RFC: naming(rfc) == ^rfc--[a-z-]+--[0-9]{8}.md$
    (P3) ∀decision ∈ L0_L1: mustApprovedBy(@Prime) ∧ BoardConsensus(Majority)
    (P4) □(transparency ∧ traceability ∧ atomicity)
前置  ⊣ {04-governance/03-standards/protocol-t-standard.md}
衍化  ⊢ {L3: Strategy, L4: Execution}
```

---

## 1. 协议目标 (Objectives)

1. **思维完整性**: 强制要求所有 RFC 必须通过十柱分析 (Protocol-T)，避免浅层修改。
2. **变更原子性**: 确保一个 RFC 对应一个逻辑完整的变更。
3. **可审计性**: 通过标准的 `Double-Hyphen` 命名实现全生命周期的自动化追踪。

---

## 2. 核心工作流 (Standard Workflow)

### 阶段 0：前置思辨 (Pre-Check) ⛔

在发起 RFC 之前，必须执行 **Protocol-T (十柱覆盖协议)**。

- 若 Tier-1 (00, 02, 03) 无法闭环，禁止进入 Drafting 阶段。

### 阶段 1：草拟 (Drafting)

- **命名**: 必须遵循 `rfc--[slug]--[yyyy-mm-dd].md`。
- **存储**: 初步放置于 `06-context/30-areas/rfc/active/`。
- **内容**: 必须包含背景分析、具体的 `diff` 推演、以及对十柱矩阵的影响评估。

### 阶段 2：董事会审议 (Board Review)

通过 `@Board` 触发多角色评审：

- **@Builder**: 技术可行性与工程 ROI。
- **@Devil**: 极端情况下的安全风险与逻辑漏洞。
- **@Sage**: 架构对齐与哲学一致性。

### 阶段 3：共识与决策 (Decision)

- **L0 (天道) / L1 (愿景) 变更**: 必须获得 @Prime 签署（🔴 SEALED）。
- **L2 (治理) / L3 (实施) 变更**: 获得 Board 多数通过即可进入实施。

---

## 3. 存储与归档规约

| 状态          | 路径                           | 备注             |
| :------------ | :----------------------------- | :--------------- |
| **Active**    | `06-context/30-areas/rfc/active/`    | 正在实施或审议中 |
| **Archive**   | `06-context/30-areas/rfc/archive/`   | 已实施或已废弃   |
| **Templates** | `06-context/30-areas/rfc/templates/` | 基础模板         |

---

## 4. 冲突处理 (Conflict Resolution)

若 RFC 内容与 L0 元规则（Rule-R/T/I）冲突：

1. **INT-0 阻断**: 修改提案以符合元规则。
2. **神圣豁免**: 若必须突破元规则，则该 RFC 必须标记为 `BREAKING_AXIOM`，且仅能由 @Prime 亲自执行。

---

_Last Updated: 2026-02-15 by @Worker-Antigravity_
_Deducted from L0 GovernanceLaw._