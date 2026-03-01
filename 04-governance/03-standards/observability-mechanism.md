---
Type: Standard
Status: DRAFT
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 04-governance/03-standards/INDEX.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L2
Constraint: STRATEGIC
---

> Meta-Mechanism Reference: 06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md

## 0. 形式化摘要 ≝

```
Observabilitymechanism ≝ { ... }
```



# Observability Mechanism (M6)

## 1. Definition
The Observability Mechanism defines the standard for system visibility, monitoring, and diagnostics. It ensures that the system's internal state can be inferred from its external outputs.

## 2. Principles (L0 Derived)
- **Visibility is Security**: You cannot secure what you cannot see.
- **Telemetry First**: Design systems with observability as a first-class citizen.
- **Contextual Awareness**: Metrics must be linked to context (Trace/Log).

## 3. Requirements
1.  **Metrics**: Collect quantitative data on system performance and health.
2.  **Logs**: Record discrete events with structured context.
3.  **Traces**: Track request flows across system boundaries.
4.  **Alerting**: Proactive notification of anomalies.

## 4. Implementation Guidance
- Use `Telemetry-First Protocol` (L2) for implementation patterns.
- Integrate with `Argus` for external monitoring.

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
