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



# RFC: Cognitive Architecture Evolution (The Tri-Brain Model)

## 1. Context
We have successfully established the **Bi-Cameral Mind** (Strategy + Mechanics) and the **Autonomic Nervous System** (Pulse + Immune). However, recent research (A-Mem, HippoRAG, Intent Routing) suggests our cognitive architecture can be further optimized.

## 2. Theoretical Iteration: The Tri-Brain Model

We propose evolving from a "Bi-Cameral" model to a **Tri-Brain Model**, integrating advanced memory and routing mechanisms.

### 2.1 The Three Brains
1.  **The Reflex Brain (L1/L2 Routing)**:
    *   **Concept**: Zero-cost, high-speed routing.
    *   **Implementation**: Regex/Static rules in `Genesis Cortex Bridge`.
    *   **Role**: Handles "System Commands" (e.g., `--version`, `clear`) without invoking the LLM.
2.  **The Cognitive Brain (Strategy + Mechanics)**:
    *   **Concept**: Deep reasoning and rigorous execution.
    *   **Implementation**: `Unified-Workflow-Hub` + `Agent Toolkit`.
    *   **Role**: Handles complex tasks requiring planning and tool use.
3.  **The Hippocampal Brain (Memex)**:
    *   **Concept**: Dynamic memory organization (A-Mem/HippoRAG).
    *   **Implementation**: `Memex` (Module F).
    *   **Role**: Pattern separation (Storage) and Pattern completion (Retrieval).

## 3. Key Architectural Updates

### A. Intent Routing (The Reflex Brain)
*Inspired by EchoMindBot*
- **Problem**: "Full Injection" of tools wastes tokens and dilutes attention.
- **Solution**: Implement a **3-Layer Router** in the Bridge.
    - **L1 (Reflex)**: Regex match -> Direct response.
    - **L2 (Router)**: Semantic classification -> Load specific Tool Subset.
    - **L3 (Cortex)**: Full LLM execution with minimal context.

### B. Dynamic Memory (The Hippocampal Brain)
*Inspired by A-Mem & HippoRAG*
- **Problem**: Flat file memory (`07-memory`) lacks semantic connectivity.
- **Solution**: Transform `Memex` into an active **Zettelkasten** system.
    - **Note Construction**: Auto-generate keywords/context for every file.
    - **Link Generation**: Auto-link new notes to existing ones (Top-k retrieval).
    - **Memory Evolution**: Update existing notes when new related info arrives.

### C. Reasoning Trajectories
*Inspired by Troubleshooting Agent*
- **Insight**: Knowledge is not just "Facts" but "Reasoning Paths".
- **Action**: `SkillForge` should capture **Trajectories** (Problem -> Hypothesis -> Verification -> Solution) and store them as graph paths in Memex.

## 4. Implementation Roadmap (Phase 2 Extension)

### Sprint 2.5: The Reflex (Router)
- Implement `IntentRouter` in `Genesis Cortex Bridge`.
- Define L1/L2 rules for common tasks.

### Sprint 2.6: The Hippocampus (Memex Core)
- Implement `NoteConstructor` (LLM-based metadata extraction).
- Implement `LinkGenerator` (Semantic similarity + LLM verification).

### Sprint 2.7: The Trajectory (Case Library)
- Upgrade `SkillForge` to extract "Reasoning Trajectories" from logs.

## 5. Conclusion
This iteration moves SharedBrain from a "Tool-Using Agent" to a "Cognitive Organism" with efficient attention management and dynamic memory evolution.