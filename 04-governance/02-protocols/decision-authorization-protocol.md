---
Type: Protocol
Status: DRAFT
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 04-governance/02-protocols/INDEX.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L2
---


> Meta-Mechanism Reference: 06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md

## 0. 形式化摘要 ≝

```
Decisionauthorizationprotocol ≝ { ... }
```



# Decision Authorization Protocol (DAP)

## 1. Overview
The Decision Authorization Protocol (DAP) implements the Decision Transparency Standard (M10). It defines the specific Role Authority Matrix and Decision Chain for SharedBrain.

## 2. Standard Reference (L1)
- **Standard**: `04-governance/03-standards/decision-transparency.md`
- **Principles**: Explicit Authority, Subsidiarity.

## 3. Role Authority Matrix

| Role | L-2 | L-1 | L0 | L1 | L2 | L3 | L4 | Decision Type |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **@Prime** | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | **Final** (Existential) |
| **@Board** | ✗ | ✗ | ✗ | ✓ | ✓ | ✓ | ✓ | **Strategic** (Direction) |
| **@GM** | ✗ | ✗ | ✓ | ✓ | ✓ | ✓ | ✓ | **Governance** (Rules) |
| **@Keeper** | ✗ | ✗ | ✗ | ✗ | ✓ | ✓ | ✓ | **Operational** (Daily) |
| **@Builder** | ✗ | ✗ | ✗ | ✗ | ✗ | ✓ | ✓ | **Execution** (Impl) |
| **@Worker** | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✓ | **Task** (Action) |

## 4. Decision Chain

1.  **Task Decision**: @Worker decides -> Logs in Task.
2.  **Execution Decision**: @Builder decides -> Logs in PR/Commit.
3.  **Operational Decision**: @Keeper decides -> Logs in Bulletin.
4.  **Governance Decision**: RFC Process -> @GM Approves -> Standard.
5.  **Strategic Decision**: @Board Review -> Majority Vote -> Strategy.
6.  **Final Decision**: @Prime Decree -> Axiom.

## 5. Escalation Rules

| Condition | Escalation Path |
| :--- | :--- |
| **Timeout (>48h)** | -> Next Level Up |
| **Disagreement** | -> Next Level Up |
| **Cross-Layer** | -> Highest Common Authority |
| **Emergency** | -> @Prime (God Mode) |

## 6. Override Protocol
In emergency situations (System Collapse, Security Breach):
1.  **Trigger**: @Prime or @Board (Unanimous).
2.  **Action**: Suspend normal protocols.
3.  **Record**: Log "Override Event" in `08-infrastructure/01-hive/Bulletin.md`.
4.  **Restore**: Return to normal state ASAP.

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
