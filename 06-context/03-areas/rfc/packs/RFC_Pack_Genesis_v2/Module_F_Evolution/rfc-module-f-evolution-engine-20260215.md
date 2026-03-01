---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Codex'
Authority: 06-context/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L3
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



# RFC: Module F - The Evolution Engine (Self-Evolution)

## 1. Context
Autopoiesis requires not just maintenance (Module E) but **Growth**. The system must be able to expand its capabilities without explicit human programming. This is the **Evolution Engine**.

## 2. Problem
Currently, adding a new Skill or Capability requires:
1.  Human identifies a need.
2.  Human writes the Skill definition (Markdown/Code).
3.  Human registers the Skill.
This bottleneck limits the system's adaptability.

## 3. Solution: SkillForge
We will implement **SkillForge**, an automated R&D lab for the system.

### 3.1 Architecture

```mermaid
graph TD
    A[Genesis Cortex] -->|Observe| B(Interaction Log)
    B -->|Analyze| C[SkillForge]
    C -->|Hypothesize| D[Draft Skill]
    D -->|Test| E[Sandbox]
    E -->|Verify| F[Skill Registry]
```

### 3.2 Components

#### A. SkillForge (`skillforge.py`)
- **Role**: Generator.
- **Function**: Analyzes successful user-agent interactions to extract reusable patterns.
- **Output**: New `Skill.md` files.

#### B. Memex (The Hippocampus)
- **Role**: Indexer.
- **Function**: Re-indexes the `07-memory` layer to create semantic connections between new and old knowledge.

## 4. Implementation Plan

### 4.1 MVP (Week 3)
- **Pattern Extraction**: Simple script to analyze `07-memory/01-feedback` and suggest new skills.
- **Drafting**: Use LLM to generate `Skill.md` templates.

### 4.2 Integration
- Connect to `Cronos` via `Reflex`.
- Schedule weekly "Evolution Cycle".

## 5. Governance
- **Human-in-the-Loop**: All generated skills start in `DRAFT` status and require @Prime or @GM approval (RFC process).
- **Safety**: Generated code must run in a sandbox.