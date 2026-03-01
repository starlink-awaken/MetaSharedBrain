---
Type: RFC
Status: DRAFT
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
Rfcprotocolnegotiationv120260216 ≝ { ... }
```


# RFC: Protocol Version Negotiation v1.0


**Target Layer**: L2 (治理层)  
**Impact**: 🟠 MEDIUM  
**Depends On**: RFC_AGENT_PROTOCOL_v1

---

## 1. 目标 (Objective)

建立标准的**协议版本协商机制**，使得：
- 不同版本的 Agent/Hive 可兼容通信
- 优雅的向后兼容性支持
- 版本冲突时有明确的降级策略
- 系统可零停机升级

---

## 2. 背景与问题 (Background)

### 现状
- C-Hive 协议（L2）存在，但无版本协商
- 升级协议 → 必须重启所有 Agent
- 无法支持多个 protocol 版本并存

### 观察
RFC_AGENT_PROTOCOL_v1 定义了通信格式，但没有处理 version mismatch。

---

## 3. 前置依赖 (Prerequisites)

```
RFC_AGENT_PROTOCOL_v1              (Agent protocol structure)
L2: c-hive.md                       (Hive communication)
```

---

## 4. 版本协商设计 (Version Negotiation Design)

### 4.1 版本编号规范 (Semantic Versioning)

```
Protocol-Version: MAJOR.MINOR.PATCH

- MAJOR: Breaking changes (e.g., new required fields)
- MINOR: Backward-compatible additions (e.g., optional fields)
- PATCH: Bug fixes (internal, no API changes)

Examples:
- 1.0.0: Initial release
- 1.1.0: Added optional `metadata.priority` field
- 1.1.1: Fixed bug in message parsing
- 2.0.0: Removed deprecated `agent_id` field
```

### 4.2 协商握手协议 (Handshake Protocol)

```
Agent                              Hive
  |                                  |
  |  1. HELLO                        |
  |     (supported_versions=[1.0, 1.1, 2.0])
  |------------------------------------>|
  |                                  |
  |                                  | 2. Find common versions
  |                                  |    Hive supported: [1.0, 1.1]
  |                                  |    Common: [1.0, 1.1]
  |                                  |    Best: 1.1 (highest)
  |                                  |
  |  3. ACK (selected_version=1.1)   |
  |<------------------------------------|
  |                                  |
  |  4. All future messages use 1.1  |
  |------------------------------------>|
  |                                  |
```

### 4.3 HELLO Message Format

```yaml
HELLO:
  type: "HELLO"
  version: "1.0"                    # Version of THIS message
  agent_id: "agent-name"
  
  supported_versions:
    - version: "1.0"
      features: ["basic", "heartbeat"]
    
    - version: "1.1"
      features: ["basic", "heartbeat", "priority", "metadata"]
    
    - version: "2.0"
      features: ["basic", "heartbeat", "priority", "metadata", "streaming"]
  
  required_features: ["basic"]       # Minimum acceptable
  
  backward_compatibility:
    min_version: "1.0"              # Won't talk to older than 1.0
    max_version: "2.0"              # Won't talk to newer than 2.0
```

### 4.4 ACK Message Format

```yaml
ACK:
  type: "ACK"
  version: "1.0"                    # Version of THIS message
  selected_version: "1.1"           # Mutually agreed upon
  hive_id: "primary-hive"
  
  hive_capabilities:
    message_queue_size: 10000
    max_concurrent_agents: 1000
    max_message_size_kb: 1024
  
  # If incompatible
  error: null | "NO_COMMON_VERSION"
  reason: null | "Agent requires v2.0+, Hive only supports up to v1.1"
```

---

## 5. 兼容性矩阵 (Compatibility Matrix)

### 5.1 Forward & Backward Compatibility Rules

```
Version 1.0 (baseline)
├── Can talk to 1.0 ✓
├── Can talk to 1.1 ✓ (ignores optional fields)
└── Cannot talk to 2.0 ✗ (protocol breaking change)

Version 1.1
├── Can talk to 1.0 ✓ (uses only required fields)
├── Can talk to 1.1 ✓
└── Cannot talk to 2.0 ✗

Version 2.0
├── Cannot talk to 1.0 ✗
├── Cannot talk to 1.1 ✗
└── Can talk to 2.0 ✓
```

### 5.2 Compatibility Strategy

```
When Agent(v1.1) talks to Hive(v1.0):
1. Agent detects version mismatch
2. Agent uses subset of 1.1 features (those in 1.0)
3. Communication works, but 1.1-only features unavailable
4. Log warning: "Operating in v1.0 compatibility mode"

Example:
- Agent wants to send `priority=INT-0`
- But Hive only understands v1.0 (no priority)
- Agent omits priority field, sends as v1.0 message
- Result: Message sent, but priority lost
```

---

## 6. 版本演化规则 (Version Evolution Rules)

### 6.1 MINOR Version Upgrade (1.0 → 1.1)

```
✓ Can add optional fields to message structures
✓ Can add new message types
✓ Can add new error codes
✓ Can relax constraints (e.g., timeout was 60s, now 120s)

✗ Cannot remove fields
✗ Cannot change field types
✗ Cannot rename fields
✗ Cannot tighten constraints in breaking ways
```

### 6.2 MAJOR Version Upgrade (1.x → 2.0)

```
✓ Can remove deprecated fields
✓ Can change field types
✓ Can enforce new constraints
✓ Can restructure message format

Requirements:
- Announce deprecation in v1.5+ (min 6 months notice)
- Provide migration guide
- Support v1.x ↔ v2.0 bridge (optional)
```

---

## 7. 实现建议 (Implementation Guidance)

### 7.1 Agent-Side (Client)

```python
class Agent:
    def __init__(self):
        self.supported_versions = ["1.0", "1.1", "2.0"]
        self.negotiated_version = None
    
    def connect_to_hive(self, hive_endpoint):
        # 1. Send HELLO with supported versions
        hello_msg = self.create_hello_message()
        response = send(hello_msg, hive_endpoint)
        
        # 2. Parse ACK
        if response.error:
            raise IncompatibleVersionError(response.reason)
        
        # 3. Store negotiated version
        self.negotiated_version = response.selected_version
        
        # 4. From now on, use this version
        return True
    
    def send_message(self, msg_type, payload):
        # Use negotiated version, not latest
        msg = Message(
            version=self.negotiated_version,
            type=msg_type,
            payload=payload
        )
        return send(msg)
```

### 7.2 Hive-Side (Server)

```python
class Hive:
    def __init__(self):
        self.supported_versions = ["1.0", "1.1"]
    
    def handle_hello(self, hello_msg):
        # 1. Find common versions
        common = set(self.supported_versions) & set(hello_msg.supported_versions)
        
        if not common:
            return ACK(error="NO_COMMON_VERSION", ...)
        
        # 2. Select best (highest) version
        selected = max(common)
        
        # 3. Check if meets agent requirements
        if selected < hello_msg.backward_compatibility.min_version:
            return ACK(error="VERSION_TOO_OLD", ...)
        
        # 4. Store negotiated version for this agent
        self.agent_versions[hello_msg.agent_id] = selected
        
        return ACK(selected_version=selected, ...)
```

---

## 8. 部署场景 (Deployment Scenarios)

### Scenario 1: Rolling Upgrade (推荐)

```
Day 1: Deploy Hive v1.1 (backward compatible)
  - Still accepts v1.0 agents
  
Day 2-7: Agents gradually upgrade to v1.1
  - Old v1.0 agents continue working (negotiated to v1.0)
  - New v1.1 agents work at v1.1
  
Day 8: All agents on v1.1, deprecate v1.0
  - Hive still accepts v1.0 (for stragglers)
```

### Scenario 2: Major Upgrade (Breaking Change)

```
Month 1: Announce v2.0 (requires v2.0 agents)
Month 2-4: Migration period (Hive supports both v1.1 and v2.0)
Month 5: Deadline: upgrade to v2.0 or stop working
Month 6: v1.1 support removed
```

---

## 9. 错误处理 (Error Handling)

```yaml
Possible Errors:

NO_COMMON_VERSION:
  description: "No overlap between Agent and Hive supported versions"
  action: "Agent must upgrade or downgrade"
  
REQUIRED_FEATURE_MISSING:
  description: "Common version doesn't support required feature"
  action: "Negotiate different version or use workaround"
  
PROTOCOL_MISMATCH:
  description: "Agent sent v1.0 message but negotiated v1.1"
  action: "Agent detected as buggy, disconnect"
```

---

## 10. 成功指标 (Success Criteria)

- [ ] Negotiation handshake completes < 100ms
- [ ] Support 3+ concurrent protocol versions
- [ ] Zero message loss during version switch
- [ ] Backward compatibility tests pass (v1.1 ↔ v1.0)
- [ ] Documentation clear, no version-related incidents (Month 1)

---

## 11. 演化路线 (Roadmap)

- **v1.0** (Q1 2026): Basic semantic versioning + handshake
- **v1.1** (Q2 2026): Feature negotiation (fine-grained capability support)
- **v2.0** (Q3 2026): Streaming protocol support

---

**相关 RFC**:
- RFC_AGENT_PROTOCOL_v1 (baseline)
- RFC_HOT_LOADING_v1 (uses version negotiation for updates)

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
