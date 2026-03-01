---
Type: RFC
ID: RFC-HOT
Status: DRAFT
Strategy: Interaction
Pack: CORE-PRIMITIVES
Version: '1.0'
Owner: '@Architect-'
Authority: 04-governance/02-protocols/RFC.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L3
---


> Meta-Mechanism Reference: 06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md

## 0. 形式化摘要 ≝

```
Rfchotloadingv120260216 ≝ { ... }
```


# RFC: Hot-Loading & Zero-Downtime Updates v1.0


**Target Layer**: L4 (基础设施层)  
**Impact**: 🟠 MEDIUM  
**Depends On**: RFC_AGENT_PROTOCOL_v1, RFC_CAPABILITY_SYSTEM_v1, RFC_SKILLFORGE_MARKETPLACE_v1

---

## 1. 目标 (Objective)

实现**零停机更新（Zero-Downtime Deployment）**，使得：
- Agent/Skill 可在运行中更新，无需重启
- 活跃任务不被中断
- 自动回滚失败的更新
- 完整的状态保留与恢复

---

## 2. 背景与问题 (Background)

### 现状
- 更新 Agent/Skill → 必须杀死进程 → 停止服务
- 导致 SLA 降低，用户体验差

### 需求
MCP 生态的成功部分原因是工具可动态加载。SharedBrain 需对等能力。

---

## 3. 前置依赖 (Prerequisites)

```
RFC_AGENT_PROTOCOL_v1              (Communication stability)
RFC_CAPABILITY_SYSTEM_v1           (Capability versioning)
RFC_SKILLFORGE_MARKETPLACE_v1      (Artifact source)
L4: hive.md                        (Orchestration)
```

---

## 4. 热加载架构设计 (Hot-Loading Architecture)

### 4.1 三层部署策略

```
┌──────────────────────────────┐
│ Blue-Green Deployment        │  ← Safe: Run both versions in parallel
│ (For breaking changes)       │
├──────────────────────────────┤
│ Canary Release               │  ← Gradual: Route % of traffic to new version
│ (For minor updates)          │
├──────────────────────────────┤
│ Rolling Update               │  ← In-place: Update Agent state gradually
│ (For patches)                │
└──────────────────────────────┘
```

### 4.2 State Snapshot & Restoration

```
Before Update:
┌────────────────────────────────────┐
│ Agent Instance (v1.0)              │
├────────────────────────────────────┤
│ State:                             │
│  - Active Task: task-123           │
│  - Memory: 512MB                   │
│  - Connections: 3                  │
│  - Pending Requests: 2             │
└────────────────────────────────────┘

Snapshot:
{
  "version": "1.0",
  "timestamp": "2026-02-16T10:30:00Z",
  "state": {
    "active_task": "task-123",
    "memory_mb": 512,
    "connections": 3,
    "pending_requests": [...],
    "custom_state": {
      "key1": "value1",
      ...
    }
  }
}

After Update:
┌────────────────────────────────────┐
│ Agent Instance (v1.1)              │
├────────────────────────────────────┤
│ State:                             │
│  - Restored from snapshot           │
│  - Same Task: task-123             │
│  - Memory: 512MB                   │
│  - Connections: 3                  │
│  - Pending Requests: 2             │
└────────────────────────────────────┘
```

---

## 5. Blue-Green Deployment (安全更新)

### 5.1 操作流程

```
Timeline:

T0: Hive 运行 v1.0, 处理所有流量
    ├─ Instance 1 (v1.0, active)
    ├─ Instance 2 (v1.0, active)
    └─ Instance 3 (v1.0, active)

T1: 准备 v1.1
    ├─ Instance 1 (v1.0, active)
    ├─ Instance 2 (v1.0, active)
    ├─ Instance 3 (v1.0, active)
    ├─ Instance 4 (v1.1, standup, not routing)
    ├─ Instance 5 (v1.1, standup, not routing)
    └─ Instance 6 (v1.1, standup, not routing)

T2: 健康检查 v1.1
    └─ All pass? 继续; fail? 回滚

T3: 切换流量到 v1.1
    ├─ Instance 1 (v1.0, idle)
    ├─ Instance 2 (v1.0, idle)
    ├─ Instance 3 (v1.0, idle)
    ├─ Instance 4 (v1.1, active)
    ├─ Instance 5 (v1.1, active)
    └─ Instance 6 (v1.1, active)

T4: 清理 v1.0 (几小时后)
    ├─ Instance 4 (v1.1, active)
    ├─ Instance 5 (v1.1, active)
    └─ Instance 6 (v1.1, active)
```

### 5.2 Health Check Protocol

```yaml
HealthCheck:
  endpoint: "/health"
  interval_sec: 5
  timeout_sec: 10
  
  checks:
    - name: "connectivity"
      type: "ping"
      
    - name: "capability_load"
      type: "capability_list"
      expected: ["consciousness", "reasoning", ...]
    
    - name: "dependencies"
      type: "dependency_check"
      expected: ["skillforge", "hive-connection"]
    
    - name: "state_integrity"
      type: "state_checksum"
      expected_hash: "..."

Response:
  status: "HEALTHY" | "DEGRADED" | "UNHEALTHY"
  checks:
    - name: "connectivity"
      status: "OK"
    - name: "capability_load"
      status: "OK"
    - ...
  message: "All checks passed"
  timestamp: ISO-8601
```

---

## 6. Canary Release (渐进式推出)

### 6.1 流量路由策略

```
Phase 1: 5% traffic
┌────────┬────────┬────────┬────────┬────────┐
│ v1.1   │ v1.0   │ v1.0   │ v1.0   │ v1.0   │
│ 1/20   │ 19/20  │        │        │        │
└────────┴────────┴────────┴────────┴────────┘

Phase 2: 25% traffic (after 1 hour if no errors)
┌────────┬────────┬────────┬────────┬────────┐
│ v1.1   │ v1.1   │ v1.1   │ v1.1   │ v1.0   │
│ 5/20   │ 15/20  │        │        │        │
└────────┴────────┴────────┴────────┴────────┘

Phase 3: 100% traffic (after 6 hours total if no errors)
┌────────┬────────┬────────┬────────┬────────┐
│ v1.1   │ v1.1   │ v1.1   │ v1.1   │ v1.1   │
│ 20/20  │        │        │        │        │
└────────┴────────┴────────┴────────┴────────┘
```

### 6.2 Canary Metrics

```
Monitor during canary:
- Error rate (target: no increase)
- Response latency (target: < 5% slowdown)
- Capability success rate (target: > 99%)
- Resource usage (target: < 10% increase)

If any metric breaches threshold:
→ Automatic rollback to v1.0
→ Alert to @Architect
```

---

## 7. Rolling Update (逐步更新)

### 7.1 Instance-by-Instance Update

```
For stateless updates (patches, no data loss):

Phase 1: Stop instance 1, update, restart
┌─────────┬─────────┬─────────┐
│ v1.0.1  │ v1.0.0  │ v1.0.0  │  ← Reduced capacity, but serving
└─────────┴─────────┴─────────┘

Phase 2: Update instance 2
┌─────────┬─────────┬─────────┐
│ v1.0.1  │ v1.0.1  │ v1.0.0  │
└─────────┴─────────┴─────────┘

Phase 3: Update instance 3
┌─────────┬─────────┬─────────┐
│ v1.0.1  │ v1.0.1  │ v1.0.1  │
└─────────┴─────────┴─────────┘
```

---

## 8. 回滚机制 (Rollback)

### 8.1 Automatic Rollback

```
Triggers for auto-rollback:
1. Health check fails > 3 consecutive times
2. Error rate > 10% (vs baseline)
3. Latency spike > 50%
4. Any critical exception

When triggered:
1. Hive routes traffic back to previous version
2. New version instances terminated
3. @Architect notified
4. Incident logged for review
```

### 8.2 Manual Rollback

```
@Architect can manually trigger:
"hive rollback v1.1 → v1.0"

Process:
1. Validate rollback target is healthy
2. Snapshot v1.1 state (for forensics)
3. Restore v1.0 instances with last known good state
4. Gradual traffic switch (5% → 25% → 100%)
```

---

## 9. 状态迁移 (State Migration)

### 9.1 Schema Evolution

```
v1.0 State:
{
  "task_id": "task-123",
  "status": "running",
  "memory_usage": 256
}

v1.1 State (with new fields):
{
  "task_id": "task-123",
  "status": "running",
  "memory_usage": 256,
  "gpu_usage": 0        ← New field
  "error_count": 0      ← New field
}

Migration:
1. Load v1.0 state
2. Add defaults for new fields: gpu_usage=0, error_count=0
3. Validate schema
4. Persist as v1.1 state
```

### 9.2 Incompatible Changes (Requires Manual Handling)

```
v1.0: "status": "running" | "idle" | "error"
v2.0: "state": "ACTIVE" | "IDLE" | "FAILED" | "PAUSED"

Migration needed:
- running → ACTIVE
- idle → IDLE
- error → FAILED

This requires explicit migration script authored at RFC review time.
```

---

## 10. 成功指标 (Success Criteria)

- [ ] Zero-downtime deployment success rate > 99.9%
- [ ] Canary phase detection time < 30 minutes
- [ ] Automatic rollback activation < 5 minutes
- [ ] State snapshot + restore time < 10 seconds
- [ ] No data loss on any rollback scenario
- [ ] Manual rollback execution < 2 minutes

---

## 11. 风险与缓解 (Risks)

| 风险 | 缓解 |
|:---|:---|
| State corruption during snapshot | Checksum verification + parallel backup |
| Incomplete state restoration | Dry-run validation before deploy |
| Version incompatibility | Protocol versioning (RFC_PROTOCOL_NEGOTIATION) |
| Customer traffic impact | Gradual canary + extensive health checks |

---

## 12. 操作手册 (Operational Playbook)

### Deploy Procedure

```bash
# 1. Prepare
hive prepare-deployment sku_defs/ v1.1

# 2. Blue-Green setup
hive blue-green-setup v1.0 v1.1

# 3. Health check
hive health-check v1.1
# Output: "10/10 instances healthy"

# 4. Start canary (5%)
hive canary-start v1.1 --traffic 5%

# 5. Monitor (automated)
hive monitor-canary --duration 1h --error-threshold 1%

# 6. Proceed if OK
hive canary-proceed --target 100%

# 7. Cleanup
hive cleanup-blue-green v1.0
```

---

## 13. 演化路线 (Roadmap)

- **v1.0** (Q1 2026): Blue-Green + Canary + Manual rollback
- **v1.1** (Q2 2026): Automatic feature flags (A/B testing)
- **v2.0** (Q3 2026): Multi-region deployments

---

**相关 RFC**:
- RFC_SKILLFORGE_MARKETPLACE_v1 (artifact source)
- RFC_CAPABILITY_SYSTEM_v1 (versioning)
- RFC_AGENT_PROTOCOL_v1 (heartbeat + health checks)

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
