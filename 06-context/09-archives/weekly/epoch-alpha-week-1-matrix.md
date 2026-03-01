---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 06-context/INDEX.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L3
Constraint: REQUIRED
---
## 0. 形式化摘要 ≝

```
Epoch alpha week 1 matrix ≝ { ... }
```



# Epoch Alpha: 第一周协作矩阵 (Week 1 Collaboration Matrix)

## 1. 角色分配 (Role Assignments)

| 角色 | 代号 | 核心职责 | 对应工具/模式 |
| :--- | :--- | :--- | :--- |
| **Antigravity** | `@A` | **架构与法律**: 设计 In-situ Governor 规格，审计全系统一致性，协调各方任务。 | Sisyphus (Primary Agent) |
| **Codex** | `@C` | **引擎开发**: 实现运行时拦截器逻辑，优化 ReActLoop 执行核心，编写高性能 Python 模块。 | Oracle / Ultrabrain Subagent |
| **Claude Code** | `@CC` | **大规模作业**: 执行 LayerMap 补救，管理 371 个文件的元数据，部署 Git Hooks 和自动化脚本。 | CLI / Quick Subagent |
| **VSCode (User)**| `@V` | **最终裁决**: 审核关键层级定义，处理系统无法自主决定的治理冲突，进行手动冒烟测试。 | Human Interface |

---

## 2. 第一周：地基硬化任务流 (Foundation Hardening Workflow)

### [T1] 架构硬化 (Architecture Hardening)
- **执行人**: `@A` + `@C`
- **目标**: 将 L0 拦截率从 13% 提升至 100%。
- **核心**: 建立 **"In-situ Governor"**。治理不再是“外部检查”，而是 Worker 每一个 Action 前必须通过的“本地法则”。

### [T2] 结构对齐 (LayerMap Remediation)
- **执行人**: `@CC`
- **目标**: 消除 371 个“孤岛文件”，统一全仓库 `.layermap.yaml`。
- **核心**: 确保物理存储层（目录）与语义治理层（10 柱）100% 对应。

### [T3] 响应式调度 (Rule-I Activation)
- **执行人**: `@C` + `@V`
- **目标**: 彻底激活 `interrupt_queue.json`。
- **核心**: 实现 INT0-INT3 四级抢占逻辑，确保上帝模式（INT0）可以瞬间挂起任何运行中的任务。

---

## 3. 协作协议 (Protocols)

1.  **任务交接**: `@A` 完成规格后，直接通过 `task()` 指派给 `@C` 或 `@CC`。
2.  **变更同步**: 所有物理层变动必须由 `@CC` 同步更新至 `08-infrastructure/02-systems/matrix/matrix_data.json`。
3.  **冲突处理**: 遇治理死锁时，`@A` 必须呼叫 `@V` 进行 INT0 级别的手动仲裁。

---

## 4. 成功指标 (KPIs for Week 1)

- [ ] **L0 拦截率**: 100% (通过测试用例模拟影子脚本攻击验证)。
- [ ] **孤岛文件**: 0 (所有文件均有归属层级)。
- [ ] **矩阵连接率**: > 60% (十柱之间的跨层依赖已被显式定义)。
