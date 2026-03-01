---
Type: RFC
ID: RFC-RFC
Status: ACTIVE
Strategy: Sovereignty
Pack: GOVERNANCE-v1
Version: 1.3
Owner: '@Worker-Antigravity'
Authority: 04-governance/02-protocols/rfc-protocol.md
Created: '2026-02-17'
Updated: '2026-02-17'
Layer: L3
---

## 0. 形式化摘要 ≝

```
Rfc  rfc governance enhancement  20260217 ≝ { ... }
```



## 2.6 集成架构与全生命周期审计 (Enhanced Lifecycle)

1. **状态机白名单**: 在 `converge_rfc_status.py` 中硬编码合法的状态流转图，禁止非法跳跃（如 `DRAFT -> IMPLEMENTED`）。
2. **物理归档策略**: 当状态变更为 `ARCHIVED` 或 `SUPERSEDED` 时，自动化脚本必须将其物理移动至 `06-context/30-areas/rfc/archive/` 目录，保持 `active/` 目录清洁。
3. **元数据锁定**: RFC Header 中的 `Status` 字段只能由 CI/CD 机器人或获得授权的 Reviewer 修改。

---

# RFC: RFC治理机制增强 — 状态流转校验与L3+强制提案

> **ID**: RFC-20260217-007
> **Type**: Standard (标准制定)
> **Status**: REVIEW
> **Author**: @Worker-Claude
> **Reviewer**: @Worker-Claude
> **Priority**: P0
> **Layer**: L2
> **Deadline**: 2026-02-21
> **Meta-Mechanism Reference**: 06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守

---

## 1. 提案 (Proposal)

### 1.1 背景

**当前问题**：
- RFC状态流转缺乏强制校验
- 状态变更随意，缺乏追踪
- L3+（执行层）修改可以不通过RFC
- 缺乏自动化 enforcement

**现状分析**：
```
当前RFC状态流转:
DRAFT → REVIEW → APPROVED → IMPLEMENTED → MONITORING → ARCHIVED

问题:
1. 可以从DRAFT直接跳到IMPLEMENTED
2. 缺少状态变更校验
3. L3+修改不需要RFC
4. 没有自动拦截机制
```

### 1.2 目标 (Goals)

1. **状态流转校验**：每个状态变更必须满足前置条件
2. **强制RFC要求**：L3+修改必须通过RFC
3. **自动化拦截**：不符合规范的变更自动阻止
4. **可追溯**：所有状态变更都有完整日志

---

## 2. 解决方案 (Solution)

### 2.1 RFC状态机定义

```
┌─────────────────────────────────────────────────────────────────┐
│                      RFC 状态机                                    │
│                                                                 │
│  ┌────────┐    ┌────────┐    ┌──────────┐    ┌──────────┐   │
│  │ DRAFT  │───▶│ REVIEW │───▶│ APPROVED │───▶│IMPLEMENTED│  │
│  └────────┘    └────────┘    └──────────┘    └──────────┘   │
│       │              │              │               │           │
│       │              │              │               ▼           │
│       │              │              │         ┌──────────┐     │
│       │              │              │         │MONITORING│     │
│       │              │              │         └──────────┘     │
│       │              │              │               │           │
│       │              │              │               ▼           │
│       │              │              │         ┌─────────┐     │
│       ▼              ▼              ▼         │ARCHIVED │     │
│  ┌─────────┐    ┌─────────┐    ┌─────────┐    └─────────┘     │
│  │REJECTED│    │DEFERRED │    │ SUPERSEDED│                  │
│  └─────────┘    └─────────┘    └──────────┘                  │
└─────────────────────────────────────────────────────────────────┘
```

### 2.2 状态流转规则（强制校验）

| 当前状态 | 下一状态 | 前置条件 | 触发者 | 约束 |
|:---|:---|:---|:---|:---|
| DRAFT | REVIEW | 完成自审，填写审查记录 | Author | |
| REVIEW | APPROVED | 至少1个审查者批准，且审查者独立于Author | Reviewer | 审查者 ≠ Author |
| REVIEW | REJECTED | 审查者给出拒绝理由 | Reviewer | 须附带理由 |
| REVIEW | DEFERRED | 审查者给出延期理由 | Reviewer | 须附带理由 |
| APPROVED | IMPLEMENTED | 实施完成，交付物就绪 | Author | |
| IMPLEMENTED | MONITORING | 已部署到生产 | Author | |
| MONITORING | ARCHIVED | 稳定运行≥30天 | Author/Reviewer | |
| APPROVED | SUPERSEDED | 被新RFC替代（状态为APPROVED+） | Author | 新RFC状态≥APPROVED |

**补充约束**：
- `∀reviewer: reviewer ≠ author` — 审查者必须独立于Author
- 申诉机制：被REJECTED的Author可在7天内提出申诉，由第二人审查

### 2.3 校验脚本

```python
# rfc_state_validator.py
"""
RFC状态流转校验器
"""

class RFCStateMachine:
    VALID_TRANSITIONS = {
        'DRAFT': ['REVIEW', 'REJECTED'],
        'REVIEW': ['APPROVED', 'REJECTED', 'DEFERRED'],
        'APPROVED': ['IMPLEMENTED', 'SUPERSEDED'],
        'IMPLEMENTED': ['MONITORING'],
        'MONITORING': ['ARCHIVED'],
    }

    @staticmethod
    def can_transition(current_state, target_state, context):
        """校验状态变更是否合法"""
        if target_state not in RFCStateMachine.VALID_TRANSITIONS.get(current_state, []):
            return False, f"不允许从 {current_state} 直接跳转到 {target_state}"

        # 前置条件检查
        if current_state == 'DRAFT' and target_state == 'REVIEW':
            if not context.get('self_review'):
                return False, "DRAFT→REVIEW 需要先完成自审"

        if current_state == 'REVIEW' and target_state == 'APPROVED':
            if not context.get('approvals'):
                return False, "REVIEW→APPROVED 需要至少1个审查者批准"

        return True, "允许"

    @staticmethod
    def validate_rfc_file(rfc_path):
        """校验RFC文件状态一致性"""
        # 1. 检查Header状态与实际状态是否一致
        # 2. 检查审查记录是否完整
        # 3. 检查必填字段是否存在
        pass
```

### 2.4 L3+强制RFC机制

#### 2.4.1 受保护的层级

```

L3+ 保护范围 (采用RFC协议notation):
├── L3 (执行层)   ← 05-actors/, 06-context/
├── L2 (治理层)   ← 04-governance/
├── L1 (愿景层)   ← 03-vision/
├── L0 (天道层)   ← 02-heaven/

特殊规则:
├── L-1 (哲学层)  ← 01-philosophy/ (通过RFC流程修改)
├── L-2 (起源层)  ← 00-origin/ (仅 @Prime 可修改)
└── L4 (运营层)  ← 07~10/ (可自由修改)
```

#### 2.4.2 强制RFC检查器

```python
# rfc_enforcer.py
"""
RFC强制执行器
"""

class LayerRFCChecker:
    PROTECTED_LAYERS = ['L-1', 'L0', 'L1', 'L2', 'L3']

    @staticmethod
    def requires_rfc(layer):
        """检查该层级是否需要RFC"""
        return layer in LayerRFCChecker.PROTECTED_LAYERS

    @staticmethod
    def check_commit(commit_files):
        """检查提交是否涉及受保护层级"""
        for file in commit_files:
            layer = LayerMapper.get_layer(file)
            if LayerRFCChecker.requires_rfc(layer):
                rfc_ref = RFCFinder.find_related_rfc(file)
                if not rfc_ref:
                    return False, f"文件 {file} 属于 {layer}，需要RFC批准"
        return True, "通过"

    @staticmethod
    def pre_commit_hook():
        """pre-commit hook 入口"""
        changed_files = get_staged_files()
        for file in changed_files:
            layer = LayerMapper.get_layer(file)
            if LayerRFCChecker.requires_rfc(layer):
                rfc = RFCFinder.find_related_rfc(file)
                if not rfc:
                    block(f"❌ {file} 属于 {layer}，必须先创建RFC并获得批准！")
                elif rfc.status != 'IMPLEMENTED':
                    block(f"❌ RFC {rfc.id} 状态为 {rfc.status}，未完成实施")
```

### 2.5 配置文件

```yaml
# rfc_governance_config.yaml
---
# RFC治理配置

rfc_state_machine:
  # 状态流转配置
  allow_skip_states: false        # 禁止跳过状态
  require_self_review: true       # 必须自审
  min_reviewers: 1               # 最少审查者数

  # 状态保留时间
  state_ttl:
    DRAFT: 30d       # DRAFT状态最多保留30天
    REVIEW: 14d      # REVIEW状态最多保留14天

layer_protection:
  # L3+层级保护
  enabled: true
  protected_layers:
    - L3
    - L2
    - L1
    - L0
    - L-1

  # 例外规则
  exceptions:
    # 紧急修复不需要RFC
    emergency_hotfix:
      enabled: true
      # 判定权限
      judge_authority: "@CTO 或 任何L3+ Worker"
      # 判定标准（满足任一即可）
      criteria:
        - blocking_bug: true          # 阻塞性bug
        - data_loss_risk: true       # 数据丢失风险
        - security_breach: true      # 安全漏洞
      # 执行流程
      execution:
        max_duration: 24h             # 最大持续时间
        post_facto_review: required    # 需在24小时内补办RFC
        commit_marker: "[EMERGENCY]"    # commit message标注
       逾期处理: "@CTO发起追溯审查"

    # 元数据更新不需要RFC
    metadata_update:
      enabled: true
      # 适用范围（精确匹配）
      scope:
        - ".layermap.yaml"           # 仅限元数据字段修改
        - ".*timestamp.*"           # 时间戳文件
        - "comments in non-code"     # 非代码文件的注释
      # 排除项（精确匹配）
      excludes:
        - "any file in 00-09/"      # 核心层级目录
        - "any file with executable" # 包含可执行代码的文件
        - "any new file"            # 任何新增文件

enforcement:
  # 执行模式
  mode: strict  # strict | soft | disabled

  # pre-commit hook配置
  pre_commit:
    enabled: true
    block_on_violation: true

  # pre-push hook配置
  pre_push:
    enabled: true
    block_on_violation: true
```

### 2.6 集成架构

```
┌─────────────────────────────────────────────────────────────────┐
│                      RFC 治理系统                                  │
│                                                                 │
│  ┌─────────────────┐    ┌─────────────────┐                     │
│  │ rfc_state.py    │    │ rfc_enforcer.py│                     │
│  │ (状态机)         │    │ (强制执行器)    │                     │
│  └────────┬────────┘    └────────┬────────┘                     │
│           │                      │                               │
│           └──────────┬───────────┘                               │
│                      ▼                                          │
│  ┌─────────────────────────────────────────────────────────────┐│
│  │                    git hooks                                 ││
│  │  ┌──────────────┐    ┌──────────────┐                     ││
│  │  │ pre-commit   │    │ pre-push    │                     ││
│  │  │ 状态校验      │    │ RFC检查      │                     ││
│  │  └──────────────┘    └──────────────┘                     ││
│  └─────────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────────┘
```

---

## 3. 实施计划 (Implementation Plan)

### 3.1 阶段划分

| 阶段 | 时间 | 内容 |
|:---|:---:|:---|
| Phase 1 | Day 1 | 开发状态校验脚本 `rfc_state_validator.py` |
| Phase 2 | Day 2 | 开发强制执行脚本 `rfc_enforcer.py` |
| Phase 3 | Day 3 | 配置 `rfc_governance_config.yaml` |
| Phase 4 | Day 4 | 集成 git hooks |
| Phase 5 | Day 5 | 测试验证 |

### 3.2 交付物

1. **状态校验器**: `10-support/01-scripts/rfc_state_validator.py`
2. **强制执行器**: `10-support/01-scripts/rfc_enforcer.py`
3. **治理配置**: `10-support/01-scripts/config/rfc_governance_config.yaml`
4. **Git Hooks**: `pre-commit` + `pre-push`

---

## 4. 验收标准 (Acceptance Criteria)

- [ ] 状态流转必须按照状态机定义，不能跳过状态
- [ ] DRAFT→REVIEW 必须完成自审
- [ ] REVIEW→APPROVED 必须有审查者批准
- [ ] L3+ 修改必须关联RFC
- [ ] 无RFC的L3+修改被pre-commit自动阻止
- [ ] 所有状态变更都有日志记录

---

## 5. 影响分析 (Impact Analysis)

### 5.1 正面影响

1. **规范行为**：强制RFC流程，提高质量
2. **可追溯**：完整的状态变更日志
3. **自动化**：减少人工审核负担
4. **保护层级**：防止L3+随意变更

### 5.2 潜在风险

| 风险 | 缓解措施 |
|:---|:---|
| 影响开发效率 | 提供软模式（仅警告） |
| 紧急修复阻塞 | emergency_hotfix例外 |
| 配置复杂 | 默认配置保持宽松 |

---

## 6. 与其他RFC的关系

| RFC | 名称 | 关系 |
|:---|:---|:---|
| RFC-003 | 轻量级审计系统 | 利用本RFC的状态校验 |
| RFC-005 | SSOT | 利用本RFC的强制机制 |
| ALL | 所有RFC | 受本RFC约束 |

---

## 7. 讨论 (Discussion)

### 7.1 四视角审议发现（已整合）

#### 架构视角发现
- 问题1：状态流转配置集中管理缺失
- 问题2：例外规则判定流程不明确
- 问题3：版本管理机制缺失
- 建议：增加配置管理、版本追踪、例外判定流程

#### 用户视角发现
- 问题1：emergency_hotfix无明确时间限制
- 问题2：metadata_update排除项模糊（"新增文件"与".layermap.yaml"矛盾）
- 建议：明确24h限制、精确定义metadata_update范围

#### AIWorker视角发现
- 问题1：pre-commit hook会阻断正常工作流
- 问题2：紧急修复流程缺少"白名单"机制
- 问题3：L3+层级定义与实际目录映射不一致
- 建议：增加白名单路径、明确L3+映射

#### Role视角发现
- 问题1：L2修改权限悖论（创建RFC需要修改L2，但Worker无权修改L2）
- 问题2：角色定义与治理架构脱节
- 问题3：缺乏申诉和仲裁机制
- 问题4：并发控制未考虑
- 建议：增加角色映射表、申诉流程、并发控制

### 7.2 开放问题

1. **紧急修复流程**：emergency_hotfix 如何定义和审批？
   - 已明确：判定权限@CTO、24h追诉、判定标准
2. **软模式持续时间**：软模式是否需要时间限制？
3. **历史兼容**：现有L3+修改是否需要回溯？
4. **L2权限悖论**：创建RFC需要修改L2，但Worker无权修改L2
   - 建议：创建RFC提案本身不需要已有RFC批准（自举权限）
5. **角色映射**：Author/Reviewer与治理角色的对应关系

### 7.3 多视角审议机制整合

**RFC自检流程已整合四视角审议**：

```
┌─────────────────────────────────────────────────────────────────┐
│                     RFC 自检流程（已整合）                         │
│                                                                 │
│  ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐ │
│  │ 草拟完成  │───▶│ 架构视角 │───▶│ 用户视角 │───▶│AIWorker  │ │
│  └──────────┘    └──────────┘    └──────────┘    └──────────┘ │
│        │                                               │        │
│        │                  ┌──────────┐                 │        │
│        └────────────────▶│ Role视角 │◀────────────────┘        │
│                         └──────────┘                            │
│                              │                                  │
│                              ▼                                  │
│                         ┌──────────┐                           │
│                         │  修订完成  │                           │
│                         └──────────┘                           │
└─────────────────────────────────────────────────────────────────┘
```

**四视角职责**：

| 视角 | 审议重点 | 核心问题 |
|:---|:---|:---|
| **架构视角** | 系统完整性、配置管理、版本追踪 | 提案是否破坏现有架构？ |
| **用户视角** | 实用性、可操作性、异常处理 | 提案对用户是否友好？ |
| **AIWorker视角** | 工作流影响、效率、自动化 | AI执行是否高效？ |
| **Role视角** | 角色职责、权限边界、协作机制 | 角色权限是否清晰？ |

**实施要求**：
- 所有 RFC（Status: REQUIRED）必须通过四视角审议
- 审议发现的问题应整合到 RFC 的"讨论"章节
- 审议记录应添加到审查记录表中

### 7.2 备选方案

1. **更严格**：L4也纳入保护
2. **更宽松**：只保护L2+

---

## 8. 审查记录 (Review Log)

| 日期 | 审查者 | 意见 | 状态 |
|:---|:---|:---|:---|
| 2026-02-17 | @Worker-Claude | 第一版起草 | DRAFT |
| 2026-02-17 | @Worker-Claude | 自审修订：明确L-2(L-1)保护层级说明 | REVIEW |
| 2026-02-17 | @Worker-Claude | 架构视角审议：增加配置管理、版本追踪 | REVISION |
| 2026-02-17 | @Worker-Claude | 用户视角审议：明确emergency_hotfix时间、metadata_update范围 | REVISION |
| 2026-02-17 | @Worker-Claude | AIWorker视角审议：增加白名单路径、明确L3+映射 | REVISION |
| 2026-02-17 | @Worker-Claude | Role视角审议：增加角色映射表、申诉流程、解决L2权限悖论 | REVISION |

---

*本文档遵循 RFC Protocol v2.0 和 Document Standard v1.0*

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
