---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 07-memory/INDEX.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L4
Constraint: REQUIRED
---

# Meta-Methodology 需求分析报告

## 0. 形式化摘要 ≝

```
MetaMethodologyGapAnalysis ≝ {
    Definition: 元方法论 - "关于方法论的方法论",
    existing_resources: [Meta-Methodology_Protocol, UTP, 四类方法论分析],
    missing_capabilities: [G-1, G-2, G-3, G-4, G-5, G-6],
    priority: P0 + P1 + P2
}
```

---

## 1. Meta-Methodology 定义和范围

### 1.1 定义

**Meta-Methodology (元方法论)** 是"关于方法论的方法论"，为 SharedBrain 提供通用的、跨场景的问题解决和任务执行框架。

### 1.2 范围

| 维度 | 范围 | 当前状态 |
|------|------|----------|
| **协议层 (L2)** | Meta-Methodology Protocol | ✅ APPROVED |
| **标准层 (L2)** | Meta-Methodology Standard (M9) | ⚠️ DRAFT |
| **实现层 (L3)** | Unified Thinking Protocol (UTP) | ⚠️ DRAFT |
| **执行层 (L4)** | NeuroFlow Playbooks | 🔄 进行中 |

---

## 2. 现有方法论资源清单

### 2.1 协议层资源

| 资源名称 | 位置 | 状态 |
|---------|------|------|
| **Meta-Methodology Protocol** | `06-context/30-areas/rfc/active/rfc-meta-methodology-protocol-20260216.md` | ✅ APPROVED |
| **Decision Authorization Protocol** | `06-context/30-areas/rfc/active/rfc--decision-authorization-protocol--20260216.md` | ✅ APPROVED |
| **SIGMA Framework** | `06-context/30-areas/rfc/RFC_Pack_SIGMA_v04/` | ✅ 部分完成 |

### 2.2 标准层资源

| 资源名称 | 位置 | 状态 |
|---------|------|------|
| **Meta-Methodology Standard (M9)** | `04-governance/03-standards/meta-methodology-standard.md` | ⚠️ DRAFT |
| **Unified Thinking Protocol (UTP)** | `04-governance/02-protocols/unified-thinking-protocol.md` | ⚠️ DRAFT |
| **Resilience Protocol** | `04-governance/02-protocols/resilience-protocol.md` | ✅ 完成 |

### 2.3 方法论文献

| 资源名称 | 位置 | 状态 |
|---------|------|------|
| **四类复杂场景方法论分析** | `07-memory/05-knowledge/knowledge-from-四类复杂场景方法论分析-20260216.md` | ✅ 完成 |
| **CARE 框架** | 同上 | ✅ 完成 |

---

## 3. 缺失能力分析

### 3.1 能力缺口矩阵

| 缺口ID | 能力名称 | 缺失描述 | 优先级 |
|--------|----------|----------|--------|
| **G-1** | **元方法论标准完善** | M9 标准形式化摘要为空 | P0 |
| **G-2** | **统一思考协议实现** | UTP 未与 Meta-Methodology 完全对齐 | P1 |
| **G-3** | **方法论自动化执行** | 缺少完整的 P1-P8 Playbook | P1 |
| **G-4** | **自演化方法论支撑** | Autopoiesis 缺乏方法论指导框架 | P1 |
| **G-5** | **多场景方法论适配** | 场景切换方法论选择缺乏指导 | P2 |
| **G-6** | **方法论可观测性** | 缺乏方法论执行监控 | P2 |

### 3.2 详细缺口分析

#### G-1: 元方法论标准完善 (P0)
- **问题**: M9 标准形式化摘要为空
- **需要的行动**:
  1. 完成 M9 标准的形式化摘要
  2. 明确与 Protocol 的层级关系
  3. 补充实施指南

#### G-2: 统一思考协议实现 (P1)
- **问题**: UTP 与 Meta-Methodology Protocol 的 8 阶段映射不完全
- **需要的行动**:
  1. 完善 UTP 与 Protocol 的映射
  2. 补充与 SIGMA 的集成点
  3. 实现与 NeuroFlow 的对接

#### G-3: 方法论自动化执行 (P1)
- **问题**: 无法自动化执行完整的 Meta-Methodology 流程
- **需要的行动**:
  1. 开发完整的 meta-methodology-flow.yaml
  2. 实现 P5 校验阶段的自动化支持
  3. 补充方法论执行的可恢复机制

#### G-4: 自演化方法论支撑 (P1)
- **问题**: Autopoiesis 自演化机制缺乏方法论指导
- **需要的行动**:
  1. 建立自演化场景的专用方法论框架
  2. 设计涌现行为的评估标准
  3. 构建演化决策的方法论指导

---

## 4. 优先级排序

### P0 - 核心阻塞项

| 优先级 | 缺口 | 预计工作量 |
|--------|------|------------|
| **P0-1** | G-1: 元方法论标准完善 | 4h |

### P1 - 重要集成项

| 优先级 | 缺口 | 预计工作量 |
|--------|------|------------|
| **P1-1** | G-2: 统一思考协议实现 | 6h |
| **P1-2** | G-3: 方法论自动化执行 | 8h |
| **P1-3** | G-4: 自演化方法论支撑 | 6h |

### P2 - 优化增强项

| 优先级 | 缺口 | 预计工作量 |
|--------|------|------------|
| **P2-1** | G-5: 多场景方法论适配 | 4h |
| **P2-2** | G-6: 方法论可观测性 | 4h |

---

## 5. 实施路线图

```
Phase 3 (Transcendence 前期)

Week 1: G-1 元方法论标准完善
    ├── 完成 M9 标准形式化摘要
    ├── 明确与 Protocol 关系
    └── 补充实施指南

Week 2: G-2 统一思考协议实现
    ├── 完善 UTP 与 Protocol 映射
    ├── 补充 SIGMA 集成点
    └── 实现 NeuroFlow 对接

Week 3: G-3 方法论自动化执行
    ├── 开发 meta-methodology-flow.yaml
    ├── 实现 P5 校验自动化
    └── 补充可恢复机制

Week 4: G-4 自演化方法论支撑
    ├── 建立自演化专用框架
    ├── 设计涌现评估标准
    └── 构建演化决策指导
```

---

*报告生成时间: 2026-02-16*
*状态: Pending (待建设)*


---

## 🗂️ Consolidation Record

**Archived:** 2026-02-18T12:49:09.190463
**Insights Extracted:** 10
**L0 Rules Applied:** 7

### Rules Applied
- coherence_principle
- hierarchy_law
- parsimony_law
- L0_ethics-law
- L0_coverage-law
- L0_meta-rules
- L0_governance-law
