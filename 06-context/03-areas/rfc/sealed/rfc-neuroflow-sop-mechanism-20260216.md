---
Type: RFC
ID: RFC-NEUROFLOW
Status: DRAFT
Strategy: Interaction
Pack: SIGMA-v04
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 04-governance/02-protocols/RFC.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L3
---


> Meta-Mechanism Reference: 06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md

## 0. 形式化摘要 ≝

```
Rfcneuroflowsopmechanism20260216 ≝ { ... }
```



# RFC: NeuroFlow (SOP as Code) Mechanism

## 1. 摘要 (Abstract)
本 RFC 提议建立 **NeuroFlow (SOP as Code)** 机制，将标准工作流（如重构、Bug修复、RFC撰写）固化为可执行的代码/配置（Playbook）。
旨在解决 Worker 任务执行中的上下文丢失、流程不一致和人工干预过多的问题。

## 2. 核心概念 (Core Concepts)
- **Playbook (剧本)**: 定义任务执行全流程的 YAML 文件，包含 Context, Skills, Constraints, Sequence。
- **FlowEngine (流引擎)**: 负责加载 Playbook，注入上下文，调度 Worker 执行步骤，并管理运行时状态。
- **Checkpointing (检查点)**: 状态持久化机制，支持断点续传。

## 3. 架构设计 (Architecture)
```mermaid
graph TD
    User[User / Trigger] -->|Assign Task| FlowEngine
    FlowEngine -->|Load| Playbook[SOP Definition (YAML)]
    Playbook -->|Inject| Context[Context Loader]
    Playbook -->|Equip| Skills[SkillForge]
    Playbook -->|Enforce| Constraints[Governance]
    FlowEngine -->|Execute| Worker[Agent Runtime]
    Worker -->|Step 1..N| Output
    FlowEngine -->|Checkpoint| Memory[State Persistence]
```

## 4. 实施计划 (Implementation Plan)
1.  **Phase 1: Definition**: 建立 `04-governance/04-sops/`，定义 YAML Schema。
2.  **Phase 2: Engine**: 开发 `FlowEngine` (`08-infrastructure/02-systems/cortex/flow_engine.py`)。
3.  **Phase 3: Integration**: 集成到 `global-todo.md` 任务分配流程。

## 5. 预期价值 (Expected Value)
- **标准化**: 统一任务执行标准，降低质量方差。
- **自动化**: 减少人工干预，实现“一键执行”。
- **可恢复**: 解决 LLM 上下文丢失问题。

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
