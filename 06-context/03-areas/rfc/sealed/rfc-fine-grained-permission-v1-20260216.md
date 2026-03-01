---
Type: RFC
ID: RFC-FINE
Status: DRAFT
Strategy: Sovereignty
Pack: GOVERNANCE-v1
Version: '1.0'
Owner: '@Diplomat-'
Authority: 04-governance/02-protocols/RFC.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L3
---


> Meta-Mechanism Reference: 06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md

## 0. 形式化摘要 ≝

```
Rfcfinegrainedpermissionv120260216 ≝ { ... }
```


# RFC: Fine-Grained Permission Model v1.0


**Target Layer**: L2 (治理层)  
**Impact**: 🔴 HIGH  
**Depends On**: RFC_AGENT_PROTOCOL_v1, RFC_CAPABILITY_SYSTEM_v1

---

## 1. 目标 (Objective)

升级 SharedBrain 权限模型从**粗粒度（role-based）**到**细粒度（capability + resource + action）**，实现：
- Resource-level access control
- Action-level authorization
- Context-aware permissions
- Capability-based security model

---

## 2. 背景与问题 (Background)

### 现状
- L2 有基础角色定义（SYSTEM/ADMIN/USER）
- 缺乏资源级权限控制（e.g., 能否写入 `/config/` 目录？）
- 缺乏 action-level 权限（e.g., 只允许 GET，禁止 DELETE）

### 需求
MCP case study：每个 Tool 都有 input schema + permissions + resource limits。SharedBrain 需对等能力。

---

## 3. 前置依赖 (Prerequisites)

```
RFC_AGENT_PROTOCOL_v1              (Agent communication)
RFC_CAPABILITY_SYSTEM_v1           (Capability model)
L2: soul-interface.md              (Agent 身份)
L2: meta-rules.md                  (基础约束)
```

---

## 4. 权限模型架构 (Permission Model Architecture)

### 4.1 三层权限框架

```
┌─────────────────────────────────────────────┐
│  L0: Core Constraints (R/T/I)               │ ← Cannot violate
│      (Resource, Time, Interrupt)            │
├─────────────────────────────────────────────┤
│  L1: Privilege Levels (SYSTEM/ADMIN/USER)   │
│      High-level role-based access           │
├─────────────────────────────────────────────┤
│  L2: Fine-Grained Permissions               │
│      Resource + Action + Context            │ ← This RFC
├─────────────────────────────────────────────┤
│  L3: Capability-Based Security (CBS)        │
│      Capabilities declare + claim           │
└─────────────────────────────────────────────┘
```

### 4.2 Permission Structure

```yaml
Permission:
  id: "uuid"
  
  # What resource/action?
  resource:
    type: "filesystem" | "network" | "memory" | "compute" | "hive-control"
    path_or_endpoint: "/config/**"                    # Glob pattern
    operations: ["read", "write", "delete", "execute"]
  
  # Who gets it?
  principal:
    type: "agent" | "role" | "user"
    id: "agent-123" | "@Admin" | "@user-prime"
  
  # Conditions (if any)
  conditions:
    time_window:                    # Only during specific hours
      start: "09:00:00Z"
      end: "17:00:00Z"
    
    context:                        # Only if certain conditions met
      - key: "task_priority"
        operator: "in"
        values: ["INT-0", "INT-1"]
    
    rate_limit:
      requests_per_minute: 60
      burst_size: 10
  
  # Duration
  expires_at: ISO-8601 | null      # null = permanent
  
  # Metadata
  granted_by: "@user-prime"
  reason: "Needed for task XYZ"
  created_at: ISO-8601
```

### 4.3 Permission Grant vs Deny

```yaml
PermissionPolicy:
  default_action: "DENY"           # Deny-by-default (secure)
  
  # Explicit grants
  grants:
    - id: "perm-001"
      principal: "agent-001"
      resource: "filesystem"
      operations: ["read", "write"]
      path: "/data/task-results/**"
      reason: "Task 123 data access"
  
  # Explicit denials (override grants)
  denials:
    - id: "deny-001"
      principal: "agent-002"
      resource: "filesystem"
      operations: ["write"]
      path: "/config/**"
      reason: "Prevent config tampering"
```

---

## 5. 检查机制 (Permission Checking)

### 5.1 Enforcement Points

```
Request Flow:
┌──────────────────┐
│  Agent requests  │
│  action on       │
│  resource        │
└────────┬─────────┘
         ↓
   ┌──────────────────────────────┐
   │ Permission Guard             │
   ├──────────────────────────────┤
   │ 1. Extract principal (who)   │
   │ 2. Extract resource (what)   │
   │ 3. Extract action (how)      │
   │ 4. Check explicit denials    │
   │ 5. Match against grants      │
   │ 6. Evaluate conditions       │
   │ 7. Check rate limits         │
   └──────────────────────────────┘
         ↓
   ┌──────────┬──────────┐
   │ ALLOW    │  DENY    │
   └──────────┴──────────┘
```

### 5.2 Pseudocode

```python
def check_permission(principal, resource, action, context):
    # 1. Check explicit denials first (fail-secure)
    if has_explicit_denial(principal, resource, action):
        return DENY(reason="Explicitly denied")
    
    # 2. Check grants
    matching_grant = find_grant(principal, resource, action)
    if not matching_grant:
        return DENY(reason="No grant found")
    
    # 3. Check conditions
    if matching_grant.conditions:
        if not evaluate_conditions(matching_grant.conditions, context):
            return DENY(reason="Conditions not met")
    
    # 4. Check rate limits
    if matching_grant.rate_limit:
        if exceeds_rate_limit(principal, matching_grant.rate_limit):
            return DENY(reason="Rate limit exceeded")
    
    # 5. Check expiration
    if matching_grant.expires_at < now():
        return DENY(reason="Permission expired")
    
    # All checks passed
    return ALLOW()
```

---

## 6. 特殊情况 (Special Cases)

### 6.1 L0 Meta-Rules 的强制性

```
Any permission check MUST also verify:
- Resource quota (R) not exceeded
- Time budget (T) not exceeded
- Interrupt priority (I) respected

If permission says "ALLOW" but R/T/I violated → Still DENY
```

### 6.2 Delegation / Token Exchange

```
If Agent A has permission but needs to grant to Agent B:

1. Agent A requests: "delegate permission to B"
2. System creates temporary token with:
   - Original permission constraints
   - Delegation depth (max 1 level)
   - Expiration time (shorter than original)
3. Token given to B
4. All B's actions logged as "by B (delegated from A)"
```

### 6.3 Emergency Override

```
In INT-0 (紧急) situations:
- @Prime can issue temporary override
- Must include: reason, duration, audit trail
- Automatic revocation after duration expires
- Logged for review
```

---

## 7. 角色 ↔ 权限映射 (Role Mappings)

### 7.1 Pre-defined Role Permissions

```yaml
Roles:
  '@System':
    description: "Hive control, agent lifecycle"
    default_permissions:
      - resource: "hive-control"
        operations: ["*"]  # All operations
      - resource: "agent-lifecycle"
        operations: ["create", "destroy", "pause", "resume"]
  
  '@Admin':
    description: "Configuration, role management"
    default_permissions:
      - resource: "config"
        operations: ["read", "write"]
        path: "/config/**"
      - resource: "agent-lifecycle"
        operations: ["pause", "resume"]
  
  '@User':
    description: "Regular task execution"
    default_permissions:
      - resource: "filesystem"
        operations: ["read", "write"]
        path: "/data/task-results/**"
      - resource: "compute"
        operations: ["execute"]
        cpu_percent_max: 10
```

---

## 8. 审计 & 日志 (Audit & Logging)

```yaml
PermissionAuditLog:
  timestamp: ISO-8601
  agent_id: "..."
  action: "check_permission" | "grant" | "revoke" | "deny"
  resource: "filesystem"
  operations: ["read"]
  principal: "agent-001"
  result: "ALLOW" | "DENY"
  reason: "Permission granted at 2026-02-10"
  context: {...}
```

All permission decisions logged for:
- Compliance audits
- Security incident investigation
- Performance tuning

---

## 9. 成功指标 (Success Criteria)

- [ ] Permission check latency < 10ms (99th percentile)
- [ ] Support 10,000+ permission rules
- [ ] Zero false positives (DENY when should ALLOW)
- [ ] Zero false negatives (ALLOW when should DENY)
- [ ] 100% audit trail coverage

---

## 10. 风险与缓解 (Risks)

| 风险 | 概率 | 缓解 |
|:---|:---|:---|
| Permission explosion | 高 | Regular cleanup + audit |
| Overly permissive grants | 中 | Review board + principle of least privilege |
| Performance degradation | 低 | Cache grants + optimize check logic |

---

## 11. 演化路线 (Roadmap)

- **v1.0** (Q1 2026): Resource + Action + Basic conditions
- **v1.1** (Q2 2026): Attribute-based access control (ABAC)
- **v2.0** (Q3 2026): Integration with capability marketplace

---

**相关 RFC**:
- RFC_AGENT_PROTOCOL_v1 (defines agents)
- RFC_CAPABILITY_SYSTEM_v1 (defines capabilities)
- RFC_HOT_LOADING_v1 (permission updates)

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
