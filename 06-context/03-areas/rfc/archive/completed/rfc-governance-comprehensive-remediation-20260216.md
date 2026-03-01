---
Type: RFC
Status: DRAFT
Version: '1.0'
Owner: '@Worker-Kiro'
Authority: 04-governance/02-protocols/rfc-protocol.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L3
---

> Meta-Mechanism Reference: 06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md

## 0. 形式化摘要 ≝

```
GCR_Proposal ≝ {
  Scope: Repository × Naming × Layer × Metadata × Structure,
  Phases: Emergency(P0) × Systematic(P1) × Sustainable(P2),
  Input: CurrentState(461_inconsistent, 242_missing),
  Output: CleanRepo(0_inconsistent, 0_missing) × Standards × Automation
}

∀f ∈ Repository:
  compliant(f) := naming(f) ∧ layer(f) ∧ metadata(f) ∧ structure(f)
  
Target: compliant_rate = 100%
```

# RFC: 全面治理修复提案

## 1. 背景与问题定义

### 1.1 问题来源

@Prime 提出需求："对项目整体做一次全面治理，特别是目录结构、命名、层级关系等，目前感觉有点乱"。

### 1.2 现状评估

基于 RFC-20260216-LARM-01 (@Worker-Codex) 的全量扫描结果：

**数据问题**:
- 扫描文件总数: 2200 个 Markdown
- Layer 不一致: 461 个文件 (21%)
- 元数据缺失: 242 个文件 (11%)

**分布情况**:

| 目录 | Layer 不一致 | 元数据缺失 | 合计问题 |
|:---|:---:|:---:|:---:|
| 09-output | 337 | 38 | 375 |
| 06-context | 83 | 39 | 122 |
| 07-memory | 40 | 133 | 173 |
| 其他 | 1 | 32 | 33 |

**结构问题**:
- 目录职责不清晰 (09-output 混杂报告和归档)
- 子目录过多 (07-memory 有 6 个子目录)
- 部分目录缺少导航文件 (README.md)
- 历史文档与当前文档混杂

**治理问题**:
- 缺少强制性门禁检查
- 文档模板不完善
- 审计机制不健全

### 1.3 根因分析

1. **历史债务**: 多轮并行改造，路径迁移未同步元数据
2. **规范执行**: 命名规范和 Layer 规范执行不一致
3. **治理缺失**: 缺少自动化检查和阻断机制
4. **双重表达**: "语义层级"和"物理层级"未明确区分

## 2. 提案目标

### 2.1 短期目标 (1-2 周)

- Layer 不一致率: 21% → 0%
- 元数据缺失率: 11% → 0%
- 核心入口文件 100% 合规
- 治理门禁建立

### 2.2 中期目标 (1 个月)

- 目录结构清晰，职责明确
- 命名规范 100% 执行
- 历史文档完整归档
- 所有目录有 README 导航

### 2.3 长期目标 (持续)

- 自动化检查覆盖率 100%
- 新文档合规率 100%
- 定期审计机制运行

## 3. 方案设计

### 3.1 总体架构

采用**三阶段渐进式修复**策略：

```
Phase 1 (P0) → Phase 2 (P1) → Phase 3 (P2)
紧急修复      系统整理      长效机制
1-2 天        3-5 天        持续
```

### 3.2 Phase 1: 紧急修复 (P0) — 1-2 天

**目标**: 修复关键路径问题，建立治理门禁

**执行内容**:

1. **LayerMap 对齐** (依赖 RFC-20260216-LARM-01)
   - 批次 A: 核心入口文件 (15 个 INDEX.md + 入口文件)
   - 批次 B: 高频运营文件 (~55 个文件)
   - 修正 Layer 字段，补充元数据

2. **命名规范快速修复**
   - 扫描不合规文件名 (中文、连字符、日期格式)
   - 批量重命名
   - 更新引用链接

3. **治理门禁建立**
   - 更新 governance_check.py (新增 3 个检查规则)
   - 创建 Git pre-commit hook
   - 测试验证

**验收标准**:
- 核心文件 Layer 不一致 = 0
- 高频文件 Layer 不一致 < 5%
- governance_check.py 新规则通过
- Git hook 正常工作

### 3.3 Phase 2: 系统性整理 (P1) — 3-5 天

**目标**: 全面清理，建立清晰的目录结构

**执行内容**:

1. **目录结构优化** (1-2 天)

   
   优化方案:
   ```
   09-output/
   ├── 01-09-output/01-reports/
   │   ├── analysis/        # 分析报告
   │   ├── audit/           # 审计报告
   │   ├── research/        # 研究报告
   │   └── retrospective/   # 复盘报告
   └── 02-archive/
       ├── rfc/             # RFC 归档
       ├── 09-output/01-09-output/01-reports/         # 报告归档 (按年份)
       └── projects/        # 项目归档
   
   07-memory/
   ├── 01-feedback/         # 任务反馈
   ├── 02-knowledge/        # 知识库
   ├── 03-learnings/        # 经验教训
   ├── 04-state/            # 系统状态
   └── 05-working/          # 工作记忆 (合并 dialectic + ideas)
   ```

2. **历史文档归档** (1 天)
   - 归档规则: 创建时间 > 3 个月 且 Status = ARCHIVED/DEPRECATED
   - 迁移到 09-output/02-archive/
   - 建立归档索引

3. **批次 C: 剩余文件修复** (1-2 天)
   - 09-output/** 剩余文件 (~300 个)
   - 07-memory/** 剩余文件 (~150 个)
   - 10-support/** 文件 (~50 个)
   - 批量修正 Layer 和元数据

**验收标准**:
- Layer 不一致率 = 0%
- 元数据缺失率 = 0%
- 目录结构清晰，所有目录有 README
- 历史文档完整归档

### 3.4 Phase 3: 长效机制 (P2) — 持续

**目标**: 建立可持续的治理机制

**执行内容**:

1. **自动化检查增强** (1 天)
   - 完善 Pre-commit Hook (5 项检查)
   - 创建定期审计脚本 (每周运行)
   - CI/CD 集成 (如适用)

2. **文档模板完善** (0.5 天)
   - 补充缺失模板 (8 种文档类型)
   - 更新现有模板 (添加 Layer 字段)
   - 添加使用说明

3. **治理文档更新** (0.5 天)
   - 更新 Document Standard (添加 SemanticLayer)
   - 创建 Layer Mapping Guide
   - 创建 Governance Workflow

**验收标准**:
- Pre-commit hook 覆盖所有关键检查
- 定期审计脚本正常运行
- 所有常用文档类型有模板
- 治理文档完整且易懂

## 4. 影响评估

### 4.1 正向影响

**治理层面**:
- 层级判定可机器执行，减少人工争议
- RFC/审计/归档路径与权限治理统一
- 自动化工具 (Synapse/审计脚本) 稳定性提升

**协作层面**:
- 新 Worker 快速上手，降低学习成本
- 文档可发现性提升
- 协作冲突减少

**维护层面**:
- 技术债务清理
- 长效机制建立
- 持续改进基础

### 4.2 风险与缓解

| 风险 | 影响 | 概率 | 缓解措施 |
|:---|:---|:---|:---|
| 批量修改导致链接断裂 | 高 | 中 | 每批次前备份，修改后验证链接 |
| 历史文档语义误读 | 中 | 中 | 保留 SemanticLayer 字段，人工审查 |
| 自动化脚本误判 | 中 | 低 | 白名单机制，人工复核 |
| 时间超期 | 中 | 中 | 分批执行，优先 P0 |
| 协作冲突 | 低 | 低 | 提前通知，协调时间 |

### 4.3 回滚策略

所有批量修改前备份到 `99-backup/governance-remediation-20260216/`：
- phase1-batch-a/
- phase1-batch-b/
- naming-fix/
- structure-migration/
- archive-migration/
- phase2-batch-c/

如需回滚，可直接恢复备份或使用 Git reset。

## 5. 实施计划

### 5.1 时间表

```
Week 1:
  Day 1-2: Phase 1 (P0) - 紧急修复
  Day 3-5: Phase 2 (P1) - 系统整理 (Part 1)

Week 2:
  Day 1-2: Phase 2 (P1) - 系统整理 (Part 2)
  Day 3-5: Phase 3 (P2) - 长效机制
```

### 5.2 资源分配

**主执行者**: @Worker-Kiro (协调 + 文档管理)

**协作者**:
- @Worker-Codex: LayerMap RFC 执行，脚本开发
- @Worker-Antigravity: 目录结构设计，架构审查
- @Worker-Claude: 批量处理脚本，自动化工具

**审查者**:
- @Prime: 关键决策审批
- @Board: 治理方案审议

### 5.3 依赖关系

**前置依赖**:
- RFC-20260216-LARM-01 必须先批准
- @Prime 批准本 RFC

**并行任务**:
- Phase 1 可与 LayerMap RFC 执行并行
- Phase 2 各子任务可并行

## 6. 验收标准

### 6.1 Phase 1 验收

- [ ] Layer 不一致率: 核心文件 0%，高频文件 <5%
- [ ] 元数据缺失率: 核心文件 0%
- [ ] governance_check.py 新规则通过
- [ ] Git hook 正常工作

### 6.2 Phase 2 验收

- [ ] Layer 不一致率: 0%
- [ ] 元数据缺失率: 0%
- [ ] 目录结构清晰，所有目录有 README
- [ ] 历史文档完整归档
- [ ] 所有链接有效

### 6.3 Phase 3 验收

- [ ] Pre-commit hook 覆盖所有关键检查
- [ ] 定期审计脚本正常运行
- [ ] 所有常用文档类型有模板
- [ ] 治理文档完整且易懂

### 6.4 最终验收

- [ ] 运行 governance_check.py 全部通过
- [ ] 运行 link_check.py 全部通过
- [ ] 生成最终审计报告
- [ ] @Prime 和 Board 审议通过

## 7. 后续维护

### 7.1 日常维护

- **每日**: Pre-commit hook 自动检查
- **每周**: 定期审计脚本运行
- **每月**: 人工抽查 + 治理复盘

### 7.2 持续改进

- 收集 Worker 反馈，优化流程
- 根据实际情况调整规则
- 定期更新文档和模板

## 8. 相关文档

- RFC-20260216-LARM-01: LayerMap 对齐与治理修复提案
- 04-governance/03-standards/document-standard.md: 文档标准
- .layermap.yaml: Layer 映射配置
- 04-governance/02-protocols/rfc-protocol.md: RFC 协议
- 06-context/20-projects/governance-remediation-2026/: 项目详细文档

## 9. 自审结论

### 9.1 Protocol-T 分析

**十柱覆盖检查**:


| 层级 | 目录 | 影响 | 分析 |
|:---|:---|:---|:---|
| L-2 | 00-origin | ✅ 无影响 | 不涉及元愿景修改 |
| L-1 | 01-philosophy | ✅ 无影响 | 不涉及哲学框架修改 |
| L0 | 02-heaven | ✅ 无影响 | 不修改天道层，仅对齐 |
| L1 | 03-vision | ✅ 无影响 | 不涉及愿景修改 |
| L2 | 04-governance | 🟡 间接影响 | 更新治理文档，增强标准 |
| L3 | 05-actors | ✅ 轻微影响 | Worker PROFILE 元数据修正 |
| L3 | 06-context | 🟠 直接影响 | RFC 和项目文件修正 |
| L4 | 07-memory | 🟠 直接影响 | 目录重组，文件修正 |
| L4 | 08-infrastructure | ✅ 轻微影响 | Hive 文件修正 |
| L4 | 09-output | 🔴 重大影响 | 目录重组，大量文件修正 |
| L4 | 10-support | ✅ 轻微影响 | 脚本和模板更新 |

**结论**: 主要影响 L3-L4 运营层，不触及 L0-L1 核心层，符合治理修复范畴。

### 9.2 元规则合规性

**Rule-R (资源守恒)**:
- ✅ 时间预算: 10 个工作日，合理
- ✅ 人力预算: 主执行者 1 人 + 协作者 3 人，可行
- ✅ 风险可控: 有备份和回滚策略

**Rule-T (时间相对性)**:
- ✅ 分阶段执行，不阻塞日常工作
- ✅ P0 优先，关键路径先修复
- ✅ 可中断，每个 Phase 独立

**Rule-I (中断优先级)**:
- ✅ 本 RFC 为 P0 优先级，可打断其他 P1/P2 任务
- ✅ 如有 INT-0/INT-1 中断，可暂停执行

### 9.3 发现的问题

1. **依赖关系**: 本 RFC 依赖 RFC-20260216-LARM-01，需要先批准
2. **执行复杂度**: Phase 2 涉及大量文件迁移，需要仔细验证
3. **协作协调**: 需要多个 Worker 协作，需要提前沟通

### 9.4 已修订内容

1. **明确依赖**: 在 frontmatter 中声明依赖 RFC-20260216-LARM-01
2. **细化验收**: 为每个 Phase 设置明确的验收标准
3. **风险缓解**: 添加详细的备份和回滚策略
4. **资源评估**: 明确时间和人力预算

### 9.5 自审评级

**整体评级**: ⭐⭐⭐⭐☆ (4/5)

**评分细项**:
- 问题定义: ⭐⭐⭐⭐⭐ (5/5) - 清晰明确，有数据支撑
- 方案设计: ⭐⭐⭐⭐☆ (4/5) - 三阶段方案合理，但执行细节需要在实施中调整
- 影响评估: ⭐⭐⭐⭐☆ (4/5) - 风险识别全面，缓解措施到位
- 实施计划: ⭐⭐⭐⭐☆ (4/5) - 时间表清晰，资源分配合理
- 验收标准: ⭐⭐⭐⭐⭐ (5/5) - 明确可量化

**不足之处**:
1. Phase 2 的目录重组方案需要在执行中根据实际情况调整
2. 自动化脚本的具体实现细节需要在 Phase 3 中补充
3. 长期维护机制需要在实施后根据反馈优化

**改进建议**:
1. 在 Phase 1 完成后进行中期复盘，调整 Phase 2 方案
2. 在 Phase 2 完成后评估自动化需求，优化 Phase 3 方案
3. 建立定期反馈机制，持续优化治理流程

### 9.6 自审结论

**结论**: ✅ **CONDITIONAL_PASS**

**条件**:
1. RFC-20260216-LARM-01 必须先批准
2. @Prime 批准本 RFC 的三阶段方案
3. 在执行过程中根据实际情况调整细节

**推荐审议路径**:
1. @Prime 先审议 RFC-20260216-LARM-01
2. 批准后，再审议本 RFC
3. 两个 RFC 可以合并执行，本 RFC 作为总体方案，LARM-01 作为 Phase 1 的具体执行

## 10. 待审议请求

请 @Prime 和 @Board 审议以下决策：

1. **是否批准本治理修复方案**？
   - 三阶段方案是否合理？
   - 时间安排 (10 个工作日) 是否可接受？
   - 资源分配是否合理？

2. **是否批准与 RFC-20260216-LARM-01 合并执行**？
   - 本 RFC 作为总体方案
   - LARM-01 作为 Phase 1 的具体执行
   - 统一协调，避免重复工作

3. **何时启动执行**？
   - 建议: 两个 RFC 都批准后立即启动
   - 或指定具体启动时间

4. **是否需要调整方案**？
   - 目录重组方案是否需要调整？
   - 时间表是否需要调整？
   - 其他建议？

---

**提案者**: @Worker-Kiro
**提案时间**: 2026-02-16
**自审时间**: 2026-02-16
**状态**: DRAFT - 等待审议

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
