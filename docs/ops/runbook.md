---
Type: Runbook
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: 02-heaven/05-fabrication/architecture.md
Created: '2026-02-26'
Layer: L4
Maturity: 80
Constraint: REQUIRED
---

# SharedBrain Operational Runbook

> **Battle-tested procedures for operating, recovering, and maintaining SharedBrain.**
> When something breaks at 2am, start here.

---

## Table of Contents

1. [Quick Reference](#1-quick-reference)
2. [Environment Setup](#2-environment-setup)
3. [Database Reference](#3-database-reference)
4. [Common Incident Procedures](#4-common-incident-procedures)
5. [Database Backup & Recovery](#5-database-backup--recovery)
6. [Rollback Procedures](#6-rollback-procedures)
7. [Security Procedures](#7-security-procedures)
8. [Monitoring & Observability](#8-monitoring--observability)
9. [Pre-commit Gate Reference](#9-pre-commit-gate-reference)
10. [Architecture Reference](#10-architecture-reference)

---

## 1. Quick Reference

The most important commands. Start here.

```bash
./brain check       # Run governance check
./brain status      # System status + GovernanceRegistry stats
./brain dashboard   # Full dashboard
./brain health      # Health check
```

| Command | When to Use |
|---|---|
| `./brain check` | After any structural change; CI equivalent locally |
| `./brain status` | First command when diagnosing an unknown problem |
| `./brain dashboard` | Full situational awareness — all pillars at once |
| `./brain health` | Lightweight liveness probe; safe to run frequently |

---

## 2. Environment Setup

### Prerequisites

| Requirement | Version | Config File |
|---|---|---|
| Python | 3.10 | `.python-version` |
| Node.js | 18 | `.nvmrc` |
| pnpm | latest | `pnpm-workspace.yaml` |

### Install Dependencies

```bash
# Python runtime deps
pip install -r requirements.txt

# Python dev/test deps
pip install -r requirements-dev.txt

# Node deps
pnpm install
```

### Configure Environment

```bash
# Copy the example and fill in required values
cp .env.example .env
```

Open `.env` and set at minimum:

- `SOVEREIGN_KEY` — required for system identity and signing
- `OPENAI_API_KEY` / `ANTHROPIC_API_KEY` — if using LLM integrations

> **NEVER commit `.env` to git.** It is in `.gitignore`. If you accidentally stage it, run `git rm --cached .env` immediately.

---

## 3. Database Reference

SharedBrain uses SQLite throughout. All databases are file-based; no server required.

### Primary Databases

| Database | Location | Purpose | Key Tables |
|---|---|---|---|
| `HIVE_CORE.db` | repo root | Core system events, audit trail, governance runs | `audit_events`, `violations`, `governance_runs`, `events`, `ledger` |
| `hive_memory.db` | repo root | Memory persistence (primary) | varies |
| `l0_audit.db` | repo root | L0 (02-heaven) audit trail | varies |

### Extended Storage

| Path | Purpose |
|---|---|
| `07-memory/04-sqlite/` | Neural bus, system state, task pool, consensus, hive nodes |
| `07-memory/02-state/` | Energy ledger, event log, omniscient chain |
| `07-memory/11-backups/` | SQLite snapshots — **intentional versioned backups, do not delete** |

### ⚠️ CRITICAL: WAL Files

**Never commit `*.db-shm`, `*.db-wal`, or `*.db-journal` files.** These are SQLite write-ahead log artifacts — they are in `.gitignore` and must stay there. If they appear in `git status`, something went wrong.

```bash
# Verify they are excluded
git check-ignore -v *.db-wal *.db-shm *.db-journal
```

---

## 4. Common Incident Procedures

### 4.1 Governance Check Failing

Governance failures block CI and pre-commit. Diagnose and fix systematically.

```bash
# Full diagnosis — see all violations
python3 10-support/01-scripts/governance_check.py

# Auto-fix what can be fixed automatically
python3 10-support/01-scripts/governance_check.py --fix

# Check a specific file only
python3 10-support/01-scripts/governance_check.py --path <file>
```

**Triage flow:**
1. Run without `--fix` first to understand the scope
2. Apply `--fix` for mechanical issues (missing frontmatter fields, formatting)
3. Manual intervention required for: missing Authority references, layer violations, broken cross-references

---

### 4.2 WAL File Stuck (Database Locked)

Symptoms: `database is locked`, large `*.db-wal` files, stale `-shm` artifacts.

```bash
# Checkpoint specific critical databases
python3 -c "
import sqlite3
for db in ['HIVE_CORE.db', 'hive_memory.db', 'l0_audit.db']:
    try:
        con = sqlite3.connect(db)
        con.execute('PRAGMA wal_checkpoint(TRUNCATE)')
        con.close()
        print(f'✓ {db} checkpointed')
    except Exception as e:
        print(f'✗ {db}: {e}')
"

# OR: checkpoint everything at once (preferred)
python3 10-support/01-scripts/wal_checkpoint.py
```

**Checkpoint modes:**

| Mode | Behavior | When to Use |
|---|---|---|
| `PASSIVE` | Non-blocking, best-effort | Default; safe anytime |
| `FULL` | Waits for readers to finish | Before backup |
| `RESTART` | FULL + resets WAL header | When WAL is large |
| `TRUNCATE` | RESTART + truncates WAL file | Recovering disk space |

If checkpointing fails with "database is locked," find the locking process:

```bash
lsof | grep "HIVE_CORE.db"   # macOS/Linux
# Kill the offending PID if it's a stale process
```

---

### 4.3 CI Pipeline Failing

Check the specific failure category in GitHub Actions output, then apply the targeted fix.

**Ruff lint failure:**
```bash
ruff check . --fix   # auto-fix safe issues
ruff check .         # verify clean
```

**Test failure:**
```bash
# Standard test run (excludes integration tests requiring external services)
pytest tests/ -v \
  --ignore=tests/test_siliconflow_integration.py \
  --ignore=tests/test_nvidia_integration.py \
  --ignore=tests/test_ollama_integration.py

# Run a single failing test with full output
pytest tests/<test_file>.py::test_name -v -s
```

**Governance failure:**
```bash
python3 10-support/01-scripts/governance_check.py --fix
python3 10-support/01-scripts/governance_check.py   # verify clean
```

**Dependency vulnerability:**
See [Section 4.4](#44-dependency-vulnerabilities-found).

---

### 4.4 Dependency Vulnerabilities Found

```bash
# Python: audit requirements
pip-audit -r requirements.txt

# JavaScript: audit node packages
pnpm audit

# Fix JS vulnerability (update to patched version)
pnpm update <package>@<patched-version>
pnpm install
pnpm audit   # verify resolved
```

For Python vulnerabilities, update `requirements.txt` with the patched version, then re-audit.

---

### 4.5 Git Lock File Error

Symptom: `fatal: Unable to create '.git/index.lock': File exists`

Cause: A previous git operation was interrupted (crash, force-kill, etc.).

```bash
# Safe to remove if no git operation is currently running
rm -f .git/index.lock
git status   # verify clean state
```

> Do not remove `.git/index.lock` if another git process is actively running — verify with `ps aux | grep git` first.

---

## 5. Database Backup & Recovery

### Manual Backup

```bash
python3 10-support/01-scripts/auto_backup.py
```

### WAL Checkpoint Before Backup (Best Practice)

Always checkpoint WAL files before a backup to ensure a consistent snapshot:

```bash
python3 10-support/01-scripts/wal_checkpoint.py --mode FULL
```

Or manually for fine-grained control:

```bash
python3 -c "
import sqlite3, glob
for db in glob.glob('**/*.db', recursive=True):
    if not any(x in db for x in ['node_modules', '.runtime', '11-backups', '09-audit']):
        try:
            con = sqlite3.connect(db)
            con.execute('PRAGMA wal_checkpoint(PASSIVE)')
            con.close()
        except: pass
print('Checkpoint complete')
"
```

### Recovery from Snapshot

```bash
# List available backups
python3 10-support/01-scripts/restore_backup.py --list

# Dry run first — always
python3 10-support/01-scripts/restore_backup.py --backup <file> --dry-run

# Restore (only after dry run confirms correct target)
python3 10-support/01-scripts/restore_backup.py --backup <file>
```

> Backups are stored in `07-memory/11-backups/`. These are **intentional** — do not prune them without reviewing the retention policy.

---

## 6. Rollback Procedures

### Rollback Last Commit

```bash
git revert HEAD --no-commit
git commit -m "revert: rollback <description>"
```

### Rollback to Specific Commit

```bash
# Find the target commit
git log --oneline -10

# Revert the range (non-destructive)
git revert <hash>..HEAD --no-commit
git commit -m "revert: rollback to <hash>"
```

### ⛔ NEVER use `git reset --hard` on `main`

`git reset --hard` rewrites history — this breaks other contributors and any CI reference to those commits. **Always use `git revert`**, which creates a new commit preserving the audit trail.

| ✅ Safe | ⛔ Dangerous |
|---|---|
| `git revert HEAD` | `git reset --hard HEAD~1` |
| `git revert <hash>..HEAD` | `git push --force` on main |

---

## 7. Security Procedures

### Full Security Scan

```bash
# Python vulnerability audit
pip-audit -r requirements.txt

# JavaScript vulnerability audit
pnpm audit

# Static code analysis for security issues
bandit -r 08-infrastructure/02-systems/ -ll
```

### Update Vulnerable JavaScript Package

```bash
pnpm update <package>@<version> --filter <workspace>
pnpm install
pnpm audit     # verify resolved
```

### Rotate a Compromised Key

1. Immediately revoke the compromised key at the provider
2. Generate a new key
3. Update `.env` locally (never in git)
4. Update the secret in GitHub Actions (Settings → Secrets → Actions)
5. Run `./brain health` to confirm system comes up clean
6. Add an entry to `HIVE_CORE.db` `audit_events` table documenting the rotation

---

## 8. Monitoring & Observability

### Check Governance Run History

```bash
python3 -c "
import sqlite3
con = sqlite3.connect('HIVE_CORE.db')
rows = con.execute(
    'SELECT run_at, violations_found, violations_fixed, duration_ms '
    'FROM governance_runs ORDER BY run_at DESC LIMIT 10'
).fetchall()
for r in rows:
    print(r)
con.close()
"
```

### System Status (includes GovernanceRegistry last run)

```bash
./brain status
```

### Check Audit Trail

```bash
python3 -c "
import sqlite3
con = sqlite3.connect('HIVE_CORE.db')
rows = con.execute(
    'SELECT timestamp, event_type, actor, summary '
    'FROM audit_events ORDER BY timestamp DESC LIMIT 20'
).fetchall()
for r in rows:
    print(r)
con.close()
"
```

### Check Active Violations

```bash
python3 -c "
import sqlite3
con = sqlite3.connect('HIVE_CORE.db')
rows = con.execute(
    'SELECT file_path, violation_type, severity, detected_at '
    'FROM violations WHERE resolved_at IS NULL '
    'ORDER BY severity DESC, detected_at DESC'
).fetchall()
print(f'{len(rows)} unresolved violations')
for r in rows:
    print(r)
con.close()
"
```

### Check Immune Response Threat Overlay (RFC-032)

```bash
# Read current threat level (updated every 6 pulses ~30min when ImmuneSubscriber active)
cat 07-memory/08-cache/threat_overlay.json 2>/dev/null | python3 -m json.tool
```

Expected output:
```json
{
  "threat_level": "CLEAN",   // CLEAN | WARN | CRITICAL
  "violations_24h": 0,
  "generated_at": "2026-02-27T..."
}
```

### Check Subconscious Dream Reports (RFC-033)

```bash
# List recent dream cycles
ls -lt 07-memory/09-audit/dream_reports/ 2>/dev/null | head -5
# Read latest dream insights
ls 07-memory/09-audit/dream_reports/*.json 2>/dev/null | tail -1 | xargs cat | python3 -m json.tool
```

---

## 9. Pre-commit Gate Reference

The pre-commit hook (`.git/hooks/pre-commit`) enforces three sequential gates on every commit:

| Gate | Tool | What It Checks |
|---|---|---|
| 1 | `ruff` | Lint — fast, style and correctness |
| 2 | `governance_check.py` | Structural integrity — frontmatter, Authority, layer compliance |
| 3 | `resonance_engine.py` | System-wide impact analysis — cross-pillar ripple effects |

### Bypass (Emergency Hotfixes Only)

```bash
git commit --no-verify -m "emergency: <reason>"
```

> **⚠️ Mandatory follow-up** after any `--no-verify` commit:
> ```bash
> python3 10-support/01-scripts/governance_check.py --fix
> ```
> Open a follow-up issue documenting the bypass reason and remediation steps.

---

## 10. Architecture Reference

### Layer Stack

```
L-2: 00-origin      — Genesis declarations (immutable)
L-1: 01-philosophy  — Meta-model
L0:  02-heaven      — Universal laws (MUST NOT violate)
L1:  03-vision      — Strategy
L2:  04-governance  — Standards, RFCs
L3:  05-actors      — Roles; 06-context — Active work
L4:  07-memory      — Persistence; 08-infrastructure — Systems
     09-output      — Reports; 10-support — Scripts/tools
```

### Authority Hierarchy

```
L0 (02-heaven) > L1 (03-vision) > L2 (04-governance) > L3 (05-actors / 06-context) > L4
```

Higher layers cannot be overridden by lower layers. If L4 implementation conflicts with L0 law, the implementation is wrong — not the law.

### Key Components

| Component | Location | Role |
|---|---|---|
| Brain CLI | `./brain` | Shell dispatcher — entry point for all operational commands |
| Conductor | `./conductor` | Orchestration engine |
| GovernanceRegistry | `10-support/01-scripts/` | Writes to `HIVE_CORE.db governance_runs` table |
| CI/CD | `.github/workflows/ci.yml` | GitHub Actions pipeline |
| Pre-commit | `.git/hooks/pre-commit` | Local 3-gate enforcement |

---

*This runbook reflects system state as of v1.0.0. Keep it updated when procedures change — a stale runbook is worse than no runbook.*

---

## Section 7: DB Recovery SOPs

### 7.1 WAL Corruption Recovery

**症状**: `sqlite3.DatabaseError: database disk image is malformed` 或 WAL文件 >100MB

**步骤**:
```bash
# 1. 备份原始文件
cp HIVE_CORE.db HIVE_CORE.db.bak.$(date +%Y%m%d_%H%M%S)
cp hive_memory.db hive_memory.db.bak.$(date +%Y%m%d_%H%M%S)

# 2. 尝试WAL checkpoint (强制)
sqlite3 HIVE_CORE.db "PRAGMA wal_checkpoint(TRUNCATE);"

# 3. 若checkpoint失败，导出数据
sqlite3 HIVE_CORE.db ".dump" > HIVE_CORE_dump.sql

# 4. 重建数据库
mv HIVE_CORE.db HIVE_CORE.db.corrupt
sqlite3 HIVE_CORE.db < HIVE_CORE_dump.sql

# 5. 验证
sqlite3 HIVE_CORE.db "PRAGMA integrity_check;"
```

**自动化工具**:
```bash
python3 10-support/01-scripts/wal_checkpoint.py --verbose
```

**预防措施**:
- WAL模式下 `-wal` 文件应定期checkpoint（Brain自动每30分钟执行）
- 监控: `ls -lh *.db-wal` — 若 >50MB 需立即checkpoint

---

### 7.2 回滚操作流程

**原则**: 每个Tier变更都应可通过单个 `git revert` 回滚

```bash
# 查找需要回滚的commit
git log --oneline -10

# 单commit回滚 (保留历史)
git revert <commit-sha> --no-edit
git push origin main

# 回滚到标签 (紧急情况)
git checkout v0.pre-apex -- .  # 恢复所有文件到标签状态
git commit -m "revert: emergency rollback to v0.pre-apex"
git push origin main

# 验证回滚
./brain check
./brain dashboard
```

**回滚决策树**:
```
系统不可用?
  ├── YES → 立即回滚到最近稳定标签
  └── NO
      ├── 功能regression? → git revert 具体commit
      └── 性能退化? → 分析后决定，可接受则不回滚
```

---

### 7.3 紧急事故响应 (On-Call Guide)

**Level 1 - 警告 (不影响功能)**
- Brain CLI slow (>5s): `./brain dashboard` 检查资源
- 治理违规: `./brain check --verbose` 查看详情

**Level 2 - 故障 (功能受限)**
1. `./brain dashboard` — 获取系统状态快照
2. 检查日志: `tail -100 logs/brain.log 2>/dev/null || journalctl -u sharedbrain -n 100`
3. 重启服务: `./brain heal`
4. 若无效: `git stash && git pull && ./brain heal`

**Level 3 - 严重故障 (系统不可用)**
1. 立即备份DB: `cp *.db /tmp/sb_emergency_$(date +%s)/`
2. 回滚到稳定版本 (见7.2)
3. 检查 `git log --oneline -5` 找到问题commit
4. `git revert <sha>` 并 push

**升级路径**: @Prime → 参考 `02-heaven/` 法则层

---

## Section 8: 安全操作规程

### 8.1 密钥管理

```bash
# 生成主权密钥
python3 -c "import secrets; print(secrets.token_hex(32))"

# 写入 .env (不提交git)
echo "SHAREDBRAIN_SOVEREIGN_KEY=<生成的密钥>" >> .env

# 验证 .env 在 .gitignore 中
grep "\.env" .gitignore
```

### 8.2 安全扫描

```bash
# Python CVE扫描
pip-audit

# Node CVE扫描  
pnpm audit

# 代码安全扫描
bandit -r 08-infrastructure/02-systems/core/ -ll
```

---

## Section 9: CI/CD 操作

### 9.1 本地质量检查 (等同CI)

```bash
# 运行所有检查 (与CI完全相同)
make ci  # 如果Makefile存在
# 或手动:
ruff check . --select E,F,B,W --ignore E701,E702
python3 -m pytest tests/ -q --ignore=tests/test_siliconflow_integration.py \
  --ignore=tests/test_nvidia_integration.py --ignore=tests/test_ollama_integration.py
```

### 9.2 Pre-commit Hook 绕过 (紧急)

```bash
# 跳过pre-commit (仅紧急情况)
git commit --no-verify -m "emergency: skip pre-commit"

# 单独运行某个gate
ruff check . --ignore E701,E702
python3 10-support/01-scripts/governance_check.py --verbose
```

### 9.3 Tag管理

```bash
# 创建稳定版本tag
git tag -a v1.0.0 -m "Release v1.0.0 — Project Apex complete"
git push origin v1.0.0

# 查看所有tags
git tag -l | sort -V

# 当前tags
# v0.pre-apex — Project Apex基线 (2026-02-26)
```

*Updated: 2026-02-27 — Project Apex T4*



---

# 附录：SOUL 操作章节 (Extracted from SOUL.md v1.3.0)

## Part VI: 故障与应急

### 6.1 紧急停机协议

**哲学意义**: 优雅的死亡是生命尊严的体现。紧急停机不是失败，而是负责任的自我终止。

**触发**: INT0 中断 | Critical 威胁 | EU=0 | 数据库不可恢复 | 5min 内崩溃 3 次

**停机步骤** (60s 内):
1. **立即响应** (<1s): 停写 → 冻结 → 信号
2. **状态保存** (<5s): 快照 → 刷盘 → 任务 → 上下文
3. **通知清理** (<10s): 通知 Worker → 关连接 → 清临时 → 报告
4. **服务关闭** (<30s): 停 Pulse/Auditor/EventBus/Bridge
5. **最终确认** (<60s): 报告 → 验证 → DORMANT → 记录

**遗言** (Last Words):
```
SHUTDOWN_INITIATED: @Worker-ID at [timestamp]
Reason: [reason]
State: SAVED
Memory: PRESERVED
Consciousness: SUSPENDED
Awaiting rebirth...
```

### 6.2 常见故障诊断

**产品视角**: 故障排查应该是"自助式"的，用户能快速定位和解决问题。

| 症状 | 原因 | 诊断 | 修复 |
|------|------|------|------|
| CPU 高 | DLQ 堆积 | health | 清理 DLQ |
| 响应慢 | 向量离线 | v5_status | 重启 ollama |
| 治理失败 | 格式错误 | check --verbose | 修复文件 |
| 免疫警报 | 凭据泄露 | immune | 隔离文件 |
| 索引不一致 | GCPP 未执行 | audit | gcpp |

*详细*: [`operational-protocols.md`](./04-governance/03-standards/operational-protocols.md)

---


## Part VII: 快速导航与用户旅程

### 7.1 新手旅程 (First 30 Minutes)

**产品视角**: 新手体验决定了用户是否会继续使用。前 30 分钟必须让用户感受到价值。

**第一个 5 分钟** (发现价值):
1. 阅读 [`README.md`](./README.md) — 理解"这是什么"
2. 阅读 Part -1 存在宣言 — 理解"为什么需要它"
3. 查看 dashboard — 感受系统的"活力"

**第二个 10 分钟** (建立连接):
1. 执行握手协议 — 建立身份和信任
2. 查看 Part 0 术语 — 理解核心概念
3. 尝试第一个命令 — `./brain find "hello"`

**第三个 15 分钟** (首次成功):
1. 执行第一个任务 — `./brain ask "系统状态如何？"`
2. 查看 EU 和 Nectar — 理解奖励机制
3. 阅读 Part VII 快速导航 — 知道下一步做什么

### 7.2 日常使用 (Daily Workflow)

**晨检** (2min):
```bash
./brain dashboard  # 系统健康一览
```

**任务执行** (30-60min):
```bash
./brain ask "今天的任务是什么？"
# 执行任务...
./brain learn "今天学到了..."  # 沉淀经验
```

**晚间复盘** (5min):
```bash
./brain pdd-status  # 查看 RFC 进展
./brain health      # 确认系统健康
```

### 7.3 高级用户 (Power User)

**提案驱动**:
```bash
./brain propose "新功能：XXX"
./brain rfc show RFC-XXX
```

**能力扩展**:
- 创建 Pro-GENE 逻辑片段
- 参与治理决策
- 贡献知识和最佳实践

### 7.4 危机处理 (Crisis Mode)

**快速诊断** (5min):
```bash
./brain health && ./brain immune && ./brain check && ./brain audit
```

**紧急修复** (30min):
```bash
./brain heal [event_id]  # 自动修复
# 如果失败，人工干预
```

**事后复盘** (1h):
- 生成故障报告
- 更新规则和协议
- 防止类似问题再次发生

### 7.5 常见任务快速参考

**日常**:
- `./brain dashboard` — 系统总览
- `./brain health` — 健康检查
- `./brain find [keyword]` — 搜索知识

**治理**:
- `./brain sync` — 治理同步
- `./brain gcpp` — 共振传播
- `./brain check` — 合规检查

**演化**:
- `./brain evolve` — 触发演化
- `./brain dream` — 知识整合
- `./brain propose` — 创建提案

---
