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


# 🧠 深度决策协议 (Protocol A: Deep-Dive)

**Enforced by**: @Prime / @Sage
**Maintained by**: @Sage

---

## 0. 设计哲学

### 核心目标

Protocol A (Deep-Dive) 旨在解决 **高复杂度、高不确定性、高影响范围** 的战略问题。这类问题通常没有显而易见的正确答案，需要多角色视角碰撞、深度分析和权衡取舍。

### 适用场景

- **架构选型**: 引入新的核心技术栈或重构 L0/L1 层级。
- **方向决策**: 决定 SharedBrain 的长期演进路线。
- **伦理边界**: 涉及 AI 自主性、权限边界等敏感问题。
- **危机应对**: 处理系统级崩溃或严重逻辑冲突。

---

## 1. 协议流程

### 1.1 流程概览

```mermaid
graph LR
    Start(提案发起) --> Divergence(发散/对抗)
    Divergence --> Clarification(澄清/综合)
    Clarification --> Convergence(收敛/决策)
    Convergence --> End(归档/执行)
```

### 1.2 详细步骤

#### Step 1: 提案发起 (Proposal)
- **触发者**: 任意角色 (通常是 @Prime 或 @Sage)。
- **产出**: 议题文档 (Issue/RFC Draft)。
- **内容**: 清晰定义问题背景、目标、约束条件。

#### Step 2: 发散与对抗 (Divergence)
- **参与者**: @Builder (建设者视角) vs @Devil (批判者视角)。
- **行动**:
    - @Builder 提出可行性方案，强调收益。
    - @Devil 提出风险、漏洞、反例，强调成本。
- **原则**: 充分暴露矛盾，不做过早妥协。

#### Step 3: 澄清与综合 (Clarification)
- **参与者**: @Sage (智者视角)。
- **行动**:
    - 识别双方的核心分歧点。
    - 补充缺失的信息或上下文 (调用 Protocol R)。
    - 提出融合性方案或第三条路。

#### Step 4: 收敛与决策 (Convergence)
- **参与者**: @Prime (最终决策) 或 @Sage (代理决策)。
- **行动**:
    - 权衡利弊，做出选择。
    - 定义 Action Items (转入 Protocol B)。
    - 记录决策理由 (Rationale)。

---

## 2. 角色职责

| 角色         | 职责           | 关键动作                     |
| :----------- | :------------- | :--------------------------- |
| **@Prime**   | 最终仲裁       | 批准/否决/修改提案           |
| **@Sage**    | 流程引导与综合 | 综合各方观点，撰写决策备忘录 |
| **@Builder** | 方案供给       | 提出"How to do"，关注可行性  |
| **@Devil**   | 风险控制       | 提出"Why not"，关注隐患      |
| **@Keeper**  | 记录与追踪     | 确保流程合规，归档决策结果   |

---

## 3. 产出物

- **决策备忘录 (Decision Memo)**: 存入 `Memories/Knowledge/Decisions/`。
- **RFC (Request for Comments)**: 如果决策涉及标准变更，产出 RFC。
- **任务清单 (Task List)**: 后续执行的 Action Items。

---