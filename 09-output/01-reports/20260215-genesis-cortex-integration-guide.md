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



# Genesis Cortex Bridge: Integration Guide

## 1. Overview
The **Genesis Cortex Bridge** is the critical link between the Strategy Layer (Unified-Workflow-Hub) and the Mechanics Layer (`@starlink-awaken/agent-toolkit`). It enables the "Bi-Cameral Mind" architecture by exposing rigorous execution capabilities as MCP tools.

## 2. Configuration

### 2.1 Add to Claude Code Config
Add the following to your `~/.claude/config.json` (or equivalent MCP configuration):

```json
{
  "mcpServers": {
    "genesis-cortex": {
      "command": "node",
      "args": ["/Users/xiamingxing/Library/Mobile Documents/com~apple~CloudDocs/SharedBrain/08-infrastructure/02-systems/genesis-cortex/dist/server.js"]
    }
  }
}
```

### 2.2 Verify Connection
Run the test script to ensure the bridge is functioning:

```bash
cd 08-infrastructure/02-systems/genesis-cortex
npx ts-node src/test-bridge.ts
```

## 3. Usage in Skills

### 3.1 Skill Definition
In `Unified-Workflow-Hub/skill/SKILL.md`, the bridge tools are documented as the preferred method for rigorous execution.

### 3.2 Example Prompt
When using the skill, you can explicitly request rigorous execution:

> "Use the Genesis Cortex to research quantum computing and plan a blog post."

This triggers:
1. `cortex_perceive` (Research)
2. `cortex_think` (Analysis)
3. `cortex_plan` (Strategy)

## 4. Future Roadmap
- **Full Integration**: Replace the stub implementation with actual calls to `@starlink-awaken/agent-toolkit`.
- **State Persistence**: Connect `cortex_reflect` to the SharedBrain Memory Layer (`07-memory`).
- **Autonomous Loop**: Implement a "Heartbeat" mechanism to trigger the cortex periodically (Phase 2).
