---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 04-governance/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L2
Constraint: REQUIRED
---

---


## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---


# 📜 Draft Amendment: The Law Commission
**Status**: RATIFICATION (Pending Enactment)
**Date**: 2026-02-11
**Subject**: Establishing a Hybrid Legal System for Meta-Cognition Evolution

---

## 1. 目的 (Purpose)
本修正案旨在建立一套**"周期性收敛" (Periodic Convergence)** 机制，解决系统演化中的 "僵化" (Rigidity) 和 "混乱" (Entropy) 二元对立问题。

## 2. 核心机制 (Mechanism)

### 2.1 双层法律体系 (Two-Tier System)

*   **Tier 1: Constitution (Hard Constraints)**
    *   **定义**: 不可变的系统基石。
    *   **载体**: `Constitution/Charter.md`, `Roles/*/PROFILE.md`
    *   **修改权限**: 仅限 "Law Commission" (委员会季度会议)。
    *   **修改频率**: 低 (每季度)。

*   **Tier 2: Case Law (Soft Patterns)**
    *   **定义**: 上下文敏感的动态判例。
    *   **载体**: `Memories/Learnings/Patterns.md`
    *   **修改权限**: Keeper (自动捕获) + User (反馈)。
    *   **有效期**: **Sunset Clause (日落条款)** —— 默认 90 天。过期自动失效。
    *   **生命周期状态**:
        *   `HARVESTED`: 新捕获 (Keeper 自动标记)。
        *   `ACTIVE`: 生效中 (Confidence > 0.5)。
        *   `MATURE`: 成熟 (Confidence > 0.8，具备晋升资格)。
        *   `EXPIRED`: 已过期 (90天自动触发，默认删除)。
        *   `ARCHIVED`: 归档 (特殊价值保留，90天后默认删除，可申请永久保留)。

### 2.2 Law Commission (法典编纂委员会)

*   **组成**:
    *   **Chair (执行主席)**: @Keeper (负责提案与流程)。
    *   **Supreme Court (终审法官)**: User (负责最终裁决)。
    *   **Advisors**: Sage (Strategy), Devil (Risk).
*   **职责**:
    1.  **Review**: 每季度审查 `Patterns.md` 中 `Status: MATURE` 的判例。
    2.  **Codify (收敛)**: 将通过审查的判例 "晋升" 为 Constitution 条款。
    3.  **Purge (重置)**: 将已晋升或过期的判例移出 `Patterns.md`。

### 2.3 User Participation (用户参与机制)

*   **季度会议参与方式**:
    1.  **议程通知**: 会议前 7 天收到 `@User` 的议程提醒。
    2.  **投票权**: 对 MATURE 状态的 Pattern 投 "支持 / 反对 / 延期"。
    3.  **抢救权**: 过期前 7 天可申请延期 (每次最长 30 天)。
    4.  **日落提醒**: 自动在 Pattern 过期前 7 天发送提醒通知。

### 2.4 Pattern 日落处理规则

*   **自动清理**: EXPIRED 状态的 Pattern 默认删除。
*   **降级保留**: Confidence 0.6-0.8 的 Pattern 自动降为 ARCHIVED。
*   **永久保留**: User 可标记特定 Pattern 为永久保留 (不参与 Purge)。

## 3. 实施步骤 (Implementation)

1.  **Create**: 建立 `Memories/Learnings/Patterns.md` (初始为空)。
2.  **Update**: 修改 `Roles/Keeper/PROFILE.md`，增加 "Pattern Harvesting" 职责。
3.  **Update**: 修改 `Protocols/H-Heartbeat.md`，增加 "Quarterly Constitutional Convention" 流程。

---

*Signed by the Interim Board of Directors*
@Sage, @Devil, @Builder, @Keeper
