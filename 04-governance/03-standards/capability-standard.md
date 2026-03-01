---
Type: Governance
Status: ACTIVE
Version: 1.0
Owner: '@Prime'
Created: 2026-02-19
Layer: L2
Constraint: REQUIRED
Authority: 04-governance/INDEX.md
---

# 🧬 Capability Standard — Agent Authority Matrix

## 0. Formal Summary

```
CapabilityStandard : Protocol
内涵  ≝ {Roles, Permissions, Constraints, Escalation}
外延  ≝ {cap | cap ∈ Agent ∧ cap.scope ∈ {read, write, exec}}
规则  ≝
    (CAP1) ∀agent: has_capabilities(agent, capability-level)
    (CAP2) ∀capability: guarded_by(capability, in-situ-governor)
    (CAP3) escalation(capability) ↔ authorization(escalation-request)
前置  ⊣ {SOUL.md § 1.2 (God Mode), § 2.1 (In-situ Governance)}
状态  🟢 EPOCH ALPHA
```

---

## 1. 角色体系 (Role System)

### 1.1 Role Hierarchy

```
GOD_MODE (INT0) — @Prime
    ↓ [God Mode Authority]
ADMIN (INT1) — System Operators (e.g., Sisyphus)
    ↓ [Administrative Authority]
BOARD (INT2) — Governance Board Members
    ↓ [Governance Authority]
AGENT (INT3) — External AI Agents (Claude Code, etc.)
    ↓ [Operational Authority]
PUBLIC (INT4) — Public Queries / Observers
    ↓ [Read-Only Authority]
```

### 1.2 Role Descriptions

| Role | Examples | Authorization Level | Primary Scope |
| :--- | :--- | :--- | :--- |
| **GOD_MODE** | @Prime | INT0 | Unrestricted (Constitutional Override) |
| **ADMIN** | Sisyphus, System Ops | INT1 | System maintenance, Infrastructure control |
| **BOARD** | RFC Reviewers | INT2 | Governance decisions, Policy changes |
| **AGENT** | Claude Code, Explore | INT3 | Task execution, RFC creation, limited writes |
| **PUBLIC** | Queries, Observers | INT4 | Read-only access, Dashboard viewing |

---

## 2. 权限矩阵 (Capability Matrix)

### 2.1 Read Capabilities

| Capability | GOD_MODE | ADMIN | BOARD | AGENT | PUBLIC |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Read SOUL.md | ✅ | ✅ | ✅ | ✅ | ✅ |
| Read config files | ✅ | ✅ | ✅ | ✅ | ❌ |
| Read memory logs | ✅ | ✅ | ✅ | ❌ | ❌ |
| Read RFC drafts | ✅ | ✅ | ✅ | ✅ | ❌ |
| Read audit trail | ✅ | ✅ | ✅ | ❌ | ❌ |
| Query system state | ✅ | ✅ | ✅ | ✅ | ✅ |
| View Dashboard | ✅ | ✅ | ✅ | ✅ | ✅ |

### 2.2 Write Capabilities

| Capability | GOD_MODE | ADMIN | BOARD | AGENT | PUBLIC |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Create RFC | ✅ | ✅ | ✅ | ✅ | ❌ |
| Approve RFC | ✅ | ✅ | ✅ | ❌ | ❌ |
| Modify governance standards | ✅ | ✅ | ❌ | ❌ | ❌ |
| Modify config | ✅ | ✅ | ❌ | ❌ | ❌ |
| Create memory entries | ✅ | ✅ | ✅ | ✅ | ❌ |
| Publish announcements | ✅ | ✅ | ✅ | ❌ | ❌ |
| Repair system | ✅ | ✅ | ❌ | ❌ | ❌ |

### 2.3 Execute Capabilities

| Capability | GOD_MODE | ADMIN | BOARD | AGENT | PUBLIC |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Execute commands | ✅ | ✅ | ✅ | ✅ | ❌ |
| Start/stop processes | ✅ | ✅ | ❌ | ❌ | ❌ |
| Modify code | ✅ | ✅ | ❌ | ❌ | ❌ |
| System reboot | ✅ | ✅ | ❌ | ❌ | ❌ |
| Escalate privileges | ✅ | ❌ | ❌ | ❌ | ❌ |
| Direct memory edit | ✅ | ✅ | ❌ | ❌ | ❌ |

---

## 3. 约束与限制 (Constraints & Limits)

### 3.1 Resource Constraints (Rule-R)

Every agent has resource quotas per session:

```
AGENT Role (INT3):
  - Max concurrent operations: 5
  - Max memory writes per hour: 1000
  - Max execution time per command: 300 seconds
  - Disk I/O quota: 100 MB/hour

ADMIN Role (INT1):
  - Max concurrent operations: 20
  - Max memory writes per hour: 10000
  - Max execution time per command: 3600 seconds
  - Disk I/O quota: 1 GB/hour

GOD_MODE (INT0):
  - No resource limits
```

### 3.2 Time Constraints (Rule-T)

- **Session TTL**: AGENT sessions expire after 4 hours of inactivity
- **Command Timeout**: 5 minutes for AGENT, 30 minutes for ADMIN
- **Audit Retention**: 90 days of logs (configurable)

### 3.3 Interrupt Constraints (Rule-I)

High-priority interrupts (INT0-INT1) can preempt low-priority work:

```
INT0 (GOD_MODE)     → Preempts all operations
INT1 (ADMIN)        → Preempts AGENT and PUBLIC
INT2 (BOARD)        → Preempts AGENT and PUBLIC
INT3 (AGENT)        → Queued in order
INT4 (PUBLIC)       → Lowest priority
```

---

## 4. 权限升级协议 (Capability Escalation)

### 4.1 Escalation Request Process

An AGENT can request escalation to ADMIN for specific tasks:

```bash
./brain escalate --reason "need_to_restart_daemon" --duration 3600
# → Request submitted to In-situ Governor
# → Governor evaluates against escalation policy
# → If approved, AGENT gains INT1 for 1 hour
# → Audit trail created with escalation justification
```

### 4.2 Escalation Approval Criteria

Governor automatically approves escalation if:

1. **Reversibility**: Action is reversible (e.g., restart, not delete)
2. **Necessity**: Action cannot be performed at current level
3. **Temporal Limit**: Escalation has explicit time limit
4. **Audit Justification**: Clear reason provided

### 4.3 Escalation Denial

Governor denies escalation for:

1. Destructive actions (delete, modify, purge)
2. Configuration changes
3. Policy modifications
4. Requests without clear justification

---

## 5. 代理人能力配置 (Agent Capability Configuration)

### 5.1 Agent Declaration

Each external agent declares its capabilities in `AGENT_MANIFEST`:

```yaml
# Example: Claude Code Agent
agent_name: claude-code
role: AGENT
authorization_level: INT3

capabilities:
  read:
    - source_code
    - rfc_drafts
    - system_config
  write:
    - rfc_draft
    - memory_entries
    - task_notes
  execute:
    - bash_commands (with limits)
    - ./brain commands

constraints:
  max_concurrent: 5
  max_execution_time: 300
  require_reversibility: true
```

### 5.2 Capability Audit

Every session logs:
- Agent identity (e.g., claude-haiku-4.5)
- Declared capabilities
- Actual capabilities used
- Any privilege escalations
- Governor rejections

### 5.3 GENE-Driven Scaffolding (RFC-014)

All agents instantiated via the `Sovereign Bridge` must adhere to the **Pro-GENE Logic Scaffolding**:

1. **Inherited Logic**: Agents must load logic fragments signed with `HMAC-SHA256` from the Hive GENE Library.
2. **Intent Penetration**: Mandatory pre-processing of user goals into 10-pillar primitives.
3. **Synaptic Plasticity**: Agents support feedback-driven parameter adjustments (e.g., logic priority) stored in `HiveMemory`.
4. **Self-Verification**: In-prompt execution of Axiom and Governance checks before finalizing any action.

---

## 6. 新能力添加协议 (New Capability Protocol)

### 6.1 Capability Lifecycle

```
PROPOSAL (RFC)
  ↓ [Board Reviews]
APPROVED (RFC Status = Active)
  ↓ [Implementation]
IMPLEMENTED (Code + Tests)
  ↓ [Deployment]
ACTIVE (In Capability Standard)
  ↓ [Periodic Review]
DEPRECATED (If obsolete)
```

### 6.2 Capability Addition Requirements

1. **RFC Proposal**: Must be formally proposed via RFC process
2. **Security Review**: Must pass security impact analysis
3. **Reversibility Check**: Must confirm reversibility constraints
4. **Documentation**: Must update this standard + SOUL.md
5. **Testing**: Must have unit + integration tests
6. **Governor Implementation**: Must implement in `in_situ_governor.py`

---

## 7. 违规与补救 (Violation & Remediation)

### 7.1 Violation Detection

Governor automatically detects:

- **Capability Violation**: Agent uses unauthorized capability
- **Resource Overage**: Agent exceeds quota
- **Time Constraint Breach**: Command exceeds timeout
- **Layer Escalation**: Privilege jump without approval

### 7.2 Violation Response

```
DETECTED
  ↓
LOGGED (to audit trail)
  ↓
EXECUTION STOPPED (if still running)
  ↓
AGENT NOTIFIED (with reason code)
  ↓
ESCALATION LIMIT UPDATED (if pattern detected)
  ↓
BOARD ALERT (if INT0 action required)
```

### 7.3 Remediation

Violating agent can request remediation:

```bash
./brain remediate --violation-id VIO-20260219-001
# → Request reviewed by ADMIN
# → If approved, capability restored with conditions
# → Audit entry created
```

---

## 8. 常见能力场景 (Common Capability Scenarios)

### Scenario 1: New RFC Creation

```
AGENT wants to create RFC
  ↓ [Has capability: write RFC]
  ✅ Allowed
  ↓ [Governor validates content]
  ✓ RFC created with AGENT as proposer
  ✓ Audit logged
```

### Scenario 2: System Restart

```
AGENT wants to restart daemon
  ↓ [Requires: execute process control]
  ❌ Not in AGENT capabilities
  ✓ Request escalation to ADMIN
  ↓ [Governor evaluates escalation]
  ✓ Escalation approved (reversible, justified)
  ✓ AGENT gains INT1 for 1 hour
  ✓ Restart executed
  ✓ Escalation auto-revoked after timeout
```

### Scenario 3: Config Modification

```
AGENT wants to modify system_config.yaml
  ↓ [Requires: write config]
  ❌ Not in AGENT capabilities
  ✓ Request escalation to ADMIN
  ↓ [Governor evaluates]
  ❌ Escalation denied (non-reversible)
  ✓ BOARD/ADMIN must make this change directly
```

---

## 9. 生命周期 (Lifecycle)

- **Status**: ACTIVE as of 2026-02-19
- **Review Cycle**: Every 30 days or on new threat detection
- **Supersedes**: Previous informal capability grants
- **Authority**: SOUL.md § 1.2 (God Mode), § 2.1 (Governance)

---

## Appendix A: Permission Lookup

```bash
# Check your current capabilities
./brain --whoami --verbose

# List all capabilities for a role
./brain --list-capabilities --role AGENT

# Check if action is permitted
./brain --can-execute "create_rfc" --role AGENT

# Audit own capability usage
./brain --audit-capabilities --session-id <id>
```

---

**Last Updated**: 2026-02-19  
**Authority**: SOUL.md § 1.2, § 2.1  
**Constraint**: NON-NEGOTIABLE (Constitutional requirement)

### V5.2 战略权限扩展
| 能力标识 | 描述 | 最低 Circle | 审计要求 |
| :--- | :--- | :---: | :--- |
| `CAP_COGNITION_SYNAPSE` | 创建、修改或持久化突触 (Logi-GENE) | 3 | BDSK + Prime |
| `CAP_GOVERNANCE_BDSK` | 发起或裁定 B.D.S.K. 辩证审计 | 2 | Multi-Agent |
| `CAP_GOVERNANCE_CIRCLE`| 创建或销毁动态信任圆环 (Trust Circles) | 2 | Track Bound |

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
