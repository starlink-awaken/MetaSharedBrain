---
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: 03-vision/02-strategy/phase3-symbiosis-blueprint.md
Created: '2026-02-22'
Updated: '2026-02-22'
Layer: L3
Type: Retrospective
---

# RFC-015: Dashboard Iteration Retrospective & Architecture Review

## 1. 🎯 目标达成情况 (Goal Achievement)

本次 `dashboard-iteration` 迭代的核心目标已 **100% 达成**：
*   **End-User WebUI (`ui-user`)**: 成功从零构建了面向最终用户的 Next.js 14 应用。
*   **SSE Conversational Chat**: 成功在 FastAPI 后端 (`/api/chat`) 和前端实现了基于 Server-Sent Events (SSE) 的流式打字机效果对话接口。
*   **Knowledge Base RAG**: 成功将 `synapse.py` 模块化，并在后端 (`/api/knowledge`) 和前端实现了知识库检索功能。
*   **Ops Dashboard (`ui-1`)**: 保持了原有运维仪表盘的独立性，实现了“前后台分离”的架构。
*   **自动化测试**: 成功引入了 Playwright (E2E) 和 Pytest (API Integration) 测试，并全部通过。

## 2. 🏛️ 架构 Review 与愿景偏移评估 (Architecture Review & Vision Alignment)

### 2.1 架构现状评估 (Current Architecture Assessment)
当前采用了 **Split Apps (分离应用)** 架构：
*   `ui-1` (Ops Dashboard): 专注于内部监控、系统状态可视化 (KPI Dashboard Ops)。
*   `ui-user` (End-User WebUI): 专注于用户交互 (Chat, Knowledge Base)。
*   **Backend**: 统一的 FastAPI 后端 (`ui-1/api/main.py`) 提供所有 API 支持。

### 2.2 愿景偏移评估 (Vision Drift Evaluation)
*   **对齐度**: **高度对齐**。这种分离架构完全符合 `Phase 3 Symbiosis Blueprint` 中关于“系统监控与用户交互解耦”的指导思想。
*   **优势**: 降低了 Ops UI 和 User UI 之间的耦合度，使得面向用户的界面可以快速迭代（如引入 SSE 和 RAG），而不会影响核心运维大盘的稳定性。
*   **潜在风险 (Technical Debt)**: 
    *   目前 `ui-user` 和 `ui-1` 的后端 API 全部耦合在 `ui-1/api/main.py` 中。随着业务增长，`main.py` 会变得臃肿。
    *   `ui-user` 作为一个独立的前端项目，目前没有自己的独立后端 BFF (Backend For Frontend) 层，直接调用了 `ui-1` 的底层 API。

## 3. 📈 能力建设成熟度 (Capability Maturity)

根据 `capability-master.md`，本次新增能力的成熟度评估如下：

| Capability ID | Name | Target CCI | Current CCI | Maturity Assessment |
| :--- | :--- | :---: | :---: | :--- |
| `CAP-L4-end_user_webui-001` | End-User WebUI | 1.00 | **0.85** | 基础框架已搭建，具备核心页面，但缺乏用户认证 (Auth) 和会话持久化 (Session Storage)。 |
| `CAP-L4-conversational_chat-001` | SSE Conversational Chat | 1.00 | **0.90** | SSE 流式传输稳定，UI 交互流畅，但目前后端仅为 Echo 模式，尚未接入真实的 LLM 推理引擎。 |
| `CAP-L4-knowledge_retrieval-001` | Knowledge Base RAG | 1.00 | **0.95** | 成功打通了 `synapse.py`，检索结果准确，UI 展示清晰（包含 Score 和 File Path）。 |

## 4. 💡 总结问题与经验 (Problems & Lessons Learned)

1.  **SSE 调试复杂性**: 在实现 SSE 时，发现 `EventSource` 仅支持 GET 请求，而 Chat 接口需要 POST 传递复杂 payload。最终采用了 `fetch` + `ReadableStream` 的方案，这增加了前端解析的复杂度，但也提升了灵活性。
2.  **代码模块化重构的价值**: 在开发 `/api/knowledge` 之前，先将 `synapse.py` 进行了模块化重构（分离 CLI 逻辑和核心函数）。这一步证明是非常明智的，极大地降低了 FastAPI 集成的难度。
3.  **测试驱动的信心**: 引入 Playwright 和 Pytest 后，我们在重构和修改代码时有了极大的信心。自动化测试是保证 Agent 协作不破坏现有功能的基石。
4.  **Agent 协作的并发控制**: 在并行执行 T5 (Chat UI) 和 T6 (Knowledge UI) 时，两个 Agent 都试图修改 `page.tsx` 添加导航链接，导致了 Git 冲突或覆盖风险。**经验**: 对于共享文件的修改，需要更精细的锁机制或串行化处理。

## 5. 🚀 下一步建议工作 (Next Steps / Tasks)

基于本次复盘，建议将以下任务列入下一个迭代的 `global-todo.md`：

1.  **[Backend Refactoring]**: 重构 `ui-1/api/main.py`，使用 FastAPI 的 `APIRouter` 将路由拆分为 `routers/chat.py`, `routers/knowledge.py`, `routers/ops.py`，降低单文件复杂度。
2.  **[LLM Integration]**: 将 `/api/chat` 的 Echo 逻辑替换为真实的 LLM 推理引擎调用（接入现有的 Cortex 引擎）。
3.  **[Session Management]**: 在 `ui-user` 中引入简单的用户会话管理（如 LocalStorage 或轻量级 DB），保存用户的历史聊天记录。
4.  **[Auth Foundation]**: 评估并引入轻量级的认证机制（如 JWT），为未来的多租户或权限控制打下基础。
5.  **[UI Polish]**: 优化 `ui-user` 的移动端适配，并增加 Markdown 渲染支持（目前 Chat 仅支持纯文本）。
