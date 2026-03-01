---
Type: RFC
ID: RFC-CAPABILITY
Status: DRAFT
Strategy: Interaction
Pack: SKILLFORGE-v1
Version: '1.0'
Owner: '@CTO-'
Authority: 04-governance/02-protocols/RFC.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L3
---


> Meta-Mechanism Reference: 06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md

## 0. 形式化摘要 ≝

```
Rfccapabilitysystemv120260216 ≝ { ... }
```


# RFC: Agent Dynamic Capability System v1.0


**Target Layer**: L3 (角色层)  
**Impact**: 🔴 HIGH  
**Depends On**: RFC_AGENT_PROTOCOL_v1

---

## 1. 目标 (Objective)

定义 Agent 能力的**动态声明、扩展、验证与分派机制**，使得：
- Agent 能力边界清晰且形式化
- 系统可自动匹配任务到最适 Agent
- 支持运行时动态加载新能力
- 权限与能力绑定（capability-based security）

---

## 2. 背景与问题 (Background)

### 现状
- L3 角色层有 Worker 定义，但无标准 Capability Model
- 任务分派依靠手工（无智能匹配）
- Agent 能力扩展需系统重启

### 观察
MCP case study 中，Tool Registry 使得能力可插拔。SharedBrain 缺乏对等机制。

---

## 3. 前置依赖 (Prerequisites)

```
RFC_AGENT_PROTOCOL_v1              (Agent 通信协议)
L2: soul-interface.md              (12维合约规范)
L2: fine-grained-permission.md     (权限模型)
```

---

## 4. 核心设计 (Core Design)

### 4.1 Capability Taxonomy (能力分类)

```
Agent Capabilities
├── Core Capability (核心能力 — 不可移除)
│   ├── consciousness: SOUL 对齐检查
│   ├── reasoning: ⊢₁~⊢₅ 推演
│   └── compliance: L0 meta-rules 遵守验证
│
├── Extended Capability (扩展能力 — 可热加载)
│   ├── execution: Code/Bash execution
│   ├── research: Web search/scraping
│   ├── analysis: Data analysis/ML
│   └── integration: External API calls
│
└── Privilege Capability (特权能力 — 需 L2 审批)
    ├── 🔴 SYSTEM: Hive control, Agent lifecycle
    ├── 🟠 ADMIN: Role management, Config change
    └── 🟢 USER: Regular task execution
```

### 4.2 Capability Definition Schema

```yaml
Capability:
  metadata:
    id: "uuid"
    name: "human-readable-name"
    namespace: "category/subcategory"
    version: "1.0.0"              # Semantic versioning
    author: "@agent-id"
    created_at: ISO-8601
  
  # Formal specification
  specification:
    description: "What this capability does"
    
    # Input/Output contracts
    input_schema:
      type: object               # JSON Schema
      properties:
        param1:
          type: string
          description: ""
      required: ["param1"]
    
    output_schema:
      type: object
      properties:
        result:
          type: "any"
    
    # Exceptions
    exceptions:
      - name: "TIMEOUT"
        description: "If execution exceeds timeout_sec"
      - name: "PERMISSION_DENIED"
        description: "If permission check fails"
  
  # Resource constraints
  constraints:
    timeout_sec: 300
    memory_mb: 512
    cpu_percent: 10
    network: true               # Can make network calls?
    filesystem: 
      read: true
      write: false
      paths: ["/tmp/**", "/cache/**"]
    api_calls_per_minute: 10
  
  # Security & trust
  trust:
    # Capability requires these permissions
    required_permissions:
      - "filesystem.read"
      - "network.http"
    
    # Code signature for integrity
    signature:
      algorithm: "SHA256"
      hash: "abcd1234..."
      signer_public_key: "..."
    
    # Sandboxing level
    sandbox: NONE | CONTAINER | STRICT
  
  # Dependencies
  dependencies:
    - capability_id: "uuid"
      version_constraint: "^1.0.0"
  
  # Metadata for discovery
  tags: ["scientific", "computation", "async"]
  rating: 4.8                    # Community rating (post-Genesis)
  usage_count: 1234              # How many times used
```

### 4.3 Agent Capability Profile

```yaml
AgentProfile:
  agent_id: "agent-name"
  
  # Declared capabilities
  capabilities:
    core:
      - consciousness (immutable)
      - reasoning (immutable)
      - compliance (immutable)
    
    extended:
      - id: "web-scrape"
        version: "1.2.0"
        enabled: true
        load_time: "2026-02-16T10:30:00Z"
      
      - id: "data-analysis"
        version: "2.0.0"
        enabled: false             # Can be disabled
        reason: "Waiting for review"
  
  # Performance metrics
  metrics:
    capabilities_used: 5
    success_rate: 0.98
    avg_response_time_ms: 145
    last_health_check: ISO-8601
  
  # Level & trust
  privilege_level: USER | ADMIN | SYSTEM
  trust_score: 0.95              # Based on history
```

### 4.4 Dynamic Capability Loading

```
Runtime Flow:

1. Agent requests capability load
   POST /hive/capabilities/load
   {
     capability_id: "web-scrape",
     version: "1.2.0"
   }

2. Hive validates:
   - Check signature
   - Verify dependencies
   - Check sandbox constraints
   - L2 permission check

3. If OK, load into Agent context:
   - Register in Agent Profile
   - Make available via dispatch

4. If problem, return error:
   - SIGNATURE_INVALID
   - DEPENDENCY_MISSING
   - PERMISSION_DENIED
```

---

## 5. 能力分派算法 (Capability Matching Algorithm)

### 5.1 Matching Criteria

```python
def select_best_agent(task):
    candidates = []
    
    for agent in hive.agents:
        # 1. Check if agent has required capability
        if not agent.has_capability(task.required_capability):
            continue
        
        # 2. Check version compatibility
        agent_cap_version = agent.get_capability_version(...)
        if not version_compatible(agent_cap_version, task.min_version):
            continue
        
        # 3. Check permission constraints
        if not agent.has_permission(task.required_permissions):
            continue
        
        # 4. Check resource availability
        if not agent.has_resources(task.resource_requirements):
            continue
        
        # 5. Score based on:
        # - Success rate on similar tasks
        # - Current load (responsiveness)
        # - Latency
        score = compute_score(agent, task)
        
        candidates.append((agent, score))
    
    # Return top-1 or N candidates
    return sorted(candidates, key=lambda x: x[1], reverse=True)
```

---

## 6. 生命周期 (Lifecycle)

```
CREATE → VALIDATE → REGISTER → ENABLE → USE → MONITOR → UPDATE → DISABLE → REMOVE
  ↓                              ↑
  └──────────────────────────────┘ (feedback loop)
```

- **CREATE**: Capability author writes code + spec
- **VALIDATE**: Signature check, schema validation
- **REGISTER**: Add to Capability Registry
- **ENABLE**: Make available to agents
- **USE**: Agents invoke it
- **MONITOR**: Track usage, success rates
- **UPDATE**: Deploy new version
- **DISABLE**: Retire old versions
- **REMOVE**: Cleanup

---

## 7. 成功指标 (Success Criteria)

- [ ] Capability matching latency < 100ms
- [ ] Support 500+ distinct capabilities
- [ ] Dynamic load success rate > 99%
- [ ] Backward compatibility: v1.2 → v1.0 fallback
- [ ] All capabilities have <500ms cold-start time

---

## 8. 风险与缓解 (Risks)

| 风险 | 缓解 |
|:---|:---|
| Malicious capability code | Sandboxing + code review + signature verification |
| Circular dependencies | Dependency graph validation at registration |
| Version conflicts | Semantic versioning + compatibility matrix |
| Resource exhaustion | Quota enforcement + per-capability limits |

---

## 9. 与 L2 Fine-Grained Permission 的整合

Capability-based security model:
- Capability declares which permissions it needs
- At load time, system validates Agent has those permissions
- At runtime, all access goes through permission gates

```
Capability (declares needs)
    ↓
  Permission Model (validates)
    ↓
  Agent Profile (tracks grants)
    ↓
  Enforcement Layer (blocks unauthorized access)
```

---

## 10. 演化路线 (Roadmap)

- **v1.0** (Q1 2026): Basic taxonomy + hot loading
- **v1.1** (Q2 2026): Capability versioning + matrix
- **v2.0** (Q3 2026): Marketplace integration (RFC_SKILLFORGE)

---

**相关 RFC**:
- RFC_AGENT_PROTOCOL_v1 (prerequisite)
- RFC_FINE_GRAINED_PERMISSION_v1 (enforcement)
- RFC_SKILLFORGE_MARKETPLACE_v1 (distribution)
- RFC_DISPATCH_ENGINE_v1 (matching algorithm)

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
