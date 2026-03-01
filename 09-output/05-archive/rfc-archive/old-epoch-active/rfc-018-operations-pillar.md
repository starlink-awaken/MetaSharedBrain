---
Type: RFC
Status: ACTIVE
Strategy: Sovereignty
Pack: SIGMA-v04
Version: 1.0
Owner: '@Worker-Antigravity'
Created: 2026-02-20
ID: RFC-018
Layer: L3
Authority: 06-context/INDEX.md
---

# RFC-018: Operations Pillar — Digital Immune System & Autonomous CI/CD

## 1. 摘要 (Summary)
SharedBrain 随着 Epoch Alpha 的推进，系统复杂度呈指数级增长。传统的被动式运维已无法满足自适应、自愈合的需求。本 RFC 提议建立一套基于“数字免疫系统”(Digital Immune System, DIS) 的运维支柱，整合 CI/CD、监控、日志、告警、自愈及审计，实现系统闭环演化。

## 2. 核心架构 (Core Architecture)

### 2.1. 数字免疫模型 (Immune Model)
- **Dendritic Cells (DCs)**: 异常检测器。分布在 L4 (Infrastructure) 与 L2 (Governance)。
- **T-Helper (Th)**: 分选与决策。利用 **Causality DNA** (Causality ID + Lineage Hash) 回溯异常根因。
- **B-Cells (BCs)**: 补丁执行器。通过 **Project LifeCycle (7-Stage)** 部署自愈补丁 (Antibody)。

### 2.2. 因果追溯 (Causality Tracing)
- **Lineage DNA**: 每一个 Event Log 包含 `intent_id` 和 `lineage_hash`。
- **溯源路径**: `Danger Signal` -> `Lineage Hash` -> `Event Log` -> `intent_id` -> `Source RFC`。

## 3. 实现组件 (Components)

### 3.1. 基础设施增强 (L4 Hardening)
- **Location**: `08-infrastructure/02-systems/memory/event_log.py`
- **Action**: 扩展 SQLite Schema (已在 Phase 1 完成)。

### 3.2. 免疫中枢 (Immune Core)
- **Location**: `08-infrastructure/02-systems/governance/immune_system/`
- **Files**:
    - `dendritic_cell.py`: 阈值与风险评分。
    - `t_helper.py`: 因果图谱分析。
    - `b_cell.py`: 补丁生成与 PLC 对接。

### 3.3. 运维标准 (Governance)
- **Location**: `04-governance/05-operations/`
- **Protocol**: 定义 `Restorative_Action_Protocol.md`，规定自愈补丁的审核边界。

## 4. 协作计划 (Multi-Agent Roadmap)
- **Team Alpha**: 负责免疫代理逻辑开发。
- **Team Beta**: 负责 CI/CD 自动化流水线 (PLC Executor) 开发。
- **Team Gamma**: 负责监控大盘与告警外发接口。

## 5. 验收标准
- [ ] 系统检测到关键故障后，能在 30s 内触发 T-Helper 溯源。
- [ ] B-Cell 生成的补丁必须通过 Meta-Reviewer 静态检查。
- [ ] 100% 的系统 IO 操作通过 ProxyTrap 关联到有效的 intent_id。

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
