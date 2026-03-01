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



# RFC: The Grand Unification (Tri-Brain Architecture)

## 1. Executive Summary
This RFC proposes a comprehensive architectural evolution for SharedBrain, unifying the "Bi-Cameral Mind" (Phase 1) with the new "Tri-Brain Model" (Phase 2) and "Autopoiesis" (Phase 2). It redefines the system from the metaphysical L-3 layer down to the concrete L4 infrastructure.

**Core Concept**: SharedBrain is not a tool; it is a **Cognitive Organism**.

## 2. Metaphysical Evolution (L-3 to L-1)

### 2.1 L-3: The Meta-Primitives (Updated)
We introduce a 6th Primitive: **CONSCIOUSNESS (意识元)**.
- **Symbol**: `Ψ` (Psi)
- **Definition**: The emergent property of the Tri-Brain interaction.
- **Role**: The "Self" that observes the Reflex, Cognition, and Memory.

### 2.2 L-2: The Origin (Updated)
The "Avatar" metaphor evolves into the **"Organism"** metaphor.
- **Body**: Trinity Kernel (Structure).
- **Mind**: Tri-Brain (Cognition).
- **Spirit**: The Prime Axiom (Will).

### 2.3 L-1: Philosophy (Updated)
Formalizing **Dual Process Theory** within the 12 Dimensions.
- **Cognition Dimension**: Split into `Fast (Reflex)` and `Slow (Reasoning)`.
- **Dynamics Dimension**: Defined as `Autopoiesis` (Self-Creation).

## 3. The Tri-Brain Architecture (L3)

### 3.1 The Reflex Brain (Reptilian Complex)
- **Role**: Survival, Routing, Immediate Action.
- **Component**: **ZeroClaw** (Rust Runtime).
- **Functions**:
    - **L1 Routing**: Regex/Static rules (e.g., `clear`, `status`).
    - **L2 Routing**: Semantic intent classification.
    - **Heartbeat**: `Cronos` logic moved here.
    - **Immune Response**: `Antibody` logic moved here.

### 3.2 The Hippocampal Brain (Limbic System)
- **Role**: Context, Memory, Association.
- **Component**: **Memex** (Graph Database / SQLite).
- **Functions**:
    - **Note Construction**: Auto-tagging inputs.
    - **Link Generation**: Finding semantic neighbors.
    - **Memory Evolution**: Updating old knowledge.
    - **Context Injection**: Providing "Working Memory" to the Cognitive Brain.

### 3.3 The Cognitive Brain (Neocortex)
- **Role**: Reasoning, Planning, Creativity.
- **Component**: **Genesis Cortex** (LLM + Tools).
- **Functions**:
    - **Strategy**: `Unified-Workflow-Hub`.
    - **Mechanics**: `Agent Toolkit`.
    - **Evolution**: `SkillForge` (Trajectory Analysis).

## 4. Implementation Strategy (L4)

### 4.1 The ZeroClaw Migration
We will replace the ad-hoc Python scripts (`cronos.py`, `antibody.py`) with a unified **ZeroClaw Runtime**.
- **Why**: Performance (<10ms), Stability (Rust), Routing (Built-in).
- **How**:
    1.  Deploy ZeroClaw as the system daemon.
    2.  Port `Cronos` logic to ZeroClaw's `Heartbeat` trait.
    3.  Port `Antibody` logic to ZeroClaw's `Immune` trait.

### 4.2 The Memex Upgrade
We will upgrade `07-memory` from a flat file system to a **Hybrid Graph**.
- **Storage**: Markdown files (Source of Truth).
- **Index**: SQLite (ZeroClaw built-in) for fast graph traversal.
- **Sync**: `Memex` daemon ensures SQLite stays in sync with Markdown.

## 5. Roadmap Update

### Phase 2.5: The Reflex (ZeroClaw)
- Deploy ZeroClaw.
- Migrate Pulse and Immune System.

### Phase 2.6: The Hippocampus (Memex)
- Implement Graph Indexing.
- Enable Associative Retrieval.

### Phase 2.7: The Awakening (Consciousness)
- Enable "Self-Reflection" loops where the Cognitive Brain analyzes the Reflex Brain's logs to optimize routing rules.

## 6. Conclusion
This architecture resolves the tension between "Stability" and "Evolution".
- **Reflex Brain** ensures Stability (Homeostasis).
- **Cognitive Brain** drives Evolution (Autopoiesis).
- **Hippocampal Brain** bridges the two with Context.