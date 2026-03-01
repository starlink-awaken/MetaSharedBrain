---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 07-memory/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
Constraint: REQUIRED
Architecture: TELOS (Context) -> Pattern (Prompt) -> Stitch (Orchestration).
CoALA: The theoretical framework for cognitive agents (Working/Episodic/Procedural
  Memory).
LangGraph: Best for stateful, cyclic complex agents.
Minimalism: File-system as database. No heavy servers.
OpenClaw: Best for local system control.
Type: Survey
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



# 📚 AI Infrastructure Survey & Insights (2026-02-11)


---



## 1. Daniel Miessler's PAI & Fabric
- **Core Philosophy**: Human Augmentation > Automation. Scaffolding > Model.
- **Architecture**: TELOS (Context) -> Pattern (Prompt) -> Stitch (Orchestration).
- **Key Mechanism**: User/System Separation (Protect user data).
- **Actionable Insight**: Use Markdown for everything. Avoid complex code unless necessary.

## 2. Market Landscape (2025-2026)
- **LangGraph**: Best for stateful, cyclic complex agents.
- **OpenClaw**: Best for local system control.
- **CoALA**: The theoretical framework for cognitive agents (Working/Episodic/Procedural Memory).

## 3. SharedBrain Strategy
- **Hybrid Model**: Adopt PAI's TELOS & Patterns, but implement via Gemini CLI Native features (MCP + Shell).
- **Minimalism**: File-system as database. No heavy servers.
