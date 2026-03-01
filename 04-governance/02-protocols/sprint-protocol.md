---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 04-governance/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L2
---


---


## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---


# ⚡ 快速迭代协议 (Protocol B: Sprint)

**Enforced by**: @Builder
**Maintained by**: @Builder

---

## 0. 设计哲学

### 核心目标

Protocol B (Sprint) 旨在解决 **中低复杂度、明确目标** 的执行任务。核心是 "Get Things Done"，强调速度、质量和交付。

### 适用场景

- **功能开发**: 实现具体的代码功能或模块。
- **Bug 修复**: 解决明确的问题。
- **文档编写**: 撰写非战略性的操作文档。
- **工具构建**: 开发辅助脚本或工具。

---

## 1. 协议流程

### 1.1 流程概览

```mermaid
graph LR
    Start(任务分配) --> Analysis(分析/设计)
    Analysis --> Implementation(实现)
    Implementation --> Verification(验证)
    Verification --> Delivery(交付)
```

### 1.2 详细步骤

#### Step 1: 任务分配 (Task Assignment)
- **触发者**: Dispatch System 或 Protocol A 产出。
- **输入**: 明确的任务描述 (Task Description) 和验收标准 (Acceptance Criteria)。
- **动作**: Worker 确认接收任务 (ACK)。

#### Step 2: 分析与设计 (Analysis & Design)
- **执行者**: Worker (如 @Worker-Trae, @Worker-Claude)。
- **动作**:
    - 理解需求。
    - 检查依赖 (Context Check)。
    - 设计技术方案 (如果任务复杂)。
- **产出**: 简要设计思路或 Todo List。

#### Step 3: 实现 (Implementation)
- **执行者**: Worker。
- **动作**: 编写代码、修改文件、配置环境。
- **原则**: 小步提交，保持代码整洁。

#### Step 4: 验证 (Verification)
- **执行者**: Worker (自测) + @Worker-OpenCode/@Devil (审查)。
- **动作**:
    - 运行测试 (Unit Test/Integration Test)。
    - 静态检查 (Lint/Type Check)。
    - 逻辑验证。
- **产出**: 通过测试的代码/文档。

#### Step 5: 交付 (Delivery)
- **执行者**: Worker。
- **动作**:
    - 提交产出物。
    - 更新任务状态 (DONE)。
    - 通知相关方 (Bulletin/Inbox)。

---

## 2. 角色职责

| 角色         | 职责     | 关键动作                     |
| :----------- | :------- | :--------------------------- |
| **@Builder** | 主导执行 | 编写代码，构建产品           |
| **@Devil**   | 质量把关 | 代码审查 (Code Review)，测试 |
| **@Sage**    | 辅助支持 | 提供上下文，解答疑问         |
| **@Keeper**  | 进度追踪 | 更新看板状态                 |

---

## 3. 质量标准

- **代码**: 符合项目代码规范，无 Lint 错误。
- **文档**: 清晰、准确、无歧义。
- **测试**: 关键逻辑有测试覆盖。
- **原子性**: 一个任务只做一件事。

---

## 4. 消息格式 (Message Format)

### 4.1 任务交付 (Task Delivery)
使用 Hive Bulletin 的 `TASK_COMPLETED` 消息类型：

```markdown
## [MSG-{ID}] TASK_COMPLETED
- **时间**: {ISO 8601}
- **发布者**: {WorkerID}
- **任务 ID**: {TaskID}
- **产出**: {Deliverable List}
- **下一步**: {Next Steps}
```