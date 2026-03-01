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



# RFC: Genesis Cortex Bridge Protocol (Bi-Cameral Mind)

## 1. Context
Project Genesis aims to integrate two powerful external systems into SharedBrain:
1.  **Strategy Layer (Prefrontal Cortex)**: `Unified-Workflow-Hub` (Markdown Skill).
2.  **Mechanics Layer (Motor Cortex)**: `@starlink-awaken/agent-toolkit` (TypeScript Library).

Currently, these systems are disconnected. The Strategy Layer can "think" but cannot "act" using the rigorous engines of the Mechanics Layer.

## 2. Problem
- The Strategy Layer is a **Prompt/Skill** running in the Claude Code environment.
- The Mechanics Layer is a **Code Library** that requires a Node.js runtime.
- There is no direct way for a Markdown Skill to import a TypeScript library.

## 3. Solution: The Genesis Cortex Bridge
We will implement a **Node.js MCP Server** (`genesis-cortex-bridge`) that acts as the intermediary.

### Architecture
```mermaid
graph TD
    A[User] -->|Natural Language| B(Unified-Workflow-Hub Skill)
    B -->|Tool Calls| C[Genesis Cortex Bridge (MCP)]
    C -->|API Calls| D[@starlink-awaken/agent-toolkit]
    D -->|Execution| E[External World / System State]
```

### 3.1 Bridge Components
The Bridge will expose 6 high-level tools corresponding to the Hub's subsystems:

1.  **`cortex_perceive`**: Wraps Toolkit's search/research capabilities.
2.  **`cortex_think`**: Wraps `AlgorithmEngine` and `Fabric` patterns.
3.  **`cortex_plan`**: Wraps planning and decomposition logic.
4.  **`cortex_execute`**: Wraps `TeamManager` for task execution.
5.  **`cortex_verify`**: Wraps verification logic.
6.  **`cortex_reflect`**: Wraps `Telos` lifecycle and memory updates.

### 3.2 Data Protocol
- **Input**: JSON objects matching the tool schemas.
- **Output**: Standardized JSON responses with `status`, `data`, and `metadata`.
- **Context**: Passed via `session_id` to maintain state across calls.

## 4. Implementation Plan

### 4.1 Bridge Runtime
- **Location**: `08-infrastructure/02-systems/genesis-cortex/`
- **Stack**: Node.js + TypeScript + MCP SDK.
- **Dependencies**: `@starlink-awaken/agent-toolkit`, `@modelcontextprotocol/sdk`.

### 4.2 Skill Update
- **Location**: `Unified-Workflow-Hub/skill/SKILL.md`
- **Change**: Add instructions to prefer `cortex_*` tools over generic text generation for complex tasks.

## 5. Benefits
- **Rigorous Execution**: Strategy is backed by code, not just hallucination.
- **State Management**: The Toolkit manages state (Telos) which the Skill can read/write.
- **Extensibility**: New engines can be added to the Toolkit and exposed via the Bridge without changing the Skill logic.