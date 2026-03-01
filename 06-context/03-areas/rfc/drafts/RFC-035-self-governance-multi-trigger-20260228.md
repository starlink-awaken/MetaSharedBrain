---
Type: RFC
ID: RFC-035
Title: 自治理基础设施 — 多触发器治理引擎 (Self-Governance Multi-Trigger Engine)
Status: DRAFT
Version: 1.0
Owner: '@Prime'
Author: '@Prime'
Authority: 04-governance/INDEX.md
Created: '2026-02-28'
Updated: '2026-02-28'
Layer: L2
Maturity: 30
Pillars: [04-governance, 08-infrastructure, 10-support]
Depends: [RFC-015, RFC-020, RFC-033]
---

# RFC-035: 自治理基础设施 — 多触发器治理引擎

## 0. 形式化摘要 ≝

```
SelfGovernance : System
内涵 ≝ {Trigger → Scan → Assess → Repair → Learn}
触发集 ≝ {Commit, Pulse, Event, Schedule, Manual}
公理 ≝
    (G1) ∀violation ∈ System: detected(violation) → remediated(violation) ∨ escalated(violation)
    (G2) ∀rule ∈ GovernanceRules: enforced(rule) ≠ depends_on(human_memory)
    (G3) evolves(GovernanceRules) → retroactively_applied(old_files)
前置 ⊣ {RFC-015 (治理完整性), RFC-020 (PDD引擎), RFC-033 (梦境整合)}
状态 🟡 DRAFT — 治理引擎规范草案
```

---

## 1. 问题陈述 (Problem Statement)

### 1.1 当前痛点

本次集中治理修复（2026-02-28）暴露了项目的系统性问题：

| 类别 | 问题 | 发现方式 |
|------|------|----------|
| 规则漂移 | 8个RFC缺少meta-mechanism引用 | 手动运行 governance_check.py |
| 版本不一致 | pyproject.toml 4.0.0 ≠ version.json 5.4.0 | 人工审查 |
| 数据污染 | 174个SQLite DB文件被git跟踪 | 手动检查 |
| AI产物泄漏 | 9个会话临时文件被提交 | 事后发现 |
| 工具冲突 | black + ruff 同时存在 | 人工审查 |
| 提交门控缺失 | pre-commit hook 文档有记录但未安装 | 检查 .git/hooks/ |
| 脚本累积 | 15个 batch-*/temp-* 脚本堆积 | 人工审查 |

**根因三层分析：**

```
L3 认知层: 依赖"人记得" → 规则在人脑，不在系统
L2 工具层: 工具存在但未接入必须执行的通道
L1 架构层: 治理是"事后检查"，不是"事前阻断"
```

### 1.2 已有但未激活的能力

项目中已有多个治理工具，但均孤立运行：

- `auto_repair_engine.py` — 自动修复命名违规（未被调用）
- `GovernanceFeedbackLearner` — 从违规中学习（未接线）
- `governance_check.py --fix` — 自动修复frontmatter（未自动触发）
- `layer_self_heal.py` / `link_self_heal.py` — 自愈脚本（未被调度）

**核心洞察**: 项目有"工具孤岛"问题 — 工具写好但未编排。

---

## 2. 解决方案架构 (Solution Architecture)

### 2.1 多触发器治理引擎

```
                    ┌────────────────────────────────────────┐
                    │    Self-Governance Engine (SGE)        │
                    │                                        │
  ┌──────────┐     │  ┌──────────┐    ┌─────────────────┐  │
  │  Commit  │────►│  │ Trigger  │───►│  Scan & Assess  │  │
  │  Pulse   │────►│  │ Router   │    │                 │  │
  │  Event   │────►│  │          │    │  Level 1: fast  │  │
  │  Schedule│────►│  └──────────┘    │  Level 2: deep  │  │
  │  Manual  │────►│                  │  Level 3: full  │  │
  └──────────┘     │                  └────────┬────────┘  │
                    │                           │            │
                    │                  ┌────────▼────────┐  │
                    │                  │  Auto-Repair    │  │
                    │                  │  + Escalate     │  │
                    │                  └────────┬────────┘  │
                    │                           │            │
                    │                  ┌────────▼────────┐  │
                    │                  │  Feedback Loop  │  │
                    │                  │  (GENE Learning)│  │
                    │                  └─────────────────┘  │
                    └────────────────────────────────────────┘
```

### 2.2 触发器规格

#### 触发器 T1: Commit (已实现 ✅)

```yaml
触发: git commit
速度: 即时 (<5s)
扫描级别: Level 1 (fast)
检查项:
  - ruff lint (staged .py)
  - 文件大小 (>800行 BLOCK, >400行 WARN)
  - governance_check errors > 0 → BLOCK
  - version.json ↔ pyproject.toml 同步
文件: .githooks/pre-commit
状态: ✅ 已安装 (commit afb88be5)
```

#### 触发器 T2: Pulse (待实现 🔲)

```yaml
触发: NeuralPulsarDaemon — 每 N 个 pulse
频率: 每4个脉冲 (约20min, 对齐RFC-033 DreamingSubscriber)
速度: 后台异步 (<30s)
扫描级别: Level 1 (最近修改的文件)
检查项:
  - 最近24h内修改的 .md 文件 frontmatter 合规
  - 新出现的隐藏目录 (如 .omc/ .kiro/) → 追加 .gitignore
  - runtime DB 文件是否被意外git跟踪
实现路径:
  class GovernancePulseSubscriber(HiveSubscriber):
      TOPIC = "pulse.tick"
      SCAN_EVERY_N_PULSES = 4
      def handle(self, event):
          if event.pulse_count % self.SCAN_EVERY_N_PULSES == 0:
              GovernanceScanLevel1(recent_only=True).run()
文件: 08-infrastructure/02-systems/hive/subscribers/governance_pulse_subscriber.py
```

#### 触发器 T3: Event (待实现 🔲)

```yaml
触发: EventBus 特定事件
事件→动作映射:
  RFC_CREATED      → compliance_check(new_rfc_file)        # 立即检查新RFC
  FILE_MODIFIED:*.md → frontmatter_check(modified_file)   # 修改即检查
  GIT_PRE_PUSH     → governance_scan_level2()             # push前深度扫描
  EPOCH_START      → governance_scan_level3()             # 周期全量扫描
  RULE_UPDATED     → retroactive_scan(affected_type)      # 规则更新时扫旧文件
实现路径:
  class GovernanceEventSubscriber(HiveSubscriber):
      TOPICS = ["rfc.created", "file.modified", "git.pre_push", "epoch.start"]
      def handle(self, event):
          dispatch_governance_action(event)
文件: 08-infrastructure/02-systems/hive/subscribers/governance_event_subscriber.py
```

#### 触发器 T4: Schedule (待实现 🔲)

```yaml
触发: CI cron + brain schedule
频率: daily / weekly
动作:
  daily:  governance_scan_level2() → report → DLQ recovery
  weekly: governance_scan_level3() + auto_repair(--fix) + feedback_learn()
CI配置: .github/workflows/governance-scheduled.yml
  on:
    schedule:
      - cron: '0 2 * * *'   # daily 02:00 UTC
brain命令: ./brain gov-scan [--level 1|2|3] [--fix] [--since 24h]
```

#### 触发器 T5: Manual (已存在 ✅)

```yaml
触发: 用户主动调用
命令:
  ./brain check              # Level 1 快速检查
  ./brain check --verbose    # Level 2 详情
  ./brain check --fix        # Level 3 + 自动修复
  make check                 # 等同 ./brain check
状态: ✅ 已存在
```

### 2.3 扫描级别定义

| 级别 | 触发场景 | 范围 | 速度 | 自动修复 |
|------|----------|------|------|----------|
| Level 1 | Commit / Pulse | 最近修改的文件 | <5s | 否 |
| Level 2 | Event / Manual | 指定目录 | <30s | 可选 |
| Level 3 | Schedule / Epoch | 全量832+文件 | <120s | 是 |

### 2.4 自动修复策略

```python
# 可自动修复 (auto-remediable)
AUTO_FIX_RULES = {
    "missing_meta_mechanism": add_meta_mechanism_ref,
    "invalid_status": map_to_valid_status,
    "missing_frontmatter_fields": add_default_fields,
    "kebab_case_naming": rename_to_kebab,  # 非破坏性重命名
}

# 需人工确认
MANUAL_REVIEW_RULES = {
    "oversized_file": "requires splitting decision",
    "duplicate_tool": "requires deprecation decision",
    "stale_rfc": "requires owner decision",
}
```

### 2.5 反馈学习循环

```
违规记录 → GovernanceFeedbackLearner
    → 分析高频违规模式
    → 生成防御性 GENE 包
    → 注入 hive.subscribers (防止再次出现)

示例:
  "meta_mechanism 缺失" x8 → GENE: new_rfc_template自动包含meta-mechanism
  "DB文件被跟踪" x174  → GENE: pre-commit检测新增.db文件
```

---

## 3. 实现计划 (Implementation Plan)

### Phase 1 — 已完成 ✅ (commit afb88be5)

- [x] `.githooks/pre-commit` 4-gate hook
- [x] CI版本同步检查
- [x] CI治理检查
- [x] .gitignore 全面强化
- [x] 15个临时脚本归档
- [x] 7个AI会话产物清理

### Phase 2 — GovernancePulseSubscriber 🔲

**目标**: 每4个pulse自动扫描最近修改文件

```python
# 08-infrastructure/02-systems/hive/subscribers/governance_pulse_subscriber.py
class GovernancePulseSubscriber(HiveSubscriber):
    """每4个脉冲触发一次Level-1治理扫描"""
    TOPIC = "pulse.tick"
    SCAN_EVERY_N_PULSES = 4

    def handle(self, event: HiveEvent) -> None:
        pulse_count = event.data.get("pulse_count", 0)
        if pulse_count % self.SCAN_EVERY_N_PULSES != 0:
            return

        result = GovernanceScanLevel1(
            root=Path("."),
            recent_hours=1,  # 只扫最近1小时修改的文件
        ).run()

        if result.errors:
            self.emit("governance.violation", {
                "level": 1,
                "errors": result.errors,
                "auto_fixed": result.auto_fixed,
            })

        # 检测新隐藏目录
        self._check_untracked_hidden_dirs()
```

### Phase 3 — GovernanceEventSubscriber 🔲

**目标**: RFC创建 / 文件修改 / push事件即时检查

```python
# 08-infrastructure/02-systems/hive/subscribers/governance_event_subscriber.py
EVENT_HANDLERS = {
    "rfc.created": lambda e: compliance_check(e.data["filepath"]),
    "rule.updated": lambda e: retroactive_scan(e.data["rule_type"]),
    "git.pre_push":  lambda e: GovernanceScanLevel2().run(),
}
```

### Phase 4 — Scheduled Governance 🔲

**目标**: 每日cron全量扫描 + 自动修复

文件: `.github/workflows/governance-scheduled.yml`

```yaml
name: Scheduled Governance Scan
on:
  schedule:
    - cron: '0 2 * * *'  # 每天 02:00 UTC
  workflow_dispatch:
    inputs:
      level:
        description: 'Scan level (1/2/3)'
        default: '3'
jobs:
  governance:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: pip install -r requirements.txt
      - run: python 10-support/01-scripts/governance_check.py --fix
      - run: |
          if git diff --quiet; then echo "No auto-fixes needed"; else
            git config user.name "SharedBrain Governance Bot"
            git config user.email "governance@sharedbrain.local"
            git commit -am "chore(auto): governance scheduled scan auto-fix"
            git push
          fi
```

### Phase 5 — Feedback Learning Loop 🔲

**目标**: 接线 GovernanceFeedbackLearner，违规 → GENE学习

```python
# 在 governance_check.py 末尾追加
if violations:
    learner = GovernanceFeedbackLearner(
        audit_db="08-infrastructure/02-systems/governance/l0_audit.db"
    )
    learner.analyze_violations()
    learner.generate_gene_patches()
```

---

## 4. 治理成熟度路线图

```
当前 (v5.4) ──────────────────────────────► 目标 (v6.0)

自治理度: 62%                               自治理度: 90%

T1 Commit     ████████████ 100% ✅
T2 Pulse      ░░░░░░░░░░░░   0% 🔲 Phase 2
T3 Event      ░░░░░░░░░░░░   0% 🔲 Phase 3
T4 Schedule   ░░░░░░░░░░░░   0% 🔲 Phase 4
T5 Manual     ████████████ 100% ✅

自动修复率:   15% ────────────────────► 70%
违规检测时效: 数天 ──────────────────► <1分钟 (Event触发)
规则传播延迟: 手动 ──────────────────► 自动 (Rule.Updated事件)
```

---

## 5. 验收标准 (Acceptance Criteria)

- [ ] GovernancePulseSubscriber 注册成功，每4个pulse触发一次扫描
- [ ] GovernanceEventSubscriber 响应 `rfc.created` 事件并检查新文件
- [ ] 每日cron扫描生成报告到 `09-output/01-reports/governance/`
- [ ] `rule.updated` 事件触发时，自动扫描受影响类型的旧文件
- [ ] GovernanceFeedbackLearner 将高频违规写入GENE包
- [ ] 治理自治理度从62%提升至90%

---

## 6. 依赖分析

```
RFC-035 依赖:
  RFC-015 (治理完整性) ← 规则定义基础
  RFC-020 (PDD引擎)    ← RFC生命周期事件
  RFC-033 (梦境整合)   ← pulse触发对齐

RFC-035 被依赖:
  RFC-030 (CRDT跨终端) ← 跨终端治理一致性需要此RFC先完成
  RFC-031 (全息共识)   ← 治理投票依赖稳定的治理引擎
```

---

## 7. 非目标 (Non-Goals)

- 不替换 `governance_check.py` — 扩展其触发渠道，不重写逻辑
- 不自动修复L0文件 (`02-heaven/`) — L0需要@Prime手动审批
- 不自动合并有争议的治理决策 — 自动修复仅限于机械性规则

---

*Meta-Mechanism: 06-context/30-areas/rfc/sealed/pack--egmp-meta-mechanisms--20260216**
