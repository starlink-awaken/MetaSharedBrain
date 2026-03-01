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



# Analysis: ZeroClaw (The Reflex Engine)

## 1. Overview
**ZeroClaw** is a high-performance, Rust-based AI agent runtime. It positions itself as a "Zero Overhead" alternative to Node.js/Python-based agents (like OpenClaw).

- **Repo**: `https://github.com/theonlyhennygod/zeroclaw`
- **Stack**: Rust (100%).
- ** footprint**: <5MB RAM, <10ms startup.

## 2. Relevance to SharedBrain (Tri-Brain Model)

ZeroClaw aligns perfectly with the **Reflex Brain** concept in our new architecture.

| Feature | SharedBrain Need | ZeroClaw Solution |
| :--- | :--- | :--- |
| **Speed** | Reflex Brain needs <100ms latency. | <10ms startup. |
| **Cost** | "Always-on" daemon must be cheap. | Runs on $10 hardware. |
| **Routing** | L1/L2 Intent Routing. | Built-in Gateway & Channel traits. |
| **Memory** | Local, fast memory (Hippocampus). | SQLite Hybrid Search (Vector + FTS5). |
| **Identity** | Compatible with existing docs. | Supports OpenClaw Markdown format. |

## 3. Architecture Comparison

### Current Plan (Node.js/Python)
- **Bridge**: Node.js MCP Server (`genesis-cortex-bridge`).
- **Pulse**: Python Script (`cronos.py`).
- **Memory**: Flat Files + Vector DB (Planned).

### ZeroClaw Alternative
- **Runtime**: Single Rust Binary (`zeroclaw`).
- **Capabilities**:
    - Acts as **Gateway** (MCP-like).
    - Manages **Memory** (SQLite).
    - Runs **Tools** (Sandboxed).
    - Connects to **LLMs** (Providers).

## 4. Recommendation

**Adopt ZeroClaw as the implementation of the Reflex Brain.**

Instead of building a custom Node.js/Python bridge for L1/L2 routing, we should use ZeroClaw as the **Spinal Cord**.
- **Reflex**: ZeroClaw handles high-frequency events and routing.
- **Cognitive**: ZeroClaw calls out to the "Big Brain" (Claude/GPT) for complex tasks.
- **Hippocampus**: ZeroClaw manages the local SQLite index (Memex).

## 5. Next Steps
1.  **Experiment**: Deploy ZeroClaw locally (`cargo install`).
2.  **Integration**: Configure ZeroClaw to read our `07-memory` and `05-actors` directories.
3.  **Migration**: Move `Cronos` logic into ZeroClaw's `Heartbeat` engine.
