---
Type: Protocol
Status: DRAFT
Version: '1.0'
Owner: '@Worker-Codex'
Authority: 04-governance/02-protocols/INDEX.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L2
---


> Meta-Mechanism Reference: 06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md

## 0. 形式化摘要 ≝

```
Resilienceprotocol ≝ { ... }
```



# Resilience Protocol (RP)

## 1. Overview
The Resilience Protocol defines the mechanisms for system stability, error handling, and recovery. It ensures that SharedBrain can withstand failures and degrade gracefully.

## 2. Standard Reference (L1)
- **Standard**: `04-governance/03-standards/meta-methodology-standard.md` (Validation)
- **Principles**: Anti-Fragility, Graceful Degradation, Fail Fast.

## 3. Error Handling Strategy

### 3.1 Error Classification
| Level | Type | Description | Action |
| :--- | :--- | :--- | :--- |
| **L1** | **Transient** | Temporary glitch (Network, Timeout). | Retry with Backoff. |
| **L2** | **Logic** | Code bug or invalid input. | Fail, Log, Alert. |
| **L3** | **System** | Component failure (DB down). | Circuit Break, Degrade. |
| **L4** | **Critical** | Data corruption, Security breach. | Emergency Stop (Panic). |

### 3.2 Retry Policy
- **Algorithm**: Exponential Backoff with Jitter.
- **Max Retries**: Default 3.
- **Scope**: Only for Idempotent operations (GET, PUT).

## 4. Circuit Breaker Pattern
- **State**: Closed (Normal) -> Open (Failed) -> Half-Open (Testing).
- **Threshold**: 5 failures in 10 seconds.
- **Recovery**: Try 1 request after 30 seconds.

## 5. Recovery Procedures
1.  **State Recovery**: Reload from last valid Checkpoint (NeuroFlow).
2.  **Data Recovery**: Restore from Backup (Mnemosyne).
3.  **Self-Healing**: ZeroClaw attempts to fix configuration/code.

## 6. Implementation Guidance
- Use `tenacity` (Python) or similar libraries for retries.
- Implement global exception handlers in `Cortex`.

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
