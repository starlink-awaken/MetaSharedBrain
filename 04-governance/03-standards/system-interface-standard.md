---
Type: Standard
Status: DRAFT
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 04-governance/03-standards/INDEX.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L2
Constraint: STRATEGIC
---

> Meta-Mechanism Reference: 06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md

## 0. 形式化摘要 ≝

```
Systeminterfacestandard ≝ { ... }
```



# System Interface Standard (M12)

## 1. Definition
The System Interface Standard defines the rules and patterns for all interfaces within SharedBrain, including external APIs, internal Agent-to-Agent communication, and Model Context Protocol (MCP) integrations.

## 2. Principles (L0 Derived)
- **Contract First**: Interfaces are contracts; changes must be negotiated and versioned.
- **Interoperability**: Systems must be able to exchange information with minimal friction.
- **Security by Default**: All interfaces must be authenticated and authorized (Zero Trust).
- **Idempotency**: Operations should be safe to retry.

## 3. Interface Types

### 3.1 MCP (Model Context Protocol)
- **Usage**: Primary interface for LLM/Agent tools and resources.
- **Standard**: Must follow the official MCP specification.
- **Requirement**: All tools must provide a JSON schema description.

### 3.2 Inter-Agent Communication (IAC)
- **Usage**: Communication between Workers/Agents (e.g., Pantheon dispatch).
- **Format**: JSON-RPC 2.0 over `08-infrastructure/01-hive/` (Async) or Direct Call (Sync).
- **Schema**:
  ```json
  {
    "jsonrpc": "2.0",
    "method": "agent.action",
    "params": { ... },
    "id": "uuid"
  }
  ```

### 3.3 External API
- **Usage**: Integration with external services (GitHub, Linear, etc.).
- **Style**: RESTful or GraphQL.
- **Auth**: Bearer Token or API Key.

## 4. Requirements
1.  **Versioning**: All interfaces must be versioned (e.g., `v1`, `2026-02`).
2.  **Documentation**: OpenAPI (Swagger) or MCP Schema is mandatory.
3.  **Validation**: Inputs must be strictly validated against schema.
4.  **Error Handling**: Return standard error codes and descriptive messages.

## 5. Implementation Guidance
- Use `SkillForge` to generate MCP tool definitions.
- Use `FlowEngine` to orchestrate IAC flows.

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
