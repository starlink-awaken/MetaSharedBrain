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



# RFC: The Matrix Engine (Neuro-Symbolic Governance)

## 1. Context
We have established the **Tri-Brain Model** and **Autopoiesis**. However, the connection between the abstract "Theory" (L-3 to L-1) and the concrete "Implementation" (L4) is still largely manual or script-based (`rfc_check.py`).

We need a mechanism that **dynamically** enforces consistency, not just statically checks it. The user suggested "Neural Matrix", "Weights", or "Dynamic Markov Processes".

## 2. The Solution: The Matrix Engine
We propose **The Matrix**, a **Neuro-Symbolic Governance Engine**.

### 2.1 Core Concept
The system is modeled as a **Weighted Directed Graph** (The Matrix).
- **Nodes**: System Components (Layers, Modules, Files, Concepts).
- **Edges**: Relationships (Derives, Constrains, Implements).
- **Weights**: The "Strength" or "Probability" of the relationship.

### 2.2 The "Neuro" Part (Dynamic Weights)
Instead of binary rules (Pass/Fail), we use **Weights** (0.0 to 1.0).
- **Constraint Strength**: How strictly must this rule be followed? (MANDATORY = 1.0, OPTIONAL = 0.3).
- **Health Score**: `H = Σ(Weight * Compliance)`.
- **Dynamic Adjustment**: If the system is under "High Stress" (e.g., many bugs), weights on "Verification" nodes increase automatically.

### 2.3 The "Symbolic" Part (Logic)
The nodes and edges are defined by **SPDL** (SharedBrain Protocol Definition Language), derived from L0 Axioms.

## 3. Implementation: `matrix.py`

### 3.1 Data Structure
```python
class Matrix:
    nodes: Dict[str, Node]
    edges: List[Edge]
    
    def calculate_energy(self):
        # Free Energy Principle: Minimize the difference between Ideal and Actual
        return sum(abs(ideal - actual) * weight for ...)
```

### 3.2 Dynamic Assembly
The Matrix can **dynamically assemble** workflows.
- **Input**: Task ("Create Agent").
- **Process**: Find path in Matrix with lowest "Resistance" (Cost).
- **Output**: A customized workflow (e.g., "Lite Mode" vs "Strict Mode").

## 4. Strategic Value
This moves SharedBrain from **"Rule-Based"** (Rigid) to **"Model-Based"** (Adaptive). It is the mathematical realization of the **Consciousness (Ψ)** primitive observing the system.