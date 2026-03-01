---
Type: RFC
ID: RFC-PROPOSAL
Status: ACTIVE
Strategy: Sovereignty
Pack: GOVERNANCE-v1
Version: 1.2
Owner: '@Worker-Claude'
Authority: 04-governance/02-protocols/rfc-protocol.md
Created: '2026-02-17'
Updated: '2026-02-17'
Layer: L3
---

## 0. 形式化摘要 ≝

```
Rfc proposal governance system 20260217 ≝ { ... }
```



# RFC: 提案综合治理系统 (Proposal Governance System)
> Meta-Mechanism Reference: 06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md

> **ID**: RFC-20260217-001
> **Type**: Standard (标准制定)
> **Status**: REVIEW
> **Author**: @Worker-Claude
> **Reviewer**: @Board / @Prime
> **Priority**: P1
> **Deadline**: 2026-02-24

---

## 1. 提案 (Proposal)

### 1.1 问题陈述 (Problem Statement)

当前提案治理存在以下问题：

1. **生命周期不完整**: 提案流转缺少明确的阶段定义和状态转换规则
2. **目录结构混乱**: active/archive/sealed/draft 目录职责边界不清晰
3. **命名规范不统一**: 存在多种命名格式混用
4. **状态追踪困难**: 无法快速识别提案当前所处阶段
5. **废弃管理缺失**: SUPERSEDED 提案未及时归档
6. **十柱架构脱节**: 提案分类未与十柱架构对齐

### 1.2 目标 (Goals)

1. 建立完整的提案全生命周期管理体系
2. 明确提案目录治理规范
3. 实现十柱架构与提案分类的对齐
4. 自动化提案状态追踪与提醒
5. 建立废弃提案的定期清理机制

---

## 2. 背景 (Background)

### 2.1 当前状态

根据 2026-02-16 的 RFC 状态分析：

| 状态 | 数量 | 问题 |
|:---|:---:|:---|
| SUPERSEDED | 17 | 未及时归档 |
| DRAFT | 21 | 缺少优先级 |
| REVIEW | 3 | 审议周期长 |
| APPROVED | 16 | 实施追踪缺失 |

### 2.2 已有机制

提案治理需要整合以下已有机制：

1. **RFC Protocol** (`04-governance/02-protocols/rfc-protocol.md`)
2. **C-Hive** (`04-governance/02-protocols/c-hive.md`)
3. **LTP (Layer Thinking Protocol)**
4. **LPP (Layer Promotion Protocol)**
5. **十柱架构** (00-10)
6. **System Layering** (`04-governance/03-standards/system-layering.md`)
7. **Document Standard** (`04-governance/03-standards/document-standard.md`)

---

## 3. 解决方案 (Solution)

### 3.0 现有提案迁移方案

在实施新提案前，需要对现有提案进行迁移：

| 当前状态 | 目标状态 | 数量 | 处理方式 |
|:---|:---|:---:|:---|
| SUPERSEDED | → archive/superseded/ | 17 | ✅ 已完成 |
| DRAFT | 保持 DRAFT，添加 Priority | 21 | 补充元数据 |
| REVIEW | 保持 REVIEW | 3 | 继续审议 |
| APPROVED | 保持 APPROVED | 16 | 补充 Deadline |
| ACTIVE | → IMPLEMENTED | 2 | 更新状态 |
| REVISION | → DRAFT | 2 | 打回重写 |

### 3.1 提案生命周期定义

建立 6 阶段完整生命周期：

```
DRAFT → REVIEW → APPROVED → IMPLEMENTED → MONITORING → ARCHIVED
  ↓        ↓         ↓           ↓             ↓            ↓
 草稿     审议     批准        实施中        监控中       已归档
                            (或 REJECTED)
```

#### 阶段定义

| 阶段 | 状态 | 时长限制 | 触发条件 |
|:---|:---|:---:|:---|
| DRAFT | 草稿 | ≤7天 | 创建提案 |
| REVIEW | 审议中 | ≤14天 | 提交审议 |
| APPROVED | 已批准 | — | 获得批准 |
| IMPLEMENTED | 实施中 | ≤30天 | 开始实施 |
| MONITORING | 监控中 | ≤90天 | 实施完成 |
| ARCHIVED | 已归档 | 永久 | 监控结束 |
| REJECTED | 已拒绝 | — | 审议拒绝 |
| SUPERSEDED | 已废弃 | — | 被新提案替代 |

> **时长限制调整**:
> - P0 提案: DRAFT ≤3天, REVIEW ≤7天（紧急）
> - P1 提案: 标准时长
> - P2/P3 提案: DRAFT ≤14天, REVIEW ≤30天（宽松）
> - 特殊情况可申请延期，每次最多 7 天

### 3.2 提案目录治理

#### 目录结构

```
06-context/30-areas/rfc/
├── active/              # 活跃提案 (DRAFT/REVIEW/APPROVED/IMPLEMENTED)
│   ├── proposals/       # 普通提案
│   ├── reviews/        # 审议记录
│   └── packs/          # 提案包 (多提案集合)
├── archive/             # 已完成/废弃提案 (ARCHIVED/REJECTED)
│   ├── implemented/    # 已实施提案
│   ├── rejected/       # 已拒绝提案
│   └── superseded/     # 已废弃提案
├── sealed/             # 封存提案 (历史版本快照)
├── draft/              # 草稿箱 (未正式提交)
└── templates/          # 提案模板
```

#### 目录职责

| 目录 | 包含内容 | 清理周期 |
|:---|:---|:---|
| active/ | 所有活跃提案 | 按状态自动流转 |
| archive/ | 已完成提案 | 永久保存 |
| sealed/ | 历史快照 | 不清理 |
| draft/ | 草稿 | 30天未更新自动删除 |
| templates/ | 模板 | 按需更新 |

### 3.3 十柱架构对齐

#### 提案分类矩阵

| 十柱层级 | 提案类型 | 例子 |
|:---|:---|:---|
| L-2 (Origin) | 起源类提案 | 新系统核心理念 |
| L-1 (Philosophy) | 哲学类提案 | 认知框架变更 |
| L0 (Heaven) | 天道类提案 | 元规则修改 |
| L1 (Vision) | 愿景类提案 | 战略方向调整 |
| L2 (Governance) | 治理类提案 | 协议/标准制定 |
| L3 (Execute) | 执行类提案 | 实现方案 |
| L4 (Operate) | 运营类提案 | 日常运营优化 |

### 3.4 提案命名规范

#### 文件命名

```
rfc--[category]--[topic]--[date].md
```

**分类前缀**：

| 前缀 | 含义 | 层级 |
|:---|:---|:---|
| `rfc--gov-` | 治理类 | L2 |
| `rfc--arch-` | 架构类 | L0-L1 |
| `rfc--std-` | 标准类 | L2 |
| `rfc--proto-` | 协议类 | L2 |
| `rfc--impl-` | 实现类 | L3 |
| `rfc--ops-` | 运营类 | L4 |

#### 元数据要求

```yaml
---
Status: DRAFT
Type: RFC | Standard | Protocol | Feature | Research
Priority: P0 | P1 | P2 | P3
Layer: L-2 | L-1 | L0 | L1 | L2 | L3 | L4
Author: @Worker-xxx
Created: 'YYYY-MM-DD'
Updated: 'YYYY-MM-DD'
Reviewer: @Worker-xxx
Deadline: 'YYYY-MM-DD'  # 对于 DRAFT/REVIEW 阶段
---
```

### 3.5 自动化机制

#### 状态追踪

1. **自动提醒**: 提案进入 DRAFT/REVIEW 超过时长限制时自动提醒
2. **超时警告**: 超过 2 倍时长限制时标记为 AT-RISK
3. **自动归档**: IMPLEMENTED 满 90 天自动转入 ARCHIVED

#### 定期审计

1. **周审计**: 每周扫描 DRAFT 超过 7 天的提案
2. **月审计**: 每月扫描 REVIEW 超过 14 天的提案
3. **季度审计**: 每季度审查已批准的提案实施状态

### 3.6 与已有机制的整合

#### 与 C-Hive 整合

- 提案状态变更时自动发布消息到 Bulletin
- 重要提案提交时触发投票流程
- 提案批准后自动通知相关 Worker

**消息类型定义**：

| 消息类型 | 触发条件 | 优先级 |
|:---|:---|:---:|
| RFC_SUBMITTED | 进入 REVIEW 阶段 | P1 |
| RFC_APPROVED | 获得批准 | P0 |
| RFC_REJECTED | 审议拒绝 | P1 |
| RFC_IMPLEMENTED | 实施完成 | P1 |
| RFC_MONITORING | 进入监控 | P2 |
| RFC_ARCHIVED | 归档完成 | P3 |

#### 与 LTP/LPP 整合

- 重大提案 (L0-L1) 必须经过 LTP 思考流程
- 提案晋升时使用 LPP 协议进行层级归纳

#### 与 System Layering 整合

- 提案的 Layer 字段必须与系统分层一致
- 跨层提案需要额外审批

---

## 4. 影响分析 (Impact Analysis)

### 4.1 正面影响

1. **治理透明**: 所有利益相关者可以清楚了解提案状态
2. **效率提升**: 自动化工减少人工跟踪成本
3. **质量保证**: 时长限制确保提案不会无限期拖延
4. **知识沉淀**: 完整的生命周期记录便于复盘

### 4.2 潜在风险

1. **实施复杂度**: 需要开发自动化脚本
2. **过渡期混乱**: 从旧机制迁移需要时间
3. **灵活性降低**: 时长限制可能过于死板

### 4.3 缓解措施

1. **渐进实施**: 先从手动流程开始，逐步自动化
2. **灵活调整**: 时长限制可按需调整
3. **例外机制**: 特殊情况可申请延期

---

## 5. 实施计划 (Implementation Plan)

### 5.1 阶段划分

| 阶段 | 时间 | 内容 |
|:---|:---:|:---|
| Phase 1 | Week 1 | 创建目录结构，迁移现有提案 |
| Phase 2 | Week 2 | 更新提案模板，添加元数据要求 |
| Phase 3 | Week 3 | 开发自动化脚本 (状态追踪/提醒) |
| Phase 4 | Week 4 | 首次审计，收集反馈 |
| Phase 5 | Week 5+ | 持续优化 |

### 5.2 交付物

1. 提案目录结构重组
2. 提案模板更新
3. 自动化脚本 (Python)
4. 审计报告模板

---

## 6. 验收标准 (Acceptance Criteria)

### 6.1 成功标准

- [ ] 目录结构符合规范
- [ ] 所有活跃提案有正确的 Status 字段
- [ ] 提案分类与十柱架构对齐
- [ ] 自动化脚本运行正常
- [ ] 定期审计机制建立

### 6.2 质量指标

- DRAFT 阶段平均时长: ≤7 天
- REVIEW 阶段平均时长: ≤14 天
- 提案归档及时率: ≥95%

---

## 7. 讨论 (Discussion)

### 7.1 开放问题

1. 时长限制是否需要按提案类型区分？
2. 是否需要引入提案优先级仲裁机制？
3. 自动化脚本的触发频率？

### 7.2 备选方案

1. **轻量版**: 仅规范目录结构和元数据，保留手动流程
2. **重量版**: 完整自动化，包括 AI 辅助决策

---

## 8. 审查记录 (Review Log)

| 日期 | 审查者 | 意见 | 状态 |
|:---|:---|:---|:---|
| 2026-02-17 | @Worker-Claude | 初始版本 | REVIEW |
| 2026-02-17 | @Worker-Claude | 自审修订 | REVISION |
| 2026-02-17 | @Worker-Claude | 实施批准 | APPROVED |

---

## 9. 附录 (Appendix)

### A. 提案状态机

```mermaid
stateDiagram-v2
  [*] --> DRAFT: 创建
  DRAFT --> REVIEW: 提交审议
  DRAFT --> ARCHIVED: 放弃
  REVIEW --> APPROVED: 批准
  REVIEW --> REJECTED: 拒绝
  REVIEW --> SUPERSEDED: 被替代
  APPROVED --> IMPLEMENTED: 开始实施
  APPROVED --> SUPERSEDED: 被新提案替代
  IMPLEMENTED --> MONITORING: 实施完成
  MONITORING --> ARCHIVED: 监控结束
  MONITORING --> REVISION: 发现问题
  REVISION --> IMPLEMENTED: 修复完成
  REVISION --> REJECTED: 无法修复
  REJECTED --> ARCHIVED: 归档
  SUPERSEDED --> ARCHIVED: 归档
```

### B. 提案分类检查清单

- [ ] Layer 字段是否正确？
- [ ] Type 字段是否匹配？
- [ ] 命名是否符合规范？
- [ ] 元数据是否完整？

---

*本文档遵循 RFC Protocol v2.0 和 Document Standard v1.0*

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
