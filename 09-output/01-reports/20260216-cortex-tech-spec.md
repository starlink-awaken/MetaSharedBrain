---
Type: Technical Specification
Status: DRAFT
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 09-output/INDEX.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L4
Constraint: REQUIRED
---

# Cortex System Technical Specification
## Implementing "Reverse, Composition, Integration"

## 1. Overview

This document details the implementation of the **Cortex System** (Phase 3.0), designed to evolve SharedBrain from a static file repository into a cognitive digital lifeform.

**Core Philosophy**:
1.  **Reverse (逆向)**: `00-origin` (Markdown) -> `ConceptLexicon` (In-Memory Graph).
2.  **Composition (编排)**: `SkillForge` -> `SkillComposer` (Protocol-driven execution).
3.  **Integration (集成)**: `Matrix` + `Antibody` -> `Cortex` (Unified Sense-Think-Act Loop).

## 2. Architecture Modules

### 2.1 Module A: Concept Lexicon (The "Reverse" Engine)
**Location**: `08-infrastructure/02-systems/cortex/lexicon.py`

**Responsibility**:
*   Parse the `00-origin` directory.
*   Extract **Concepts** (Files/Headers) and **Relations** (Links/References).
*   Provide a queryable API for the Matrix.

**Data Structure**:
```python
@dataclass
class Concept:
    id: str          # e.g., "HierarchyEmergence"
    layer: str       # e.g., "L-2"
    definition: str  # Extracted text
    relations: List[str] # Linked concepts
```

**Key Algorithm**:
*   Scan `00-origin/**/*.md`.
*   Regex match `^#+ (.*)` for Concepts.
*   Regex match `~~[[...]]~~ (GHOST_LINK)` for Relations.

### 2.2 Module B: Matrix 2.0 (The "Integration" Bridge)
**Location**: `08-infrastructure/02-systems/matrix/matrix.py` (Upgrade)

**Responsibility**:
*   Load `ConceptLexicon`.
*   Map **Concepts** (Ideal) to **Nodes** (Reality).
*   Calculate **Semantic Coherence**: Does the file structure reflect the meta-patterns?

**New Metric**:
*   `SemanticGap`: Distance between `00-origin` definition and `08-infrastructure` implementation.

### 2.3 Module C: Cortex Loop (The "Brain")
**Location**: `08-infrastructure/02-systems/cortex/cortex.py`

**Responsibility**:
*   **Sense**: Run `Matrix.scan()`.
*   **Think**: Compare against `Lexicon`. Identify "Breakpoints" (e.g., a Pattern exists in Origin but has no Code).
*   **Act**: Trigger `Antibody` or `SkillComposer`.

## 3. Implementation Plan

### Step 1: The Lexicon (Reverse)
*   Create `lexicon.py`.
*   Implement `MarkdownParser`.
*   **Verification**: Can it list all 7 Meta-Patterns from `00-origin`?

### Step 2: The Cortex (Integration)
*   Create `cortex.py`.
*   Integrate `MatrixEngine` and `LawParser`.
*   **Verification**: Can Cortex report "System Coherence" using both Laws (L0) and Concepts (L-2)?

### Step 3: The Composer (Composition) - *Deferred to Sprint 3.1*
*   (Note: To keep this sprint focused, we will establish the *structure* for Composition but focus implementation on Reverse & Integration first.)

## 4. Self-Correction & Risk Analysis

*   **Risk**: Over-parsing Markdown is fragile.
    *   *Mitigation*: Stick to "Header 1/2" and "WikiLinks" as the only truth. Ignore body text for now.
*   **Risk**: Circular dependencies between Matrix and Cortex.
    *   *Mitigation*: Matrix is a *library* used by Cortex. Cortex is the *application*.
*   **Risk**: "Hallucinating" relations.
    *   *Mitigation*: Strict strict regex matching.

## 5. Success Criteria
1.  `lexicon.py` successfully loads the "Worldview" from `00-origin`.
2.  `cortex.py` runs a full cycle: Parse Origin -> Scan Reality -> Report Gaps.
3.  The system identifies that `08-infrastructure` implements `HierarchyEmergence` (or fails to).

## 0. 形式化摘要 ≝

```
Archive(20260216-cortex-tech-spec) ⊢ History_Log
```
