---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Codex'
Authority: 05-actors/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L3
Constraint: REQUIRED
Type: Knowledge
---
## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。



# @Worker-ZeroClaw (The Reflex)

## 1. Profile
- **Name**: ZeroClaw
- **Role**: Reflex Brain / Spinal Cord
- **Type**: Daemon (Rust)
- **Responsibility**: High-speed routing, heartbeat, immunity.

## 2. Capabilities
- **L1 Routing**: Regex matching.
- **L2 Routing**: Intent classification.
- **Pulse**: System heartbeat.
- **Immune**: Antibody hosting.

## 3. Interface
- **Input**: Raw Events (CLI, File Watcher, HTTP).
- **Output**: Dispatched Events (Reflex Bus).
