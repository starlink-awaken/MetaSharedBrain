---
Type: ImplementationPlan
Status: DRAFT
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 06-context/30-areas/rfc/active/rfc-013-physical-architecture-governance.md
Created: '2026-02-17'
Updated: '2026-02-17'
Layer: L3
---

## 0. 形式化摘要 ≝

```
Rfc  013  implementation plan ≝ { ... }
```



# RFC-013 实施计划：物理架构深度治理

## 1. 目标与范围 (Objective & Scope)
本计划旨在执行 RFC-013 定义的物理架构重构，将 SharedBrain 从 Epoch 1 的混乱状态提升至 Epoch 3 的共生状态。

### 核心目标：
1.  **收敛 07-10 目录**：按记忆深度、功能内核、产出类型和脚本用途重新组织。
2.  **统一交互网关**：建立 `brain` (对外) 与 `_brain` (对内) 双态网关。
3.  **路径自愈**：自动修复全量 500+ 文件的硬编码路径引用。
4.  **SSOT 对齐**：确保 `.layermap.yaml` 与物理结构 100% 一致。

---

## 2. 任务图谱 (Task Graph - Wave Based)

### Wave 0: 准备与验证 (Preparation)
- **W0-T1**: 创建本实施计划文档。 [DONE]
- **W0-T2**: 生成当前架构快照 (07-10)。
- **W0-T3**: 审计 `path_self_heal.py` 逻辑并定义安全边界。
- **W0-T4**: 设计 `_brain` RBAC 模型与安全协议。
- **W0-T5**: 建立 SSOT 冲突解决协议。

### Wave 1: 核心实现 (Core Implementation)
- **W1-T1**: 实现 `_brain` RBAC 与审计框架。
- **W1-T2**: 强化 `path_self_heal.py` (增加分批处理与验证逻辑)。
- **W1-T3**: 重构 `brain` CLI 网关。

### Wave 2: 物理迁移 (Physical Migration)
- **W2-T1**: 创建 Git 回滚锚点 (Tag: `rfc-013-pre-migration`)。
- **W2-T2**: 执行 07-10 目录物理移动。
- **W2-T3**: 更新 `.layermap.yaml` 基础结构。
- **W2-T4**: **[GATE] @CEO-Prometheus 批准**。

### Wave 3: 路径自愈 (Self-Healing)
- **W3-T1**: 执行 `path_self_heal.py --dry-run` 并生成对账单。
- **W3-T2**: **[GATE] @CTO-Antigravity 批准修复列表**。
- **W3-T3**: 执行全量路径修复。
- **W3-T4**: 运行全系统自检 (`./brain check`)。

### Wave 4: 最终化 (Finalization)
- **W4-T1**: 建立 `_brain` 内部网关。
- **W4-T2**: 更新 `AGENTS.md` 与 `WIKI.md`。
- **W4-T3**: 发布实施总结报告。

---

## 3. 验证与回滚策略 (Verification & Rollback)

### 验证标准：
- **SSOT 一致性**: `./brain audit` 报告 0 差异。
- **功能完整性**: `Neural Pulsar` 正常心跳，`Argus` 正常感知。
- **路径有效性**: 04-06 层级的所有文件引用无 404。

### 回滚流程：
1.  检测到关键故障（如 L0 密封破坏）。
2.  执行 `git reset --hard rfc-013-pre-migration`。
3.  清理未跟踪的残留目录。

---
*执行人: @Worker-Antigravity*
*状态: 实施中*