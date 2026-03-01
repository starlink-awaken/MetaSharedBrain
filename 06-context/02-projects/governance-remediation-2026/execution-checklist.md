---
Type: Project
Status: DRAFT
Version: 1.0
Owner: '@Worker-Kiro'
Authority: 06-context/INDEX.md
Created: 2026-02-16
Updated: '2026-02-16'
Layer: L3
Constraint: REQUIRED
---
## 0. 形式化摘要 ≝

```
Execution checklist ≝ { ... }
```



# 治理修复执行检查清单

## Phase 1: 紧急修复 (P0) - Day 1-2

### Day 1 上午: RFC 批准与准备

- [ ] **@Prime 审议 LayerMap RFC**
  - 文件: `06-context/30-areas/rfc/active/rfc-layermap-alignment-remediation-20260216.md`
  - 决策点 1: 批准 `.layermap.yaml` 为 Layer 字段唯一权威来源
  - 决策点 2: 批准 `SemanticLayer` 双字段机制
  - 决策点 3: 批准分批修复策略

- [ ] **创建备份目录**
  ```bash
  mkdir -p 99-backup/governance-remediation-20260216/{phase1-batch-a,phase1-batch-b,naming-fix,structure-migration,archive-migration,phase2-batch-c}
  ```

- [ ] **准备工具脚本**
  - 检查 `10-support/01-scripts/governance_check.py` 可用
  - 检查 `10-support/01-scripts/link_check.py` 可用
  - 准备批量修改脚本

### Day 1 下午: 批次 A - 核心入口修复

- [ ] **备份核心文件**
  ```bash
  # 备份所有 INDEX.md 和入口文件
  cp SOUL.md README.md AGENTS.md METAX.md 99-backup/governance-remediation-20260216/phase1-batch-a/
  find . -name "INDEX.md" -path "*/0[0-9]-*" -exec cp --parents {} 99-backup/governance-remediation-20260216/phase1-batch-a/ \;
  ```

- [ ] **修复文件清单** (15 个核心文件)
  - [ ] SOUL.md
  - [ ] README.md  
  - [ ] AGENTS.md
  - [ ] METAX.md
  - [ ] 00-origin/INDEX.md
  - [ ] 01-philosophy/INDEX.md
  - [ ] 02-heaven/INDEX.md
  - [ ] 03-vision/INDEX.md
  - [ ] 04-governance/INDEX.md
  - [ ] 05-actors/INDEX.md
  - [ ] 06-context/INDEX.md
  - [ ] 07-memory/INDEX.md
  - [ ] 08-infrastructure/INDEX.md
  - [ ] 09-output/INDEX.md
  - [ ] 10-support/INDEX.md

- [ ] **验证修复**
  ```bash
  python3 10-support/01-scripts/governance_check.py --files <修改的文件列表>
  ```

### Day 2 上午: 批次 B - 高频运营文件

- [ ] **备份高频文件**
  ```bash
  cp -r 06-context/30-areas/rfc/active 99-backup/governance-remediation-20260216/phase1-batch-b/
  cp -r 07-memory/02-state 99-backup/governance-remediation-20260216/phase1-batch-b/
  cp -r 08-infrastructure/01-hive 99-backup/governance-remediation-20260216/phase1-batch-b/
  cp -r 05-actors/03-workers 99-backup/governance-remediation-20260216/phase1-batch-b/
  cp -r 05-actors/04-tasks 99-backup/governance-remediation-20260216/phase1-batch-b/
  ```

- [ ] **批量修复目录**
  - [ ] 06-context/30-areas/rfc/active/** (约 20 个文件)
  - [ ] 07-memory/02-state/** (约 5 个文件)
  - [ ] 08-infrastructure/01-hive/** (约 10 个文件)
  - [ ] 05-actors/03-workers/** (约 17 个文件)
  - [ ] 05-actors/04-tasks/** (约 3 个文件)

- [ ] **验证修复**
  ```bash
  python3 10-support/01-scripts/governance_check.py --dir 06-context/30-areas/rfc/active
  python3 10-support/01-scripts/governance_check.py --dir 07-memory/02-state
  # ... 其他目录
  ```

### Day 2 下午: 治理门禁建立

- [ ] **更新 governance_check.py**
  - [ ] 添加 `layer_map_consistency` 检查
  - [ ] 添加 `frontmatter_presence` 检查
  - [ ] 添加 `semantic_layer_optional_check` 检查
  - [ ] 测试新规则

- [ ] **创建 Git pre-commit hook**
  ```bash
  # 创建 .git/hooks/pre-commit
  # 添加 governance_check.py 调用
  chmod +x .git/hooks/pre-commit
  ```

- [ ] **测试 hook**
  ```bash
  # 尝试提交一个不合规文件，验证被阻止
  ```

- [ ] **命名规范快速修复**
  - [ ] 扫描不合规文件名
  - [ ] 批量重命名
  - [ ] 更新引用链接

### Day 2 结束: Phase 1 验收

- [ ] **运行全量检查**
  ```bash
  python3 10-support/01-scripts/governance_check.py --all
  ```

- [ ] **生成 Phase 1 报告**
  - Layer 不一致率: 核心文件 ___%, 高频文件 ___%
  - 元数据缺失率: 核心文件 ___%
  - 命名规范合规率: ___%

- [ ] **向 @Prime 汇报 Phase 1 完成情况**

---

## Phase 2: 系统性整理 (P1) - Day 3-7

### Day 3: 目录结构优化

- [ ] **创建新目录结构**
  ```bash
  # 09-output 细分
  mkdir -p 09-output/01-09-output/01-reports/{analysis,audit,research,retrospective}
  mkdir -p 09-output/02-archive/{rfc,reports,projects}
  
  # 07-memory 合并
  mkdir -p 07-memory/05-working
  ```

- [ ] **创建 README.md 导航**
  - [ ] 09-output/01-09-output/01-reports/README.md
  - [ ] 09-output/01-09-output/01-reports/analysis/README.md
  - [ ] 09-output/01-09-output/01-reports/audit/README.md
  - [ ] 09-output/01-09-output/01-reports/research/README.md
  - [ ] 09-output/01-09-output/01-reports/retrospective/README.md
  - [ ] 09-output/02-archive/README.md
  - [ ] 07-memory/05-working/README.md

- [ ] **备份待迁移目录**
  ```bash
  cp -r 09-output 99-backup/governance-remediation-20260216/structure-migration/
  cp -r 07-memory 99-backup/governance-remediation-20260216/structure-migration/
  ```

### Day 4: 文件迁移

- [ ] **迁移 09-output 文件**
  - [ ] 分类现有报告到细分目录
  - [ ] 更新报告内的引用链接
  - [ ] 验证链接有效性

- [ ] **合并 07-memory 目录**
  - [ ] 迁移 05-dialectic/** 到 05-working/
  - [ ] 迁移 06-ideas/** 到 05-working/
  - [ ] 删除空目录
  - [ ] 更新引用链接

- [ ] **验证迁移**
  ```bash
  python3 10-support/01-scripts/link_check.py --all
  ```

### Day 5: 历史文档归档

- [ ] **扫描待归档文件**
  ```bash
  # 查找 Status=APPROVED 且 >3 个月的 RFC
  # 查找历史报告
  # 查找已完成项目
  ```

- [ ] **备份待归档文件**
  ```bash
  cp -r <待归档文件> 99-backup/governance-remediation-20260216/archive-migration/
  ```

- [ ] **批量归档**
  - [ ] 迁移 RFC 到 09-output/02-archive/rfc/
  - [ ] 迁移报告到 09-output/02-archive/09-output/01-reports/YYYY/
  - [ ] 迁移项目到 09-output/02-archive/projects/
  - [ ] 更新 INDEX.md

- [ ] **创建归档索引**
  - [ ] 09-output/02-archive/INDEX.md
  - [ ] 按年份/类型建立索引

### Day 6-7: 批次 C 修复

- [ ] **备份剩余文件**
  ```bash
  cp -r 09-output 99-backup/governance-remediation-20260216/phase2-batch-c/
  cp -r 07-memory 99-backup/governance-remediation-20260216/phase2-batch-c/
  cp -r 10-support 99-backup/governance-remediation-20260216/phase2-batch-c/
  ```

- [ ] **批量修正**
  - [ ] 09-output/** 剩余文件 (约 300 个)
  - [ ] 07-memory/** 剩余文件 (约 150 个)
  - [ ] 10-support/** 文件 (约 50 个)
  - [ ] 其他零散文件

- [ ] **验证修正**
  ```bash
  python3 10-support/01-scripts/governance_check.py --all
  ```

- [ ] **生成 Phase 2 报告**
  - Layer 不一致率: ___%
  - 元数据缺失率: ___%
  - 目录结构优化: 完成/未完成
  - 历史文档归档: ___ 个文件

---

## Phase 3: 长效机制 (P2) - Day 8-10

### Day 8: 自动化检查增强

- [ ] **完善 Pre-commit Hook**
  ```bash
  # 添加所有关键检查
  - Layer 一致性
  - Frontmatter 完整性
  - 命名规范
  - 链接有效性
  - 文件大小
  ```

- [ ] **创建定期审计脚本**
  ```bash
  # 10-support/01-scripts/periodic_audit.py
  - 每周运行一次全量检查
  - 生成审计报告
  - 发送通知到 Bulletin
  ```

- [ ] **测试自动化**
  ```bash
  # 测试 pre-commit hook
  # 测试 periodic_audit.py
  ```

### Day 9: 文档模板完善

- [ ] **审查现有模板**
  - [ ] .spec-workflow/templates/
  - [ ] 10-support/03-templates/

- [ ] **创建/更新模板**
  - [ ] rfc-template.md
  - [ ] report-template.md
  - [ ] standard-template.md
  - [ ] protocol-template.md
  - [ ] worker-profile-template.md
  - [ ] role-profile-template.md
  - [ ] project-template.md
  - [ ] feedback-template.md

- [ ] **添加使用说明**
  - [ ] 10-support/03-templates/README.md

### Day 10: 治理文档更新

- [ ] **更新 Document Standard**
  - [ ] 添加 SemanticLayer 字段说明
  - [ ] 更新命名规范示例
  - [ ] 添加常见问题 FAQ

- [ ] **创建 Layer Mapping Guide**
  - [ ] 04-governance/03-standards/layer-mapping-guide.md
  - [ ] 解释 Layer 与 SemanticLayer
  - [ ] 提供决策树

- [ ] **创建 Governance Workflow**
  - [ ] 04-governance/02-protocols/governance-workflow.md
  - [ ] 文档创建流程
  - [ ] 文档修改流程
  - [ ] 文档归档流程

---

## 最终验收

- [ ] **运行全量检查**
  ```bash
  python3 10-support/01-scripts/governance_check.py --all
  python3 10-support/01-scripts/link_check.py --all
  ```

- [ ] **生成最终审计报告**
  - 文件: `09-output/01-09-output/01-reports/audit/governance-remediation-final-audit-20260216.md`
  - 内容:
    - Layer 不一致率: ___%
    - 元数据缺失率: ___%
    - 命名规范合规率: ___%
    - 链接有效率: ___%
    - 目录结构: 优化完成
    - 历史文档: 归档完成
    - 自动化: 建立完成
    - 模板: 完善完成
    - 文档: 更新完成

- [ ] **Board 审议**
  - 提交最终报告给 @Prime 和 Board
  - 等待审议通过

- [ ] **发布公告**
  - 在 Bulletin 发布治理修复完成公告
  - 通知所有 Worker

---

## 回滚计划

如果出现严重问题需要回滚：

```bash
# Phase 1 回滚
cp -r 99-backup/governance-remediation-20260216/phase1-batch-a/* .
cp -r 99-backup/governance-remediation-20260216/phase1-batch-b/* .

# Phase 2 回滚
cp -r 99-backup/governance-remediation-20260216/structure-migration/* .
cp -r 99-backup/governance-remediation-20260216/archive-migration/* .
cp -r 99-backup/governance-remediation-20260216/phase2-batch-c/* .

# 恢复 Git
git reset --hard <commit-before-remediation>
```

---

**执行者**: @Worker-Kiro + 协作团队
**预计时间**: 10 个工作日
**当前状态**: 等待 @Prime 批准启动
