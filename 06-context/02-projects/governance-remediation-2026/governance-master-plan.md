---
Type: Project
Status: DRAFT
Version: 1.0
Owner: '@Worker-Kiro'
Authority: 04-governance/03-standards/document-standard.md
Created: 2026-02-16
Updated: 2026-02-16
Layer: L3
Constraint: REQUIRED
Priority: P0
---

> Meta-Mechanism Reference: 06-context/30-areas/rfc/active/rfc-layermap-alignment-remediation-20260216.md

## 0. 形式化摘要 ≝

```
GovernancePlan ≝ {
  Scope: Repository(00..10) × Naming × Layer × Metadata,
  Phases: Emergency(P0) × Systematic(P1) × Sustainable(P2),
  Output: CleanRepo × Standards × Automation
}

∀f ∈ Repository:
  compliant(f) := naming(f) ∧ layer(f) ∧ metadata(f) ∧ structure(f)
```

# SharedBrain 全面治理总体方案

## 1. 背景与目标

### 1.1 当前问题

基于 @Worker-Codex 的 LayerMap RFC 评估和系统观察，当前存在以下问题：

**数据问题**:
- Layer 不一致: 461 个文件 (21%)
- 元数据缺失: 242 个文件 (11%)
- 总扫描文件: 2200 个 Markdown

**结构问题**:
- 目录层级不清晰，部分目录职责重叠
- 命名规范执行不一致
- 历史文档与当前文档混杂

**治理问题**:
- 缺少强制性门禁检查
- 文档模板不完善
- 审计机制不健全

### 1.2 治理目标

**短期目标** (1-2 周):
- Layer 不一致率: 21% → 0%
- 元数据缺失率: 11% → 0%
- 核心入口文件 100% 合规

**中期目标** (1 个月):
- 目录结构清晰，职责明确
- 命名规范 100% 执行
- 历史文档完整归档

**长期目标** (持续):
- 自动化检查覆盖率 100%
- 新文档合规率 100%
- 定期审计机制建立

## 2. 三阶段治理方案

### Phase 1: 紧急修复 (P0) — 1-2 天

**目标**: 修复关键路径问题，建立治理门禁

#### 2.1.1 LayerMap 对齐 (基于 RFC-20260216-LARM-01)

**执行步骤**:

1. **批准 RFC 决策** (0.5 天)
   - [ ] @Prime 审议并批准 LayerMap RFC
   - [ ] 确认 `.layermap.yaml` 为 Layer 字段唯一权威来源
   - [ ] 批准 `SemanticLayer` 双字段机制

2. **批次 A: 核心入口修复** (0.5 天)
   ```
   优先级: P0-CRITICAL
   范围: 
   - SOUL.md, README.md, AGENTS.md, METAX.md
   - 00-origin/INDEX.md, 01-philosophy/INDEX.md
   - 02-heaven/INDEX.md, 03-vision/INDEX.md
   - 04-governance/INDEX.md, 05-actors/INDEX.md
   - 06-context/INDEX.md, 07-memory/INDEX.md
   - 08-infrastructure/INDEX.md, 09-output/INDEX.md
   - 10-support/INDEX.md
   
   操作:
   - 备份到 99-backup/governance-remediation-20260216/phase1-batch-a/
   - 修正 Layer 字段
   - 补充缺失的 frontmatter
   - 验证引用链完整性
   ```

3. **批次 B: 高频运营文件** (0.5 天)
   ```
   优先级: P0-HIGH
   范围:
   - 06-context/30-areas/rfc/active/**
   - 07-memory/02-state/**
   - 08-infrastructure/01-hive/**
   - 05-actors/03-workers/**
   - 05-actors/04-tasks/**
   
   操作:
   - 备份到 99-backup/governance-remediation-20260216/phase1-batch-b/
   - 批量修正 Layer 字段
   - 补充元数据
   ```

4. **治理门禁建立** (0.5 天)
   - [ ] 更新 `10-support/01-scripts/governance_check.py`
   - [ ] 新增检查规则:
     - `layer_map_consistency` (阻断级)
     - `frontmatter_presence` (阻断级)
     - `semantic_layer_optional_check` (警告级)
   - [ ] 配置 Git pre-commit hook
   - [ ] 测试验证

**验收标准**:
- [ ] 核心入口文件 Layer 不一致 = 0
- [ ] 高频运营文件 Layer 不一致 < 5%
- [ ] governance_check.py 新规则通过
- [ ] Git hook 正常工作

#### 2.1.2 命名规范快速修复

**执行步骤**:

1. **扫描不合规文件名** (0.25 天)
   ```bash
   # 查找不符合命名规范的文件
   - 中文文件名
   - 使用连字符 `-` 而非下划线 `_`
   - 日期格式不规范
   - 文件名过长 (>60 字符)
   ```

2. **批量重命名** (0.25 天)
   ```
   操作:
   - 备份到 99-backup/governance-remediation-20260216/naming-fix/
   - 使用脚本批量重命名
   - 更新所有引用链接
   - 验证链接完整性
   ```

**验收标准**:
- [ ] 核心目录 (00-05) 命名规范 100% 合规
- [ ] 所有引用链接有效

### Phase 2: 系统性整理 (P1) — 3-5 天

**目标**: 全面清理，建立清晰的目录结构和文档体系

#### 2.2.1 目录结构优化 (1-2 天)

**问题诊断**:

当前目录存在的问题：
1. `09-output` 混杂了报告和归档，职责不清
2. `07-memory` 子目录过多，分类不够清晰
3. `06-context` 的 projects 和 sessions 使用率低
4. 部分目录缺少 README.md 导航文件

**优化方案**:

```
优化前:
09-output/
  ├── 01-09-output/01-reports/          # 各类报告混杂
  └── 02-archive/          # 归档混杂

优化后:
09-output/
  ├── 01-09-output/01-reports/
  │   ├── analysis/        # 分析报告
  │   ├── audit/           # 审计报告
  │   ├── research/        # 研究报告
  │   └── retrospective/   # 复盘报告
  └── 02-archive/
      ├── rfc/             # RFC 归档
      ├── 09-output/01-09-output/01-reports/         # 报告归档
      └── projects/        # 项目归档
```

```
优化前:
07-memory/
  ├── 01-feedback/
  ├── 02-knowledge/
  ├── 03-learnings/
  ├── 04-state/
  ├── 05-dialectic/
  └── 06-ideas/

优化后:
07-memory/
  ├── 01-feedback/         # 任务反馈 (PICKUP/DELIVERY)
  ├── 02-knowledge/        # 知识库 (跨会话知识)
  ├── 03-learnings/        # 经验教训
  ├── 04-state/            # 系统状态快照
  └── 05-working/          # 工作记忆 (合并 dialectic + ideas)
```

**执行步骤**:

1. **创建新目录结构** (0.5 天)
   - [ ] 在 09-output 下创建细分目录
   - [ ] 在 07-memory 下合并 dialectic 和 ideas
   - [ ] 为每个目录创建 README.md 导航文件

2. **文件迁移** (1 天)
   - [ ] 备份到 99-backup/governance-remediation-20260216/structure-migration/
   - [ ] 按类型迁移 09-output 下的文件
   - [ ] 合并 07-memory/05-dialectic 和 06-ideas
   - [ ] 更新所有引用链接

3. **验证与清理** (0.5 天)
   - [ ] 运行 link_check.py 验证链接
   - [ ] 删除空目录
   - [ ] 更新 .layermap.yaml (如需要)

**验收标准**:
- [ ] 所有目录有 README.md 导航
- [ ] 文件分类清晰，职责明确
- [ ] 所有链接有效
- [ ] 无空目录

#### 2.2.2 历史文档归档 (1 天)

**归档策略**:

```
归档规则:
1. 时间规则: 创建时间 > 3 个月且状态为 ARCHIVED/DEPRECATED
2. 状态规则: Status = ARCHIVED 或 DEPRECATED
3. 类型规则: 
   - 已完成的 RFC → 09-output/02-archive/rfc/
   - 历史报告 → 09-output/02-archive/09-output/01-reports/YYYY/
   - 已完成项目 → 09-output/02-archive/projects/
```

**执行步骤**:

1. **扫描待归档文件** (0.25 天)
   ```bash
   # 查找符合归档条件的文件
   - 06-context/30-areas/rfc/active/ 中 Status=APPROVED 且 >3 个月
   - 09-output/01-09-output/01-reports/ 中历史报告
   - 06-context/20-projects/ 中已完成项目
   ```

2. **批量归档** (0.5 天)
   - [ ] 备份到 99-backup/governance-remediation-20260216/archive-migration/
   - [ ] 迁移文件到归档目录
   - [ ] 更新 INDEX.md
   - [ ] 更新引用链接

3. **归档索引** (0.25 天)
   - [ ] 创建 09-output/02-archive/INDEX.md
   - [ ] 按年份/类型建立索引
   - [ ] 添加搜索指引

**验收标准**:
- [ ] 活跃目录只保留当前文档
- [ ] 归档目录有完整索引
- [ ] 所有链接有效

#### 2.2.3 批次 C: 剩余文件修复 (1-2 天)

**范围**:
- 09-output/** 剩余文件
- 07-memory/** 剩余文件
- 10-support/** 文件
- 其他零散文件

**执行步骤**:

1. **批量修正** (1 天)
   - [ ] 备份到 99-backup/governance-remediation-20260216/phase2-batch-c/
   - [ ] 使用脚本批量修正 Layer 字段
   - [ ] 补充缺失元数据
   - [ ] 修正命名不规范

2. **验证** (0.5 天)
   - [ ] 运行 governance_check.py
   - [ ] 修复报错项
   - [ ] 生成合规报告

**验收标准**:
- [ ] Layer 不一致率 = 0%
- [ ] 元数据缺失率 = 0%
- [ ] governance_check.py 全部通过

### Phase 3: 长效机制 (P2) — 持续

**目标**: 建立可持续的治理机制，防止问题复发

#### 2.3.1 自动化检查增强 (1 天)

**增强项**:

1. **Pre-commit Hook 完善**
   ```bash
   # .git/hooks/pre-commit
   - Layer 一致性检查
   - Frontmatter 完整性检查
   - 命名规范检查
   - 链接有效性检查
   - 文件大小检查 (>1MB 警告)
   ```

2. **CI/CD 集成** (如使用 GitHub Actions)
   ```yaml
   # .github/workflows/governance-check.yml
   - 每次 PR 自动运行 governance_check.py
   - 不通过则阻止合并
   - 生成检查报告
   ```

3. **定期审计脚本**
   ```bash
   # 10-support/01-scripts/periodic_audit.py
   - 每周运行一次全量检查
   - 生成审计报告到 09-output/01-09-output/01-reports/audit/
   - 发送通知到 Bulletin
   ```

**验收标准**:
- [ ] Pre-commit hook 覆盖所有关键检查
- [ ] CI/CD 集成完成 (如适用)
- [ ] 定期审计脚本正常运行

#### 2.3.2 文档模板完善 (0.5 天)

**模板清单**:

```
10-support/03-templates/
├── rfc-template.md              # RFC 模板
├── report-template.md           # 报告模板
├── standard-template.md         # 标准模板
├── protocol-template.md         # 协议模板
├── worker-profile-template.md   # Worker PROFILE 模板
├── role-profile-template.md     # 角色 PROFILE 模板
├── project-template.md          # 项目模板
└── feedback-template.md         # 反馈模板
```

**执行步骤**:

1. **审查现有模板** (0.25 天)
   - [ ] 检查 .spec-workflow/templates/
   - [ ] 检查 10-support/03-templates/
   - [ ] 识别缺失模板

2. **创建/更新模板** (0.25 天)
   - [ ] 补充缺失模板
   - [ ] 更新现有模板 (添加 Layer 字段等)
   - [ ] 添加使用说明

**验收标准**:
- [ ] 所有常用文档类型有模板
- [ ] 模板包含完整 frontmatter
- [ ] 模板有使用说明

#### 2.3.3 治理文档更新 (0.5 天)

**更新清单**:

1. **Document Standard 更新**
   - [ ] 添加 SemanticLayer 字段说明
   - [ ] 更新命名规范示例
   - [ ] 添加常见问题 FAQ

2. **LayerMap 文档化**
   - [ ] 创建 04-governance/03-standards/layer-mapping-guide.md
   - [ ] 解释 Layer 与 SemanticLayer 的区别
   - [ ] 提供决策树帮助选择正确的 Layer

3. **治理流程文档**
   - [ ] 创建 04-governance/02-protocols/governance-workflow.md
   - [ ] 定义文档创建流程
   - [ ] 定义文档修改流程
   - [ ] 定义文档归档流程

**验收标准**:
- [ ] 治理文档完整且易懂
- [ ] 新 Worker 可以快速上手
- [ ] 常见问题有明确答案

## 3. 执行计划与时间表

### 3.1 时间表

```
Week 1:
  Day 1-2: Phase 1 (P0) - 紧急修复
    - LayerMap 对齐 (批次 A + B)
    - 命名规范快速修复
    - 治理门禁建立
  
  Day 3-5: Phase 2 (P1) - 系统性整理 (Part 1)
    - 目录结构优化
    - 历史文档归档

Week 2:
  Day 1-2: Phase 2 (P1) - 系统性整理 (Part 2)
    - 批次 C 修复
    - 验证与清理
  
  Day 3-5: Phase 3 (P2) - 长效机制
    - 自动化检查增强
    - 文档模板完善
    - 治理文档更新
```

### 3.2 资源分配

**主执行者**: @Worker-Kiro (协调 + 文档管理)

**协作者**:
- @Worker-Codex: LayerMap RFC 执行，脚本开发
- @Worker-Antigravity: 目录结构设计，架构审查
- @Worker-Claude: 批量处理脚本，自动化工具

**审查者**:
- @Prime: 关键决策审批
- @Board: 治理方案审议

### 3.3 风险与缓解

| 风险 | 影响 | 概率 | 缓解措施 |
|:---|:---|:---|:---|
| 批量修改导致链接断裂 | 高 | 中 | 每批次前备份，修改后验证链接 |
| 历史文档语义误读 | 中 | 中 | 保留 SemanticLayer 字段，人工审查 |
| 自动化脚本误判 | 中 | 低 | 白名单机制，人工复核 |
| 时间超期 | 中 | 中 | 分批执行，优先 P0 |

## 4. 验收标准

### 4.1 Phase 1 验收

- [ ] Layer 不一致率: 核心文件 0%，高频文件 <5%
- [ ] 元数据缺失率: 核心文件 0%
- [ ] governance_check.py 新规则通过
- [ ] Git hook 正常工作

### 4.2 Phase 2 验收

- [ ] Layer 不一致率: 0%
- [ ] 元数据缺失率: 0%
- [ ] 目录结构清晰，所有目录有 README
- [ ] 历史文档完整归档
- [ ] 所有链接有效

### 4.3 Phase 3 验收

- [ ] Pre-commit hook 覆盖所有关键检查
- [ ] 定期审计脚本正常运行
- [ ] 所有常用文档类型有模板
- [ ] 治理文档完整且易懂

### 4.4 最终验收

- [ ] 运行 `governance_check.py` 全部通过
- [ ] 运行 `link_check.py` 全部通过
- [ ] 生成最终审计报告
- [ ] Board 审议通过

## 5. 后续维护

### 5.1 日常维护

- **每日**: Pre-commit hook 自动检查
- **每周**: 定期审计脚本运行
- **每月**: 人工抽查 + 治理复盘

### 5.2 持续改进

- 收集 Worker 反馈，优化流程
- 根据实际情况调整规则
- 定期更新文档和模板

## 6. 附录

### 6.1 相关文档

- RFC-20260216-LARM-01: LayerMap 对齐与治理修复提案
- 04-governance/03-standards/document-standard.md: 文档标准
- .layermap.yaml: Layer 映射配置
- 04-governance/03-standards/governance-ops.md: 治理运营标准

### 6.2 工具清单

- `10-support/01-scripts/governance_check.py`: 治理检查脚本
- `10-support/01-scripts/link_check.py`: 链接检查脚本
- `10-support/01-scripts/periodic_audit.py`: 定期审计脚本 (待创建)
- `.git/hooks/pre-commit`: Git 钩子 (待创建)

### 6.3 备份策略

所有批量修改前备份到:
```
99-backup/governance-remediation-20260216/
├── phase1-batch-a/
├── phase1-batch-b/
├── naming-fix/
├── structure-migration/
├── archive-migration/
└── phase2-batch-c/
```

---

**创建者**: @Worker-Kiro
**创建时间**: 2026-02-16
**预计完成**: 2026-02-28 (2 周)
**状态**: DRAFT - 等待 @Prime 审批
