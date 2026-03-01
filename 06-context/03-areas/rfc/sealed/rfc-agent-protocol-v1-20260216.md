---
Type: RFC
ID: RFC-AGENT
Status: DRAFT
Strategy: Interaction
Pack: SIGMA-v04
Version: '1.0'
Owner: '@Bridge-'
Authority: 04-governance/02-protocols/RFC.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L3
---


> Meta-Mechanism Reference: 06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md

## 0. 形式化摘要 ≝

```
Rfcagentprotocolv120260216 ≝ { ... }
```


# RFC: Agent Communication Protocol v1.0


**Target Layer**: L3 (角色层) + L2 (治理层)  
**Impact**: 🔴 HIGH  

---

## 1. 目标 (Objective)

标准化 Agent-to-Hive 通信协议，使得：
- Agents 可动态注册/注销
- Capability 声明标准化
- 跨 Agent 的通信协议统一
- 支持多版本并存（Protocol Versioning）

---

## 2. 背景与问题 (Background)

### 现状
- C-Hive 协议 (L2) 存在，但定义较为基础
- Agent 能力声明不标准 → 导致分派困难
- 无版本协商机制 → 兼容性问题

### 需求驱动
MCP (Model Context Protocol) 案例表明：**协议优先于实现** 是生态化的前提。

---

## 3. 前置依赖 (Prerequisites)

```
L0:  02-heaven/02-cognition/worldview.md (三观)
     02-heaven/03-constraint/meta-rules.md (R/T/I)
     
L1:  01-philosophy/02-dimensions/ (12维框架)
     METAX.md (推演链)
     
L2:  04-governance/03-standards/soul-interface.md (Agent 12维合约)
     04-governance/02-protocols/c-hive.md (Hive 通信基础)
```

---

## 4. 设计原则 (Design Principles)

1. **Protocol-First**: 协议优先于实现细节
2. **Semantic Clarity**: 语义清晰，形式化定义
3. **Backward Compatible**: 新版本必须支持旧版本 fallback
4. **Minimal Coupling**: Agent 间通信应解耦
5. **Constraint Preservation**: 遵守 L0 meta-rules

---

## 5. 核心设计 (Core Design)

### 5.1 Agent Protocol Message Structure

```yaml
Message:
  version: "1.0"              # Protocol version
  from: "agent-id"            # Sender identity
  to: "hive" | "agent-id"     # Recipient
  type: REGISTER | UNREGISTER | HEARTBEAT | REQUEST | RESPONSE | ERROR
  
  payload:
    # For REGISTER
    capabilities: []           # Array of Capability objects
    level: SYSTEM | ADMIN | USER
    constraints:
      memory_quota_mb: 512
      compute_quota_percent: 10
      timeout_sec: 300
    
    # For REQUEST
    target_capability: "name"  # Which capability to invoke
    args: {}                   # Arguments
    
    # For RESPONSE
    status: SUCCESS | FAILURE | TIMEOUT
    result: {}
    error: null | "message"

  metadata:
    timestamp: ISO-8601
    request_id: "uuid"         # For tracing
    priority: INT-0 | INT-1 | INT-2 | INT-3
    retry_count: 0
```

### 5.2 Capability Declaration Standard

```yaml
Capability:
  id: "unique-identifier"
  name: "human-readable-name"
  version: "1.0"
  
  # Formal specification
  spec:
    input_schema:              # JSON Schema
      type: object
      properties: {...}
      required: [...]
    
    output_schema:
      type: object
      properties: {...}
    
    # Resource costs
    resource_cost:
      memory_mb: 128
      compute_percent: 5
      timeout_sec: 60
  
  # Permissions (from L2 Fine-Grained Model)
  permissions:
    - resource: "filesystem"
      action: ["read", "write"]
      path_pattern: "/tmp/**"
    - resource: "network"
      action: ["GET", "POST"]
      endpoint: "https://api.example.com/**"
  
  # Dependency graph
  dependencies:
    - capability_id: "..." 
      version_constraint: "^1.0"
  
  # Trust & signature
  signature:
    algorithm: "SHA256"
    signer: "agent-id"
    timestamp: ISO-8601
```

### 5.3 Version Negotiation Handshake

```
Agent                              Hive
  |                                  |
  |--- REGISTER (v1.0, caps[]) ---->|
  |                                  |
  |<-- ACK (supported_versions) -----|
  |                                  |
  |--- SET_VERSION (v1.0) --------->|
  |                                  |
  |<-- CONFIRMED -------------------|
  |                                  |
  |--- REQUEST (v1.0, cap_id) ----->|
  |                                  |
  |<-- RESPONSE (v1.0, result) ------|
```

---

## 6. 实现要点 (Implementation Details)

### 6.1 Agent Registry (L3)
- Maintain in-memory + persistent store
- Heartbeat-based liveness detection
- Auto-cleanup on timeout (30s heartbeat interval)

### 6.2 Message Routing (L4 Hive)
- Route based on `to` field
- Support broadcast for system messages
- Implement request-response correlation via `request_id`

### 6.3 Error Handling
- TIMEOUT: If no response within `timeout_sec`
- PERMISSION_DENIED: If caller lacks permission
- INCOMPATIBLE_VERSION: If version negotiation fails

---

## 7. 成功指标 (Success Criteria)

- [ ] Agent 注册/注销延迟 < 100ms
- [ ] Capability 查询响应时间 < 50ms
- [ ] 支持 100+ 并发 Agent 连接
- [ ] Protocol version negotiation 成功率 > 99%
- [ ] 向后兼容性测试通过（v1.0 ↔ v0.9 fallback）

---

## 8. 风险与缓解 (Risks & Mitigation)

| 风险 | 概率 | 影响 | 缓解 |
|:---|:---|:---|:---|
| 版本碎片化 | 中 | 维护成本 | 限制并存版本数 ≤ 3 |
| 通信延迟 | 低 | 任务超时 | 异步非阻塞设计 |
| 权限绕过 | 低 | 安全漏洞 | L2 权限验证必须前置 |

---

## 9. 演化路线 (Evolution Roadmap)

- **v1.0** (Q1 2026): 基础协议 + Agent Registry
- **v1.1** (Q2 2026): 分布式 Registry（多 Hive 支持）
- **v2.0** (Q3 2026): 加密 + 签名验证

---

## 10. 批准路径 (Approval Path)

1. @Bridge: RFC 初审 (Week 1)
2. @Diplomat: 安全审视 (Week 2)
3. @Scribe: 文档完整性 (Week 2)
4. @Keeper: 资源估算 (Week 3)
5. @Prime: 最终批准 (Week 3)

---

**相关 RFC**: 
- RFC_CAPABILITY_SYSTEM_v1 (brother RFC)
- RFC_PROTOCOL_NEGOTIATION_v1 (extends this)
- RFC_FINE_GRAINED_PERMISSION_v1 (prerequisite)

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
