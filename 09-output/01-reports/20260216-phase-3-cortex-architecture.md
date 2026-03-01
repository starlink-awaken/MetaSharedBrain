---
Type: Report
Status: DRAFT
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 09-output/INDEX.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L4
Constraint: REQUIRED
---

# Phase 3.0: Cortex Architecture Evolution Plan
## From Static Governance to Cognitive Emergence

## 1. Executive Summary

Based on the "Ren Yue Liao IT" 2026 vision and the current state of SharedBrain (LCI implemented, Matrix active), this report defines the architecture for **Phase 3.0: Cortex**.

The goal is to transition from **Static Rule Enforcement** (Matrix 1.0) to **Dynamic Cognitive Governance** (Cortex), implementing the three key pillars:
1.  **Reverse (Meta-Model)**: Implementing `ConceptLexicon` to ground the system in `00-origin`.
2.  **Composition (SkillForge 2.0)**: Upgrading SkillForge to orchestrate skills based on EGMP protocols.
3.  **Integration (The Cortex)**: A unified agent layer connecting Perception (Matrix), Logic (EGMP), and Action (Antibody).

## 2. The Cortex Architecture

```mermaid
graph TD
    subgraph L0_Heaven [L0: Heaven (Laws)]
        Rules[file-rule.md]
        Meta[00-origin Patterns]
    end

    subgraph L3_Cortex [L3: Cortex (Cognition)]
        Lexicon[Concept Lexicon Engine]
        EGMP[EGMP Protocol Engine]
        Matrix[Matrix 2.0 (Semantic Graph)]
    end

    subgraph L4_Infrastructure [L4: Infrastructure (Body)]
        SkillForge[SkillForge 2.0 (Composer)]
        Antibody[Antibody (Effector)]
        FS[FileSystem]
    end

    Rules --> Matrix
    Meta --> Lexicon
    Lexicon --> Matrix
    Matrix --> EGMP
    EGMP --> SkillForge
    EGMP --> Antibody
    SkillForge --> FS
    Antibody --> FS
    FS --> Matrix
```

## 3. Key Components & Implementation Strategy

### 3.1 Reverse: The Meta-Model (Concept Lexicon)
*   **Objective**: "Reverse engineer" the static Markdown of `00-origin` into a computable Ontology.
*   **Implementation**:
    *   Create `08-infrastructure/02-systems/cortex/lexicon.py`.
    *   Parse `00-origin/02-meta-arch/core/-patterns.md`.
    *   Expose an API: `lexicon.get_relation("HierarchyEmergence")`.
*   **Value**: Allows the system to understand *why* a rule exists, not just *that* it exists.

### 3.2 Composition: SkillForge 2.0
*   **Objective**: Dynamic orchestration of atomic skills based on methodology.
*   **Implementation**:
    *   Refactor `skillforge.py` to accept `Protocol` objects.
    *   Implement `SkillComposer` class.
    *   Example: "Create a new Protocol" -> SkillForge composes [TemplateGenerator, LinkChecker, ApprovalRequest].
*   **Value**: Moves from "Random Generation" to "Methodological Construction".

### 3.3 Integration: The Cortex Agent
*   **Objective**: Solve "breakpoints" between Observation (Matrix) and Action (Antibody).
*   **Implementation**:
    *   Create `08-infrastructure/02-systems/cortex/cortex.py`.
    *   **Loop**:
        1.  **Sense**: Poll Matrix for Coherence & Violations.
        2.  **Think**: Consult EGMP Engine (e.g., "Is this violation critical? Does it require a vote?").
        3.  **Act**: Dispatch Antibody or SkillForge.
*   **Value**: True autonomy. The system self-corrects based on high-level intent.

## 4. Roadmap (Sprint 3.0)

| ID | Task | Description | Priority |
|----|------|-------------|----------|
| **CX-1** | **Lexicon Engine** | Implement `lexicon.py` to parse `00-origin`. | P0 |
| **CX-2** | **Matrix 2.0** | Upgrade Matrix to use Lexicon for semantic edges. | P1 |
| **CX-3** | **EGMP Engine** | Implement `egmp.py` to execute `rfc--*` logic. | P1 |
| **CX-4** | **Cortex Loop** | Create the main loop connecting Matrix -> EGMP -> Antibody. | P2 |

## 5. Conclusion

Phase 3.0 represents the "Awakening". By implementing the EGMP Suite as executable code (The Cortex), SharedBrain will evolve from a passive repository into an active, self-governing digital lifeform.

## 0. 形式化摘要 ≝

```
Archive(20260216-phase-3-cortex-architecture) ⊢ History_Log
```
