---
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: 03-vision/02-strategy/phase3-symbiosis-blueprint.md
Created: '2026-02-22'
Updated: '2026-02-22'
Layer: L3
Type: Proposal
---

# RFC-016: System Stability & Concurrency Optimization Proposal

## 1. 🎯 背景与问题陈述 (Background & Problem Statement)

在最近的 `dashboard-iteration` 迭代中，我们成功构建了 `ui-user` (End-User WebUI) 并扩展了 FastAPI 后端。在模拟执行复杂任务（如并行开发 Chat 和 Knowledge Base 界面）时，我们评估了系统的可用性和稳定性，发现了以下关键问题：

1.  **并发修改冲突 (Concurrency Conflicts)**: 当多个 Agent 并行执行任务（如 T5 和 T6）时，如果它们都需要修改同一个共享文件（例如 `src/app/page.tsx` 添加导航链接），极易发生代码覆盖或 Git 冲突。这暴露了当前系统在多 Agent 协作时缺乏有效的文件级并发控制机制。
2.  **后端架构耦合 (Backend Architecture Coupling)**: 目前 `ui-1` (Ops Dashboard) 和 `ui-user` (End-User WebUI) 共享同一个 FastAPI 后端 (`ui-1/api/main.py`)。随着业务逻辑的增加，`main.py` 变得臃肿，且两个不同领域的应用耦合在同一个 API 层，违背了微服务/BFF (Backend For Frontend) 的最佳实践。
3.  **状态管理缺失 (State Management Deficit)**: `ui-user` 目前缺乏会话状态管理（如保存聊天历史），每次刷新页面都会丢失上下文，这严重影响了终端用户体验。

## 2. 💡 优化提案 (Optimization Proposal)

为了提升系统的稳定性和可用性，提出以下优化方案：

### 2.1 引入 Agent 协作并发控制机制 (Agent Concurrency Control)
*   **方案 A: 文件锁机制 (File Locking)**: 在 Agent 执行修改操作前，必须获取目标文件的锁（如通过 Redis 或本地锁文件）。如果文件被锁定，Agent 需等待或重试。
*   **方案 B: 串行化合并协调器 (Merge Coordinator Agent)**: 引入一个专门的 `Coordinator` Agent。并行执行的 Agent 不直接修改共享文件，而是生成 Patch 或修改建议，交由 `Coordinator` 统一合并和应用。
*   **推荐**: 优先采用 **方案 B**，因为它更符合 Agentic 系统的设计理念，且能更好地处理复杂的逻辑合并。

### 2.2 后端架构解耦 (Backend Architecture Decoupling)
*   **重构 FastAPI 路由**: 立即执行 `global-todo.md` 中的重构任务，使用 `APIRouter` 将 `main.py` 拆分为 `routers/chat.py`, `routers/knowledge.py`, `routers/ops.py`。
*   **引入 BFF 层 (长远规划)**: 为 `ui-user` 引入独立的 BFF 层（如使用 Next.js 的 API Routes 或独立的 Node.js 服务），将终端用户的请求与底层核心系统 API 隔离，提升安全性和稳定性。

### 2.3 完善状态与会话管理 (State & Session Management)
*   在 `ui-user` 中引入轻量级的状态管理方案（如 Zustand 或 Redux）。
*   利用浏览器的 `LocalStorage` 或 `IndexedDB` 实现聊天历史的本地持久化。
*   为未来的多端同步，规划后端的 Session 存储方案（如 Redis）。

## 3. 🛡️ 实施计划 (Implementation Plan)

1.  **Phase 1 (Immediate)**: 执行 FastAPI 路由重构，降低 `main.py` 的复杂度。
2.  **Phase 2 (Short-term)**: 在 `ui-user` 中实现基于 LocalStorage 的会话持久化。
3.  **Phase 3 (Mid-term)**: 设计并实现 `Merge Coordinator Agent` 机制，解决多 Agent 并发修改冲突问题。

## 4. ⚖️ 审议与反馈 (Review & Feedback)

### 4.1 Oracle 架构审议 (Architecture Review)
*   **Merge Coordinator Agent**: 方案 B 是正确的方向，但对于目前的规模可能过于复杂。建议在 Phase 3 之前，先实现一个简单的基于 Git 的重试机制：如果 Agent 提交失败（因为其他 Agent 修改了文件），则自动 `git pull --rebase` 并重新应用修改。
*   **BFF 层**: 引入 BFF 层是必要的，但不要过度设计。可以直接利用 Next.js 14 自带的 API Routes 作为 BFF，而不需要额外部署 Node.js 服务。
*   **状态管理**: LocalStorage 足够应对目前的单端需求，但要注意 XSS 攻击风险，确保存储的数据经过适当的转义。

### 4.2 Momus 计划审议 (Plan Review)
*   **阶段顺序**: 计划顺序合理。Phase 1 (后端重构) 是最紧迫的技术债，必须优先解决。Phase 2 (会话持久化) 能立竿见影地提升用户体验。
*   **可验证性**: 
    *   Phase 1 的成功标准：`test_extended_api.py` 必须 100% 通过，且 `main.py` 代码行数显著减少。
    *   Phase 2 的成功标准：刷新页面后，聊天记录不丢失。
*   **风险提示**: 在重构 FastAPI 路由时，务必注意依赖注入 (Dependency Injection) 和全局状态（如 `synapse` 模块的初始化）的正确传递。

## 5. 结论 (Conclusion)
本提案已通过多角色审议，正式转为 ACTIVE 状态。后续迭代将严格按照 Phase 1 -> Phase 2 -> Phase 3 的顺序执行。
