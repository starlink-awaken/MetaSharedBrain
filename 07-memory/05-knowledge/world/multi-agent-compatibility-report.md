---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Codex'
Authority: 07-memory/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L4
Constraint: REQUIRED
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



# 多 AI Agent 平台兼容性技术可行性报告

**版本**: 1.0
**日期**: 2026-02-11
**状态**: 已完成

---

## 摘要

本报告分析了主流 AI Agent 平台（Claude Code、Google Gemini CLI、OpenAI Codex、VS Code 等）的技术架构差异，评估实现跨平台兼容性的可行性，并提出具体的技术方案和优先级建议。

**核心结论**: 通过 MCP（Model Context Protocol）作为核心抽象层，可在保持各平台特性的同时实现功能兼容。A2A（Agent-to-Agent）协议为 Agent 间通信提供标准化方案。

---

## 1. 平台架构分析

### 1.1 Claude Code

| 维度 | 技术规格 |
|------|----------|
| **初始化机制** | `claude` CLI 启动，通过 `~/.claude.json` 配置 |
| **核心协议** | MCP (Model Context Protocol) 原生支持 |
| **Context 注入** | CLAUDE.md、项目 .claude 目录、环境变量 |
| **API 兼容性** | 官方 MCP SDK + Claude API |
| **文件系统** | MCP Filesystem Server 完全访问控制 |
| **命令执行** | 沙箱执行，权限确认机制 |

**关键文件位置**:
- 全局配置: `~/.claude/settings.json`
- 项目配置: `.claude.json`
- MCP Server: `~/Library/Application Support/Claude/claude_mcp_servers/`

### 1.2 Google Gemini CLI

| 维度 | 技术规格 |
|------|----------|
| **初始化机制** | `gemini` CLI 启动，Node.js 20+ |
| **核心协议** | MCP + 原生 Gemini API |
| **Context 注入** | GEMINI.md 文件、 `--include-directories` |
| **API 兼容性** | Google Generative Language API |
| **文件系统** | 内置文件操作工具 |
| **命令执行** | Shell 命令执行，支持沙箱和信任文件夹机制 |

**关键特性**:
- 免费 tier: 60 请求/分钟，1000 请求/天
- 1M token 上下文窗口
- 集成 Google Search grounding

### 1.3 OpenAI Codex CLI

| 维度 | 技术规格 |
|------|----------|
| **初始化机制** | `codex` CLI (Rust 实现)，`~/.codex/config.toml` |
| **核心协议** | MCP（服务端和客户端双重支持） |
| **Context 注入** | AGENTS.md 文件层叠解析 |
| **API 兼容性** | OpenAI API + 多 provider 支持 |
| **文件系统** | 多层沙箱（macOS Seatbelt、Linux Landlock、Windows） |
| **命令执行** | execpolicy 规则引擎，`apply_patch` 工具 |

**关键架构特点**:
- Agent Loop: 提示组装 → 模型调用 → 工具执行 → 循环
- 配置层叠系统：CLI > 项目 > 用户 > 默认
- MCP Server 模式：`codex mcp-server`

### 1.4 VS Code（AI 扩展）

| 维度 | 技术规格 |
|------|----------|
| **初始化机制** | VS Code Extension API |
| **核心协议** | Language Server Protocol (LSP) + MCP |
| **Context 注入** | 工作区设置、扩展配置 |
| **API 兼容性** | VS Code Extension API |
| **文件系统** | 工作区限制访问 |
| **命令执行** | Task/Terminal API |

---

## 2. 核心协议分析

### 2.1 MCP (Model Context Protocol)

MCP 是 Anthropic 推出的开放标准，定位为"AI 应用的 USB-C 接口"。

**协议层次**:
```
┌─────────────────────────────────────┐
│          MCP Client (Host)           │
├─────────────────────────────────────┤
│  Server Capabilities Negotiation    │
├─────────────────────────────────────┤
│  Resources | Prompts | Tools        │
├─────────────────────────────────────┤
│  Transports: stdio, SSE, WebSocket  │
└─────────────────────────────────────┘
```

**标准化程度**: 高
**生态系统**: 成熟，官方提供多语言 SDK

### 2.2 A2A (Agent-to-Agent Protocol)

Google 推出的 Agent 间通信协议，2025年4月发布。

**核心目标**:
- Agent 能力发现（Agent Card）
- 任务委派和协作
- 异步长时任务支持
- 企业级安全认证

**数据模型**:
- Task: 工作单元
- Message: 对话轮次
- AgentCard: 能力声明
- Artifact: 输出产物

**与 MCP 的关系**: 互补而非替代
- MCP: Agent → 工具/数据源
- A2A: Agent ↔ Agent

### 2.3 各平台协议支持矩阵

| 平台 | MCP | A2A | 原生 API |
|------|-----|-----|----------|
| Claude Code | 原生 | 需适配 | Claude API |
| Gemini CLI | 原生 | 需适配 | Gemini API |
| Codex CLI | 原生+服务端 | 需适配 | OpenAI API |
| VS Code | 需扩展 | 需扩展 | Extension API |

---

## 3. 技术可行性评估

### 3.1 兼容性层次模型

```
┌──────────────────────────────────────────────────────────────────┐
│                    SharedBrain 抽象层                              │
├──────────────────────────────────────────────────────────────────┤
│  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────┐  │
│  │ CLAUDE.md  │  │ AGENTS.md  │  │ GEMINI.md  │  │ .claude    │  │
│  │  适配器    │  │  适配器    │  │  适配器    │  │  适配器    │  │
│  └────────────┘  └────────────┘  └────────────┘  └────────────┘  │
├──────────────────────────────────────────────────────────────────┤
│                    统一 Context 规范                              │
├──────────────────────────────────────────────────────────────────┤
│              MCP 标准化工具定义 + A2A 通信层                        │
├──────────────────────────────────────────────────────────────────┤
│  Claude Code  │  Gemini CLI  │  Codex CLI  │  VS Code            │
└──────────────────────────────────────────────────────────────────┘
```

### 3.2 关键技术挑战

| 挑战 | 严重程度 | 解决方案 |
|------|----------|----------|
| Context 文件格式不统一 | 高 | 统一抽象层 + 解析器适配器 |
| 工具调用语义差异 | 高 | MCP 标准化工具定义 |
| 沙箱机制差异 | 中 | 平台检测 + 条件执行 |
| 认证机制差异 | 中 | 多 provider 配置抽象 |
| 会话状态管理 | 低 | Checkpoint 模式抽象 |

### 3.3 基础设施要求

**必须实现**:
1. 统一的 Context 文件格式（草案）
2. 平台检测和适配器注入
3. MCP Server/Client 双模式支持
4. 工具定义转换层

**推荐实现**:
1. A2A Client/Server 端点
2. 配置层叠解析器
3. 执行策略统一接口

---

## 4. 平台具体技术方案

### 4.1 Claude Code 适配器

```typescript
// claude-adapter.ts
interface ClaudeAdapter {
  // 平台标识
  platform: 'claude-code';

  // Context 文件解析
  parseContext(dir: string): Promise<ContextFile[]>;

  // MCP 工具转换
  toMCPTool(tool: ClaudeTool): MCPTool;

  // 执行代理
  execute(command: string, options: ExecOptions): Promise<ExecResult>;
}

// CLAUDE.md 结构
interface ClaudeContext {
  goals?: string[];
  commands?: CommandSpec[];
  constraints?: string[];
  // ...
}
```

**集成点**:
- 读取 `.claude/settings.json` 配置
- 注入 MCP Server 到 `claude_mcp_servers` 目录
- 解析项目 `.claude.json` 工具配置

### 4.2 Gemini CLI 适配器

```typescript
// gemini-adapter.ts
interface GeminiAdapter {
  platform: 'gemini-cli';

  parseContext(dir: string): Promise<ContextFile[]>;

  // GEMINI.md 解析
  parseGeminiMD(content: string): GeminiContext;

  // 工具调用
  executeTool(name: string, args: object): Promise<ToolResult>;
}

// GEMINI.md 格式
interface GeminiContext {
  goals?: string[];
  skills?: Skill[];
  // ...
}
```

**集成点**:
- 读取 `GEMINI.md` 文件
- 注入 MCP Server 配置
- 处理 Google Auth OAuth 流程

### 4.3 Codex CLI 适配器

```typescript
// codex-adapter.ts
interface CodexAdapter {
  platform: 'codex';

  // AGENTS.md 解析
  parseAgentsMD(content: string): CodexAgentSpec;

  // 配置层叠加载
  loadConfig(): CodexConfig;

  // 沙箱接口
  createSandbox(mode: SandboxMode): Sandbox;
}

// AGENTS.md 格式
interface CodexAgentSpec {
  agents?: AgentDef[];
  instructions?: string[];
  rules?: PolicyRule[];
}
```

**集成点**:
- `~/.codex/config.toml` 解析
- MCP Server 模式 `codex mcp-server`
- execpolicy 规则引擎集成

### 4.4 统一 Context 规范

```yaml
# shared-context.yaml (提案)
version: "1.0"

goals:
  - description: "主目标1"
    priority: high

commands:
  - name: "/test"
    action: "npm test"
    description: "运行测试"

constraints:
  - "代码必须通过 lint 检查"
  - "提交前运行测试"

protocol:
  mcp:
    servers:
      - name: "filesystem"
        command: "npx"
        args: ["-y", "@modelcontextprotocol/server-filesystem"]
        allowed_dirs: ["${cwd}"]

agent_card:
  name: "SharedBrain-Agent"
  version: "1.0.0"
  capabilities:
    - tools
    - context
    - execution
```

---

## 5. 优先级建议

### 5.1 第一阶段：基础兼容（高优先级）

| 平台 | 原因 |
|------|------|
| **Claude Code** | MCP 原生支持，生态成熟，与 SharedBrain 理念契合 |
| **Codex CLI** | MCP + 服务端模式，Rust 高性能，AGENTS.md 机制清晰 |

**交付物**:
- 基础适配器框架
- 统一 Context 规范 MVP
- MCP 工具定义转换器

### 5.2 第二阶段：扩展支持（中优先级）

| 平台 | 原因 |
|------|------|
| **Gemini CLI** | 免费 tier 友好，MCP 支持，Google 生态集成价值 |
| **VS Code** | 用户基数大，IDE 集成需求高 |

**交付物**:
- 完整适配器实现
- A2A 通信层
- 配置层叠系统

### 5.3 第三阶段：长期兼容（低优先级）

| 平台 | 原因 |
|------|------|
| **Droid** | 需进一步调研架构 |
| **Antigravity** | 需进一步调研 |
| **Kiro** | 需进一步调研 |
| **Opencode** | 需进一步调研 |

---

## 6. 安全考量

### 6.1 信任模型

```
┌─────────────────────────────────────────────────────────────┐
│                    信任边界                                  │
├─────────────────────────────────────────────────────────────┤
│  外部 MCP Server → 适配器 → 核心逻辑 → 各平台 Agent          │
├─────────────────────────────────────────────────────────────┤
│  原则：最小权限、显式授权、审计追踪                           │
└─────────────────────────────────────────────────────────────┘
```

### 6.2 安全要求

1. **工具声明验证**: 所有外部工具需声明来源和用途
2. **执行前确认**: 高风险操作需用户确认
3. **沙箱隔离**: 命令执行必须在受限环境
4. **敏感数据保护**: API Key 等不得暴露给外部 Server

---

## 7. 实施路线图

### Phase 1: 基础架构 (4-6 周)

```
周 1-2: 适配器框架
  ├─ 定义统一接口
  ├─ 实现基础平台检测
  └─ 建立 CI/CD 基础

周 3-4: Claude + Codex 适配器
  ├─ Context 解析器
  ├─ MCP 转换层
  └─ 集成测试

周 5-6: 验证和优化
  ├─ E2E 测试
  ├─ 性能优化
  └─ 文档编写
```

### Phase 2: 扩展集成 (4-6 周)

```
周 1-2: Gemini CLI 适配器
  ├─ Auth 流程适配
  └─ 工具映射

周 3-4: VS Code 扩展基础
  ├─ Extension 框架
  └─ LSP 集成

周 5-6: A2A 通信层
  ├─ Agent Card 实现
  └─ Task 委派协议
```

---

## 8. 风险与缓解

| 风险 | 概率 | 影响 | 缓解措施 |
|------|------|------|----------|
| 平台 API 变更 | 中 | 高 | 抽象层隔离、版本锁定 |
| MCP 规范演进 | 低 | 中 | 版本化接口、向后兼容 |
| 性能开销 | 中 | 低 | 缓存优化、懒加载 |
| 安全漏洞 | 低 | 高 | 安全审计、沙箱强制 |

---

## 9. 结论与建议

### 9.1 核心结论

1. **技术可行**: 通过 MCP + A2A 双协议层，可实现跨平台功能兼容
2. **优先级正确**: Claude Code 和 Codex CLI 应作为首选支持平台
3. **风险可控**: 核心风险可通过抽象层隔离和版本管理缓解

### 9.2 下一步行动

1. **立即开始**: 实现适配器框架和 Claude/Codex 支持
2. **并行调研**: Droid、Antigravity、Kiro、Opencode 架构分析
3. **生态参与**: 积极参与 MCP 规范演进和 A2A 标准制定

### 9.3 成功指标

- 90% 核心功能在所有支持平台工作
- Context 文件复用率 > 80%
- 适配器切换延迟 < 500ms

---

## 附录

### A. 参考资源

- [MCP Specification](https://modelcontextprotocol.io/specification/2025-03-26)
- [A2A Protocol Specification](https://a2a-protocol.org/latest/specification/)
- [Claude Code Documentation](https://code.claude.com/docs/en/mcp)
- [Gemini CLI GitHub](https://github.com/google-gemini/gemini-cli)
- [Codex CLI Documentation](https://github.com/openai/codex)

### B. 缩略语

| 缩写 | 全称 |
|------|------|
| MCP | Model Context Protocol |
| A2A | Agent-to-Agent |
| LSP | Language Server Protocol |
| E2E | End-to-End |
| SDK | Software Development Kit |

---

**报告作者**: Engineer Agent
**审核**: Virtual Project Committee
**版本历史**: 1.0 - 初始版本
