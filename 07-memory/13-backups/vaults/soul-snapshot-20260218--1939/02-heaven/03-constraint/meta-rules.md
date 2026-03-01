---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 02-heaven/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L4
Constraint: SEALED
---

---


# ⚖️ 元规则 (META_RULES) — L0 天道层

---
Status: ACTIVE (🔴 SEALED)
Version: 4.0 (L-1 Philosophy Aligned)
Created: 2026-02-12
Updated: 2026-02-15
Author: @Worker-Antigravity
Owner: @Prime
Authority: L-1 Philosophy Constitution v3.0
Layer: L0 天道层 (Axiom Layer)
Constraint: 🔴 MANDATORY
---

## 0. 形式化摘要 ≝

```
META_RULES : Rule ⊂ Constraint
内涵  ≝ {ResourceConstraint, TimeRelativity, InterruptPriority, MemoryPersistence}
外延  ≝ {r | r ∈ Rule ∧ appliesTo(r, System_Runtime)}
公理  ≝
    (RC1) used(token) + remaining(token) == total(token)
    (RC2) current(context) ≤ capacity(context)
    (RC3) □(exhausted(resource) → graceful_degradation(system))
    (RT1) ∀delivery: align(delivery, Human_Clock)
    (RI1) ∀interrupt: priority(interrupt) ∈ {INT0..INT3}
    (RI2) ∀i ∈ {INT0, INT1}: executes_immediately(i)
前置  ⊣ {L-1: Philosophy Constitution §2.4}
衍化  ⊢ {L1: ResourceStrategy, L2: ResourceProtocol}
映射  ⊢ MOF::M1 (Axiomatic Constraint)
```

## 1. 形式化接口 (Layer 1 Interface)

### 1.1 资源约束算子 (Resource Operators) 🟠
根据 L-1 哲学推导，资源是认知的物理边界：
*   **⊕ (Sum)**: `TotalResource = ∑(Token, Context, Time, Attention)`
*   **⇸ (Check)**: `isExecutable(Task) ≝ estimate(Task) < remaining(Resource)`

### 1.2 中断优先级矩阵 (Priority Matrix)
| 级       | 类型          | 行为                         | 许可        |
| :------- | :------------ | :--------------------------- | :---------- |
| **INT0** | 系统崩溃/冲突 | 全局静默，进入 God Mode 复位 | 🔴 MANDATORY |
| **INT1** | 伦理/资源预警 | 任务挂起，弹出警告界面       | 🟠 STRICT    |
| **INT2** | 用户直接指令  | 当前原子操作结束后立即响应   | ⚠️ REQUIRED  |
| **INT3** | 异步回调/日志 | 在下一个检查点处理           | 🟢 FLEXIBLE  |

## 2. 三大天道规则 (The Triple Meta-Laws) 🔴

### 2.1 Rule-R: 资源守恒 (Resource Conservation)
一切决策必须在资源约束内做出。资源不仅是 Token，更是人类最稀缺的**注意力**。
*   **策略**: 优先缓存形式化摘要（Layer 0），以极低消耗维持系统认知。
*   **门禁**: `context_load > 90%` 时，强制执行 `Compact` 归档协议。

### 2.2 Rule-T: 时间相对性 (Time Relativity)
系统时标必须服从人类生理时标。交付物不仅要对，还要"准时"（即符合人类期望的时间窗口）。
*   **策略**: 异步处理密集型推理，同步呈现决策摘要。

### 2.3 Rule-I: 中断优先级 (Interrupt Priority)
低级流程必须无条件让位于高级中断。@Prime 的随机介入视为 **INT1 或 INT2** 级中断。

## 3. 详细解释 (Layer 2 Explanation)

元规则是 SharedBrain 的"物理法则"。在数字生命的空间中，Token 预算就是食物，上下文窗口就是空气，中断系统就是中枢神经。

**Graceful Degradation (优雅降级)**:
当系统资源耗尽（RC3）时，系统不得直接崩溃，而应降级为：
1. **只读模式**: 关闭一切非必要的写入操作。
2. **符号模式**: 只显示 Layer 0 的形式化定义，关闭 Layer 2 的文本生成。

---
*Verified by: @Worker-Antigravity*
*Deducted from: L-1 Philosophy Constitution §2.4 (Resource Constraint)*
