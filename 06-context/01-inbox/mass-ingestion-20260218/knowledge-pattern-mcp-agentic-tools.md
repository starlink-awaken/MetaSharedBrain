---
Type: Knowledge
Status: DRAFT
Version: 1.0
Owner: '@Worker-Antigravity'
Created: 2026-02-19
Layer: L3
Quality-Assessment: High
Authority: 06-context/INDEX.md
---

# Knowledge: Engineering Patterns for Agentic Tools (MCP)

## L0: Formal Logic
Agentic Tool 的逻辑核心是“动作的可解释性”与“副作用的可控性”。遵循 MCP (Model Context Protocol) 协议，将工具定义为具备清晰输入架构（Schema）和预期输出描述的原子能力。核心公式：$Action = Context + Tool(Params)$。

## L1: Interface & MCP Standard
- **Schema-first Design**: 强制使用 JSON Schema 定义输入输出。
- **Resource Management**: 对文件、数据库、网络连接等资源的读写权限进行精细化管理。
- **Standardized Communication**: 采用 A2A (Agent-to-Agent) 或 M2M (Model-to-MCP) 通信标准。

## L2: Narrative & Support Layer
### The Actuator Upgrade
该模式强化了 SharedBrain 的 **Support (10)** 自动化层，使其能够无缝接入各种外部工具。
- **Tool-Integrated Reasoning**: 将复杂的搜索、代码生成及物理操作转化为 Agent 思维链中的标准步骤。
- **LCI Alignment**: 确保工具的行为逻辑与治理层的法律（Laws）完全同构。
- **Fractures**: 关注工具间由于不同 Schema 版本导致的不兼容风险。
