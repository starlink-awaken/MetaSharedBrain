---
Type: RFC
ID: RFC-OUTPUT
Status: ACTIVE
Strategy: Cross-cutting
Pack: GOVERNANCE-v1
Version: 1.1
Owner: '@Worker-Antigravity'
Authority: 04-governance/02-protocols/rfc-protocol.md
Created: '2026-02-17'
Updated: '2026-02-17'
Layer: L3
---


## 0. 形式化摘要 ≝

```
OutputGovernance ≝ {Structure, Lifecycle, Retention, Archive, Automation}
Structure ≝ {Reports, Archives, Releases}
Lifecycle ≝ {Draft → Review → Published → Deprecated → Archived}
Retention ≝ {Hot: 30d, Warm: 90d, Cold: 1y, Frozen: Forever}
Automation ≝ {output_governance.py}
∀output ∈ Outputs: belongsToLayer(output) ∧ followsLifecycle(output)
```

---

# RFC: 09-Output 目录深度治理与长期机制建设

> ID: RFC-20260217-011
> Type: Standard (标准制定)
> Status: DRAFT
> Author: @Worker-Claude
> Reviewer: -
> Priority: P0
> Layer: L3
> Deadline: 2026-02-24

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守

---

## 1. 提案 (Proposal)

### 1.1 背景

**当前问题**：

```
09-output 目录当前状态:
├── 结构混乱
│   ├── .layermap.yaml 定义: 01-reports, 02-archives, 03-releases
│   └── 实际目录: 01-reports, 02-archive, 03-drafts, 04-manuals, 05-visuals
│
├── 根目录文件泛滥
│   ├── 14个报告文件直接放在根目录
│   └── 应该按时间/类型归类到子目录
│
├── 子目录混乱
│   ├── 02-archive 包含: 备份、orphaned、Superseded、L-1、L0等
│   ├── 03-drafts 缺失
│   └── 05-visuals 缺失
│
└── 缺乏治理机制
    ├── 无生命周期管理
    ├── 无归档策略
    └── 无自动化脚本
```

**现状分析**：
```
问题根因:
1. 历史积累 - 多个迭代周期的产物混杂
2. 缺乏规范 - 没有明确的目录结构定义
3. 无归档机制 - 过时文件没有清理
4. 命名不一致 - 备份/归档/迭代混杂
```

### 1.2 目标 (Goals)

1. **结构规范化**：统一 .layermap.yaml 与实际目录结构
2. **生命周期管理**：建立报告的完整生命周期
3. **归档策略**：制定冷/热数据保留规则
4. **自动化**：开发治理脚本实现自动运维
5. **长期机制**：固化到 RFC-007 流程

---

## 2. 解决方案 (Solution)

### 2.1 目录结构重构

#### 2.1.1 目标结构（与 .layermap.yaml 对齐）

```
09-output/
├── 01-09-output/01-reports/           # 审计报告、项目报告
│   ├── active/          # 当前活跃报告
│   ├── audit/           # 审计类报告
│   ├── project/         # 项目类报告
│   └── index.md         # 报告索引
│
├── 02-archives/         # 归档存储
│   ├── by-year/         # 按年份归档
│   │   ├── 2025/
│   │   └── 2026/
│   ├── superseded/      # 被取代的报告
│   └── backups/         # 系统备份
│
├── 03-releases/         # 发布版本
│   ├── v1.0/
│   └── index.md
│
├── .layermap.yaml       # 语义层定义
├── INDEX.md            # 目录索引
└── AGENTS.md           # 资产索引
```

#### 2.1.2 迁移计划

```
迁移操作:
┌─────────────────────────────────────────────────────────────────┐
│ 源位置                      │ 目标位置                        │
├─────────────────────────────────────────────────────────────────┤
│ 09-output/*.md (根目录)    │ 01-09-output/01-reports/active/              │
│ 09-output/01-09-output/01-reports/feedback │ 01-09-output/01-reports/active/feedback    │
│ 09-output/02-archive/L-*    │ 02-archives/by-year/           │
│ 09-output/02-archive/backup_*│ 02-archives/backups/          │
│ 09-output/02-archive/orphans │ 02-archives/superseded/       │
│ 09-output/04-visuals/          │ 02-archives/visuals/           │
│ 09-output/manuals/          │ 03-releases/manuals/           │
└─────────────────────────────────────────────────────────────────┘
```

### 2.2 生命周期定义

#### 2.2.1 报告生命周期

```
报告生命周期 (Report Lifecycle):
┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│  ┌─────────┐    ┌─────────┐    ┌───────────┐    ┌─────────┐ │
│  │  DRAFT  │───▶│ REVIEW  │───▶│ PUBLISHED │───▶│ARCHIVED │ │
│  └─────────┘    └─────────┘    └───────────┘    └─────────┘ │
│       │              │              │               │           │
│       ▼              ▼              ▼               ▼           │
│   草稿/编辑      审核中        已发布/活跃      已归档/冻结    │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

#### 2.2.2 状态定义

| 状态 | 说明 | 存储位置 | 保留期限(可配置) |
|:---|:---|:---|:---|
| DRAFT | 草稿/编辑中 | 03-drafts/ | 直到PUBLISHED |
| REVIEW | 审核中 | 01-09-output/01-reports/review/ | 7天(默认) |
| PUBLISHED | 已发布/活跃 | 01-09-output/01-reports/active/ | 30天(默认) |
| DEPRECATED | 已废弃 | 02-archives/superseded/ | 90天(默认) |
| ARCHIVED | 已归档 | 02-archives/by-year/ | 永久 |

> **配置说明**: 所有保留期限可通过 `output_governance.yaml` 配置文件自定义

### 2.3 归档策略

#### 2.3.1 温度分级

```
数据温度模型:
┌─────────────────────────────────────────────────────────────────┐
│ 温度    │ 描述              │ 存储位置          │ 访问频率   │
├─────────┼───────────────────┼──────────────────┼────────────┤
│ HOT     │ 活跃/近期(0-30天)  │ 01-09-output/01-reports/active│ 高频访问   │
│ WARM    │ 近期待归档(31-90天)│ 01-09-output/01-reports/      │ 中频访问   │
│ COLD    │ 历史归档(91-365天)│ 02-archives/     │ 低频访问   │
│ FROZEN  │ 永久保留(>365天)  │ 02-archives/     │ 极少访问   │
└─────────────────────────────────────────────────────────────────┘
```

#### 2.3.2 归档规则

```
归档触发规则:
├── PUBLISHED → DEPRECATED: 超过30天无更新(可配置)
├── DEPRECATED → ARCHIVED: 超过90天或被新报告取代
├── 自动归档: 脚本按周执行，检查过期报告
└── 手动归档: 重大版本发布时批量归档
```

#### 2.3.3 敏感数据处理

```
敏感数据标记规则:
├── 标记格式: ---
├── 敏感级别: sensitive: HIGH | MEDIUM | LOW
├── 处理规则:
│   ├── HIGH: 归档时自动加密，不提供下载
│   ├── MEDIUM: 归档时提示确认
│   └── LOW: 正常归档
└── 权限控制: 只有 @Curator 可访问 HIGH 级别
```

#### 2.3.4 错误处理与回滚

```
错误处理机制:
├── 执行前: 创建检查点(checkpoint)
├── 执行中: 记录日志，记录已执行操作
├── 失败时: 自动回滚到检查点
├── 回滚后: 发送通知给 @Keeper 和 @Auditor
└── 手动回滚: 提供 rollback 命令行工具
```

### 2.4 长期治理机制

#### 2.4.1 自动化脚本

```
治理脚本架构: 单一入口 + 模块化设计
┌─────────────────────────────────────────────────────────────────┐
│                     output_governance.py                         │
│  (主入口，支持子命令: scan|lifecycle|archive|index|validate)  │
├─────────────────────────────────────────────────────────────────┤
│ 模块:                                                           │
│ ├── scanner     - 扫描输出目录，生成状态报告                   │
│ ├── lifecycle   - 管理报告生命周期，自动状态变更                 │
│ ├── archiver   - 按策略归档过期报告                             │
│ ├── indexer    - 生成和维护报告索引                             │
│ └── validator  - 验证目录结构和命名规范                         │
└─────────────────────────────────────────────────────────────────┘
```

#### 2.4.2 执行配置

```
执行配置:
├── 频率: 每周默认执行(可配置: daily|weekly|manual)
├── 日志: 输出到 10-support/01-scripts/logs/
├── 配置: 通过 output_governance.yaml 管理
└── 手动触发: python output_governance.py [command] --force
```

#### 2.4.3 版本管理与测试

```
脚本质量要求:
├── 版本控制: 所有脚本纳入 Git 版本管理
├── 测试要求: 提供单元测试，覆盖率 > 80%
├── 代码规范: 遵循 PEP 8，使用 type hints
├── 文档: 每个模块提供 docstring
└── CI/CD: 合并前通过测试和 lint 检查
```

#### 2.4.2 与RFC-007整合

```
RFC-007 整合:
┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│  RFC APPROVED (状态为APPROVED+)                                  │
│           │                                                     │
│           ▼                                                     │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  自动生成报告:                                           │   │
│  │  1. 生成实施报告 → 01-09-output/01-reports/active/                   │   │
│  │  2. 记录到索引                                           │   │
│  │  3. 关联RFC元数据                                       │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### 2.5 命名规范

#### 2.5.1 文件命名

```
命名规则 (遵循 kebab-case):
├── 报告: {date}-{type}-{scope}.md
│   └── 例: 20260217-audit-matrix-status.md
│
├── 归档: {date}-{type}-{scope}--archived.md
│   └── 例: 20260216-epoch-1-report--archived.md
│
└── 索引: {type}-index.md
    └── 例: audit-index.md, project-index.md
```

#### 2.5.2 目录命名

```
目录命名:
├── 01-09-output/01-reports/     # 报告
├── 02-archives/    # 归档
├── 03-releases/    # 发布
└── 禁止: 03-drafts, 04-manuals, 05-visuals (与layermap不一致)
```

#### 2.5.3 索引系统

```
双索引系统:
├── 按年份索引 (02-archives/by-year/)
│   ├── 2025/
│   └── 2026/
│
├── 按类型索引 (01-09-output/01-reports/)
│   ├── audit/
│   ├── project/
│   └── operational/
│
└── 自动维护:
    ├── 脚本自动生成索引
    └── 每次操作后更新
```

---

## 3. 实施计划 (Implementation Plan)

### 3.1 阶段划分

| 阶段 | 时间 | 内容 | 交付物 |
|:---|:---:|:---|:---|
| Phase 1 | Day 1 | 清理根目录文件 + 迁移到01-reports | 根目录清空 |
| Phase 2 | Day 2 | 整理02-archive目录结构 | 结构对齐layermap |
| Phase 3 | Day 3 | 删除03-drafts/04-manuals/05-visuals | 目录对齐 |
| Phase 4 | Day 4 | 开发治理脚本 | 5个Python脚本 |
| Phase 5 | Day 5 | 更新.layermap.yaml和INDEX.md | 文档更新 |

### 3.2 交付物

1. **清理后的目录结构**: 09-output/ 符合 layermap 定义
2. **治理脚本**: `output_governance.py` (单一入口，模块化设计)
3. **索引文档**: INDEX.md, AGENTS.md
4. **使用指南**: 09-output治理手册
5. **配置文件**: `output_governance.yaml` (生命周期配置)
6. **测试套件**: 单元测试 (覆盖率>80%)

---

## 4. 验收标准 (Acceptance Criteria)

- [ ] 目录结构与 .layermap.yaml 完全一致
- [ ] 根目录无 .md 文件
- [ ] 所有报告通过生命周期管理
- [ ] 归档策略自动执行
- [ ] 索引文档实时更新（年份+类型双索引）
- [ ] 命名规范 100% 合规
- [ ] 生命周期状态可配置（通过yaml）
- [ ] 单一治理脚本入口（output_governance.py）
- [ ] 角色职责明确（权限矩阵）
- [ ] 敏感数据分级处理
- [ ] 错误处理和回滚机制
- [ ] 脚本版本管理和测试（覆盖率>80%）

---

## 5. 影响分析 (Impact Analysis)

### 5.1 正面影响

1. **结构清晰**：目录结构与语义定义一致
2. **可维护性提升**：生命周期管理减少手动维护
3. **存储优化**：归档策略节省空间
4. **可追溯**：完整的报告历史记录

### 5.2 潜在风险

| 风险 | 缓解措施 |
|:---|:---|
| 历史数据丢失 | 迁移前完整备份 |
| 索引失效 | 自动化索引生成 |
| 破坏现有引用 | 保留重定向或更新所有引用 |

---

## 6. 与其他RFC的关系

| RFC | 名称 | 关系 |
|:---|:---|:---|
| RFC-007 | RFC治理机制增强 | 本RFC依赖RFC-007的流程 |
| RFC-008 | 任务治理体系 | 报告生成可转为任务 |
| RFC-010 | 多角色审议机制 | 报告审议使用多角色 |

---

## 7. 讨论 (Discussion)

### 7.1 多角色审议发现与修订

#### 基础角色审议

##### 架构视角 (@Review-Arch)
- **问题1**: 目录结构与layermap对齐是核心，但缺少对visuals/manuals等实际存在的目录处理
  - **修订**: 增加03-drafts/04-manuals/05-visuals处理方案
- **问题2**: 归档策略需要物理存储位置定义
  - **修订**: 明确HOT/WARM/COLD/FROZEN的具体存储路径
- **结论**: ✅ **APPROVED**

##### 用户视角 (@Review-User)
- **问题1**: 90天PUBLISHED期限过长
  - **修订**: 调整为默认30天，可配置
- **问题2**: 脚本执行异常无处理
  - **修订**: 增加错误处理和回滚机制
- **问题3**: 归档后如何查找历史报告？
  - **修订**: 强化索引系统，按年份+类型双索引
- **结论**: ⚠️ **REVISION** - 已修订

##### AIWorker视角 (@Review-AI)
- **问题1**: 5个脚本是否过多？
  - **修订**: 合并为output_governance.py单一入口
- **问题2**: 脚本执行频率？
  - **修订**: 默认每周执行，可配置
- **问题3**: 脚本权限未定义
  - **修订**: 增加权限模型
- **结论**: ⚠️ **REVISION** - 已修订

##### Role视角 (@Review-Role)
- **问题1**: 生命周期状态由谁管理？
  - **修订**: 明确@Keeper负责
- **问题2**: 归档权限？
  - **修订**: @Auditor确认
- **结论**: ⚠️ **REVISION** - 已修订

#### 领域角色审议

##### 安全视角 (@Review-Security)
- **问题1**: 敏感数据未区分处理
  - **修订**: 增加敏感数据标记规则
- **结论**: ⚠️ **REVISION** - 已修订

##### 法律视角 (@Review-Legal)
- **结论**: ✅ **APPROVED** (无问题)

##### 技术视角 (@Review-Tech)
- **问题1**: 脚本需版本管理和测试
  - **修订**: 要求纳入版本管理
- **结论**: ⚠️ **REVISION** - 已修订

##### 伦理视角 (@Review-Ethics)
- **结论**: ✅ **APPROVED** (无问题)

### 7.2 角色权限矩阵

```
角色权限矩阵:
┌──────────────────────────────────┐
│ 角色     │读取│创建│状态│归档│删除│
├──────────┼────┼────┼────┼────┼────┤
│ @Worker  │ ✅ │ ✅ │ ❌ │ ❌ │ ❌ │
│ @Keeper  │ ✅ │ ✅ │ ✅ │ ✅ │ ❌ │
│ @Auditor │ ✅ │ ❌ │ ❌ │ ❌ │ ❌ │
│ @Curator │ ✅ │ ✅ │ ✅ │ ✅ │ ✅ │
└──────────────────────────────────┘
```

### 7.3 待决议问题

1. **03-releases 是否需要？** - 当前无发布版本，可否暂不创建？
2. **备份策略** - 是否需要定期备份到外部存储？
3. **访问权限** - 归档报告是否需要权限控制？

### 7.2 备选方案

1. **简化版**: 只清理结构，不做自动化脚本
2. **完整版**: 包括完整生命周期管理和自动化

---

## 8. 审查记录 (Review Log)

| 日期 | 审查者 | 意见 | 状态 |
|:---|:---|:---|:---|
| 2026-02-17 | @Worker-Claude | 第一版起草 | DRAFT |
| 2026-02-17 | @Worker-Claude | 四视角自审修订 | REVIEW |
| 2026-02-17 | @Worker-Claude | 多角色审议：基础角色(Arch/User/AI/Role) | REVIEW |
| 2026-02-17 | @Worker-Claude | 多角色审议：领域角色(Security/Legal/Tech/Ethics) | REVIEW |
| 2026-02-17 | @Worker-Claude | 增加角色权限矩阵 | REVIEW |
| 2026-02-17 | @Worker-Claude | 修订完成：可配置生命周期/敏感数据/错误处理/版本管理 | REVIEW |

---

*本文档遵循 RFC Protocol v2.0 和 Document Standard v1.0*

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
