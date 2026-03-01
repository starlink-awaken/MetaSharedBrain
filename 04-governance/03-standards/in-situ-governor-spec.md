---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 04-governance/INDEX.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L2
Constraint: REQUIRED
---
## 0. 形式化摘要 ≝

```
In situ governor spec ≝ { ... }
```



# Specification: In-situ Governor (运行时就地治理器)

## 1. 核心设计哲学

治理不应是运行后的“补救”，而应是动作前的“物理法则”。
In-situ Governor 将治理逻辑直接注入到 `ReActLoop` 和每个 `Worker` 的执行原子（Action）中。

## 2. 五阶段拦截校验 (5-Stage Validation)

每次执行 `tool_call` 或 `write` 操作前，必须通过以下校验：

| 阶段 | 校验名称 | 核心逻辑 | 拦截标准 |
| :--- | :--- | :--- | :--- |
| **S1** | **公理溯源 (Axiom Trace)** | 检查当前意图是否能追溯到 `00-origin` 中的顶层愿景。 | 无法解释动作背后的“Why” → 拦截。 |
| **S2** | **R/T/I 物理审计** | 实时计算 `Rule-R` (资源负载), `Rule-T` (时标延迟), `Rule-I` (是否有更高优先级中断)。 | 资源超限或有 INT0 任务 → 挂起/拦截。 |
| **S3** | **可逆性评估 (Reversibility)** | 评估该动作对 `SharedBrain` 状态的破坏性。 | 不可逆操作且未通过 INT1 审批 → 拦截。 |
| **S4** | **层级对齐 (Layer Alignment)** | 验证动作目标是否在当前 Worker 的 `layermap` 授权范围内。 | 跨层越权（如 L4 修改 L0） → 拦截。 |
| **S5** | **先例比对 (Precedent)** | 检索 `07-memory` 中是否存在类似的失败先例。 | 历史证明该路径会导致系统不稳定 → 预警并降级执行。 |

## 3. 运行时架构 (Architecture)

```python
class InSituGovernor:
    def pre_action_intercept(self, action_id, intent, target_layer):
        # 1. Check Rule-I (High Priority Interrupts)
        if interrupt_manager.has_int0():
            return ActionStatus.PREEMPTED
            
        # 2. Layer Compliance
        if not self.validate_layer(target_layer):
            raise GovernanceViolation("Cross-layer violation detected")
            
        # 3. Resource Check
        if health_manager.current_load() > 0.95:
            return ActionStatus.DEGRADED
```

## 4. 异常处理：治理自愈

当拦截发生时，Governor 必须提供 **"Remediation Advice"**（修复建议），由 `EvolutionEngine` 捕获并分析是否需要通过 RFC 申请新的授权。

## 5. 绩效指标

- **拦截延迟**: < 50ms。
- **L0 覆盖率**: 100% (任何通过 `08-infrastructure` 执行的操作均受控)。
