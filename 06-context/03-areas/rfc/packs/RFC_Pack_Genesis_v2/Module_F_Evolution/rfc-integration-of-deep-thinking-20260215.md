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



# RFC: Integration of Deep Thinking (System 2)

## 1. Context
Analysis of "Deep Learning & Thinking" (A-Mem, HippoRAG) reveals that SharedBrain needs a dedicated **System 2 (Slow Thinking)** mechanism to complement the **System 1 (Fast Thinking)** provided by LLMs.

## 2. Proposal
Integrate **Dual Process Theory** into the Tri-Brain Model.

### 2.1 The Slow Thinking Loop
Define a standard protocol for complex tasks:
1.  **Pause**: Reflex Brain intercepts complex intent.
2.  **Recall**: Hippocampal Brain performs **Graph Walk** (PPR) to retrieve context.
3.  **Reason**: Cognitive Brain generates a **Plan** (Trajectory).
4.  **Act**: Mechanics Layer executes the plan.
5.  **Reflect**: Hippocampal Brain **Evolves** memory based on the result.

### 2.2 Component Upgrades

#### A. Memex (The Hippocampus)
- **Upgrade**: Add `GraphEngine` (NetworkX or simple Adjacency List).
- **Function**: Implement **A-Mem** logic (Note Construction -> Link Generation -> Memory Evolution).

#### B. Reflex (The Router)
- **Upgrade**: Add `IntentClassifier` (Regex + Light LLM).
- **Function**: Distinguish between "Quick Command" (System 1) and "Deep Query" (System 2).

## 3. Impact on Phase 2
- **Sprint 2.4 (Memex)** becomes critical. It is no longer just an indexer, but an **Active Memory System**.
- **Sprint 2.5 (Reflex)** needs to focus on **Routing**, not just Event Bus.

## 4. Roadmap
- **Week 3**: Prototype `GraphEngine` in Memex.
- **Week 4**: Implement `IntentClassifier` in Reflex.