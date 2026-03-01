---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Codex'
Authority: 09-output/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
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



# Analysis: Unified-Workflow-Hub (Strategy Layer)

## 1. Overview
`Unified-Workflow-Hub` is a high-level **Strategy Layer (Prefrontal Cortex)** defined as a Claude Code Skill. It acts as the central router and orchestrator for AI workflows, directing intent to specialized subsystems.

- **Location**: `/Users/xiamingxing/Workspace/Local-Skills/Unified-Workflow-Hub`
- **Type**: Markdown-based Skill (DSL)
- **Runtime**: Hosted by Claude Code (no internal Python/TS runtime found).

## 2. Core Architecture

The Hub is structured around **6 Subsystems** and **5 Workflows**.

### 2.1 Six Subsystems
1.  **PerceptionSystem**: Information gathering (Search, Research, OSINT).
2.  **ThinkingSystem**: Cognitive processing (FirstPrinciples, Council, RedTeam).
3.  **PlanningSystem**: Strategy formulation (Decomposition, Dependency, Resource).
4.  **ExecutionSystem**: Action taking (Execution, Tracking, State).
5.  **VerificationSystem**: Quality control (Code, Logic, Result).
6.  **ReflectionSystem**: Learning & Improvement (Retro, Knowledge).

### 2.2 Five Core Workflows
1.  **QuickCheckWorkflow** (⭐): Fast validation.
2.  **ThinkPlanWorkflow** (⭐⭐): Analysis and planning.
3.  **ExecuteVerifyWorkflow** (⭐⭐⭐): Action with verification.
4.  **AnalysisPlanWorkflow** (⭐⭐⭐⭐): Deep dive research and strategy.
5.  **FullCycleWorkflow** (⭐⭐⭐⭐⭐): End-to-end lifecycle (Perception → Reflection).

### 2.3 Intelligent Routing
- **Intent Analysis**: Extracts keywords and complexity.
- **Workflow Matching**: Maps intent to one of the 5 workflows.
- **Capability Routing**: Dispatches to specific subsystems.

## 3. Integration Surface

### Interface
- **Natural Language Triggers**: "完整", "深入分析", "检查", "规划".
- **Skill Structure**: Defines capabilities like `PerceptionSystem/DeepResearch` which map to underlying tools or prompts.

### Data Flow
- **Input**: User natural language query.
- **Process**: Router selects Workflow → Workflow calls Subsystems → Subsystems call Tools.
- **Output**: Structured reports, plans, or execution results.

## 4. Genesis Integration Role
As the **Strategy Layer**, this Hub:
- **Perceives** the user's high-level intent.
- **Thinks** about the approach using high-level models.
- **Plans** the execution steps.
- **Delegates** the concrete execution to the Mechanics Layer (`agent-toolkit`).

## 5. The "Missing Link"
Since the Hub is a Skill (Prompt) and the Toolkit is a Library (Code), a **Bridge Runtime** is required. The Hub cannot "import" the Toolkit directly. It must call a Tool (CLI/MCP) that wraps the Toolkit.
