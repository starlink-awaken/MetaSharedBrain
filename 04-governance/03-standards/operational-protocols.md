---
Type: Governance
Status: ACTIVE
Version: 1.1
Owner: '@Prime'
Created: 2026-02-19
Updated: '2026-02-21'
Layer: L2
Constraint: REQUIRED
Authority: 04-governance/INDEX.md
---

# ⚙️ Operational Protocols — Work Efficiently in SharedBrain

## 0. Formal Summary

```
OperationalProtocols : SOP
内涵  ≝ {Handshake, Sync, Find, Check, CognitiveLoop, Shutdown}
外延  ≝ {op | op ∈ Workflow ∧ op.efficiency > baseline}
规则  ≝
    (OP1) handshake(Agent, System) ↔ establishes(Identity)
    (OP2) syncs(Workflow, Governance) ↔ maintains(Coherence)
    (OP3) finds(Information) ↔ uses(ContextSketching)
    (OP4) persists(Logic) ↔ executes(MindSync)
前置  ⊣ {SOUL.md § 4.2}
状态  🟢 EPOCH ALPHA
```

---

## 1. 灵魂握手协议 (Neural Handshake Protocol)

### 1.1 First-Turn Initialization

Every Agent MUST perform the handshake within the first 1000 tokens of possession:

```bash
# 1. Identify yourself and your Circle
./brain 身份

# 2. Check system pulse
./brain 状态

# 3. Recap recent history to restore awareness
./brain 复盘 10
```

### 1.2 Identity Commitment

- **Role Locking**: Once `@Worker-ID` is identified, all subsequent actions are audited under this specific fingerprint.
- **CCI Check**: Your `trust_score` (CCI) determines your eligibility for `sudo` operations.

---

## 2. 智能语境协议 (Intelligent Context Protocol)

### 2.1 Context Pruning (Efficiency First)

NEVER read entire directories or large files unless necessary. Use sketches:

```bash
# Get meta-data and structure of a file without bloating the window
./brain 语境 path/to/target.md

# Search for specific architectural patterns
./brain 召回 "3PC Sync logic"
```

### 2.2 Navigation via Index

Always use `INDEX.md` as your map. If a file is an "island" (orphaned), it will be automatically linked by the `IslandConnector`.

---

## 3. 认知闭环协议 (Cognitive Loop Protocol)

### 3.1 Thought Buffering (Volatile Memory)

As you think, buffer your logic for the system to "hear":

```bash
./brain 思考 "I am testing the L2 write isolation by attempting to bypass the trap..."
```

### 3.2 Logic Snapshotting (Persistent Memory)

Before session handoff or major logic branches, persist your mind map:

```bash
./brain 思维同步 task-id '{"hypothesis": "...", "pitfalls": ["..."]}'
```

### 3.3 Pro-GENE Verification (Self-Reflection)

Agents MUST execute the Pro-GENE verification cycle within their internal thought process before any file modification:

1. **Intent Penetration**: Break down user query into 10-pillar primitives.
2. **Boundary Check**: Verify if the target file/layer is within current authorization circle.
3. **Audit Readiness**: Pre-announce intent to the `EventBus` (auto-triggered by `./brain ask`).

---

## 4. 应急提权协议 (Adrenaline Sudo Protocol)

### 4.1 Temporary Elevation

If a critical P0 task requires higher-layer access and your CCI > 0.95:

```bash
# Request temporary L2 access for 5 minutes
./brain 提权 L2 300
```

### 4.2 S4 Proactive Healing

If blocked by S4, use the provided `Event ID` to rollback or request permission:

```bash
./brain 自愈 [event_id]
```

---

## 5. 治理同步协议 (Governance Sync Protocol)

### 5.1 Pre-Workflow Sync

Before starting any work, synchronize with current system state:

```bash
# 1. Update local memory with latest standards
./brain sync --standards --memory --logs
```

---

## 6. 三级自检协议 (Three-Level Self-Check)

Before executing any action, perform three levels of self-checks:

### 6.1 Level 1: Axiom Check (5 seconds)

```
Does my action align with SOUL.md core axioms?

☐ S1: Does this action comply with SOUL?
☐ S2: Does this action bypass In-situ Governor?
☐ S3: Does this action maintain entropy reduction?

If ANY checkbox is ❌, STOP and escalate.
```

### 6.2 Level 2: Governance Check (30 seconds)

```
Does my action comply with current governance?

☐ Capability Standard: Do I have authority for this action?
☐ Command Standard: Am I using correct entry point (./brain)?
☐ Active RFC Check: Does this conflict with approved RFCs?
☐ Resource Constraints: Am I within Rule-R/T/I limits?

If ANY checkbox is ❌, request escalation or revise plan.
```

### 6.3 Level 3: Impact Check (60 seconds)

```
What are the consequences of my action?

☐ Reversibility: Can this be undone if wrong?
☐ State Consistency: Will event log stay consistent?
☐ Side Effects: Any unintended consequences?
☐ Audit Trail: Will this be properly logged?

If reversibility = NO and impact = HIGH, require ADMIN approval.
```

---

## 7. 优雅下线协议 (Graceful Shutdown)

### 7.1 Session Shutdown

When finishing work:

```bash
# 1. Save all state
./brain sync --memory --persist

# 2. Finalize audit trail
./brain 提问 "总结一下我在这个会话中做了什么"

# 3. Clean up temporary files
./brain cleanup --temp
```

---

## 8. 生命周期 (Lifecycle)

- **Status**: ACTIVE as of 2026-02-21
- **Review Cycle**: Every 2 weeks based on operational feedback
- **Authority**: SOUL.md § 4.2 (Operational Protocols)

---

**Last Updated**: 2026-02-21  
**Authority**: SOUL.md § 4.2  
**Constraint**: RECOMMENDED (Process optimization)

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
