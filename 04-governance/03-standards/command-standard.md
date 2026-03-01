---
Type: Governance
Status: ACTIVE
Version: 1.1
Owner: '@Prime'
Created: 2026-02-19
Updated: 2026-02-21
Layer: L2
Constraint: REQUIRED
Authority: 04-governance/INDEX.md
---

# 📋 Command Standard — Unified System Interface

## 0. Formal Summary

```
CommandStandard : Protocol
内涵  ≝ {EntryPoint, CommandMatrix, Authorization, Execution}
外延  ≝ {cmd | cmd ∈ SharedBrain ∧ cmd.route = ./brain}
规则  ≝
    (C1) ∀command ∈ System: executes_via(command, ./brain)
    (C2) ∀command: authorized(command, capability-standard.md)
    (C3) ∀command: governs(command, in-situ-governor)
前置  ⊣ {SOUL.md § 4.2}
状态  🟢 EPOCH ALPHA
```

---

## 1. 统一操作入口 (Unified Entry Point)

**The Single Source of Truth**: All system operations route through the `./brain` command.

```bash
# Standard invocation
./brain [command] [options]

# Examples
./brain 状态              # System status
./brain 提问 "query"      # Ask system
./brain 身份              # Agent identity trace (whoami)
./brain 语境 <path>       # Token-efficient file sketch (context)
```

### 1.1 Entry Point Enforcement

- **CLI Gateway**: `./brain` script is the ONLY permitted entry point for system operations
- **No Direct Calls**: Never invoke internal systems directly (e.g., `python 08-infrastructure/...`)
- **Authorization Check**: Every command passes through `in-situ-governor` before execution
- **Audit Trail**: All commands logged to `07-memory/02-state/event_log.db`

---

## 2. 命令矩阵 (Command Matrix)

### 2.1 Core Command Categories

| Category | Command | Purpose | Authorization | Reversible |
| :--- | :--- | :--- | :--- | :--- |
| **Status** | `状态` | System status check | PUBLIC | YES |
| **Status** | `脉搏` | Neural pulsar heartbeat | PUBLIC | YES |
| **Identity** | `身份` | Load Worker identity (whoami) | AGENT | YES |
| **Query** | `提问` | Ask system question | PUBLIC | YES |
| **Context** | `语境` | Token-efficient file sketch | AGENT | YES |
| **Memory** | `召回` | Semantic recall from knowledge | AGENT | YES |
| **Memory** | `复盘` | Last N events recap | AGENT | YES |
| **Cognition**| `思考` | Buffer volatile thoughts (think) | AGENT | YES |
| **Cognition**| `思维同步`| Save/Load task logic snapshots | AGENT | YES |
| **Visual** | `展示` / `dashboard` | Show system dashboard | PUBLIC | YES |
| **Execution** | `执行` | Execute action | AGENT | YES |
| **Authority** | `提权` | Temporary L2/L1 elevation (sudo) | AGENT (CCI>0.95)| YES |
| **Recovery** | `自愈` | Physical S3 rollback (heal) | AGENT | YES |
| **Governance** | `审议` | Review RFC proposal | BOARD | YES |
| **Governance** | `发布` | Publish announcement | BOARD | NO |
| **Admin** | `修复` | System repair/remediation | ADMIN | PARTIAL |
| **Admin** | `重启` | System reboot | ADMIN | PARTIAL |
| **Control** | `停止` | Graceful shutdown | GOD_MODE | NO |

### 2.2 Authorization Levels

```
GOD_MODE (INT0)        ← @Prime only
  ├─ ADMIN (INT1)      ← System operators
  ├─ BOARD (INT2)      ← Governance board
  ├─ AGENT (INT3)      ← External agents
  └─ PUBLIC (INT4)     ← Anyone
```

### 2.3 Example Command Flows

#### 2.3.1 Public Query
```bash
./brain 提问 "系统当前的一致性指标是多少？"
# Authorization: PUBLIC
# Governor Path: Axiom Check → Physical Audit → Reversibility → Layer Alignment
# Response: Direct answer from Cortex
```

#### 2.3.2 Agent Execution
```bash
./brain 执行 "创建 RFC 草案" --rfc-id "RFC-20260219-001"
# Authorization: AGENT (requires valid agent context)
# Governor Path: Full 5-stage validation
# Reversibility: Full audit trail created
```

#### 2.3.3 Board Governance
```bash
./brain 审议 --proposal "RFC-20260219-001"
# Authorization: BOARD
# Governor Path: Constitutional alignment check
# Result: Approval/Rejection with quorum requirements
```

---

## 3. 执行流程 (Execution Flow)

### 3.1 5-Stage Validation (From SOUL.md § 2.1)

Every command must pass:

1. **公理溯源** (Axiom Source): Intent aligns with vision? Check against `03-vision/01-mission/`
2. **物理审计** (Physical Audit): Violates R/T/I rules? Check against Rule-R/T/I in `in_situ_governor.py`
3. **可逆性评估** (Reversibility Assessment): Destructive actions controlled? Check `reversibility-matrix.md`
4. **层级对齐** (Layer Alignment): No privilege escalation? Check `layer-hierarchy.md`
5. **先例比对** (Precedent Comparison): Repeated known errors? Check `07-memory/03-knowledge/failure-cases.md`

### 3.2 Execution State Machine

```
RECEIVED
  ↓ [Authorization Check]
AUTHORIZED
  ↓ [5-Stage Validation]
VALIDATED
  ↓ [Reversibility Setup]
SAFE
  ↓ [Execution]
EXECUTING
  ↓ [Result Capture]
COMPLETED / FAILED
  ↓ [Audit Logging]
LOGGED
```

---

## 4. 命令语法 (Command Syntax)

### 4.1 General Format
```
./brain <command> [<subcommand>] [--flag value] [positional-args...]
```

### 4.2 Common Patterns

```bash
# No arguments
./brain 状态

# With positional argument
./brain 提问 "your question here"

# With named flags
./brain 执行 --action-type repair --severity high

# With config override
./brain 展示 --format json --output-file report.json
```

### 4.3 Error Handling

```bash
# Invalid command
./brain 无效命令
# → Error: Unknown command. See ./brain --help

# Authorization denied
./brain 停止  # (as non-GOD_MODE user)
# → Error: Authorization denied (requires GOD_MODE)

# Physical audit failed
./brain 执行 "delete-all-memory"
# → Error: Physical audit failed (violates Rule-I)
```

---

## 5. 命令扩展协议 (Command Extension Protocol)

### 5.1 Adding New Commands

All new commands must:

1. Be registered in `04-governance/03-standards/command-registry.json`
2. Have a corresponding authorization level
3. Implement 5-stage validation
4. Be documented in this standard
5. Pass unit tests

### 5.2 Command Registry Schema

```json
{
  "command": "修复",
  "authorization_level": "ADMIN",
  "description": "System repair and remediation",
  "reversible": "PARTIAL",
  "stage_validation": [
    "axiom_check",
    "physical_audit",
    "reversibility",
    "layer_alignment",
    "precedent_comparison"
  ],
  "audit_required": true,
  "handler": "08-infrastructure/02-systems/commands/repair.py"
}
```

---

## 6. 生命周期 (Lifecycle)

- **Status**: ACTIVE as of 2026-02-19
- **Review Cycle**: Every 30 days or on major system change
- **Supersedes**: Any informal command conventions
- **Authority**: SOUL.md § 4.2

---

## Appendix A: Quick Reference

```bash
# Get all available commands
./brain --help

# Get command-specific help
./brain <command> --help

# List current authorization level
./brain --whoami

# Dump command execution log
./brain --audit-log --last 100
```

---

**Last Updated**: 2026-02-19  
**Authority**: SOUL.md § 4.2 (Operational Protocols)  
**Constraint**: NON-NEGOTIABLE (Constitutional requirement)

### V5.2 扩展指令 (Implementation Phase)
- `./brain synapse --extract`: 从日志中提炼决策路径。
- `./brain audit --bdsk`: 执行辩证审计工作流。
- `./brain circle --status`: 查看当前任务的信任圆环状态。

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`

#### ./brain gcpp
- **作用**: 触发全域相干性传播引擎 (GCPP)。
- **逻辑**: 自动扫描 Git 变动，更新受影响的 INDEX、README 和公告板。
- **约束**: L0-L2 层的变更会触发安全拦截，需人工确认。

#### ./brain synapse
- **作用**: 提取当前或指定会话的决策突触。
- **输出**: JSON 格式的逻辑节点图 (Decision Path)。
- **用途**: 用于跨会话知识对齐和冷启动优化。
