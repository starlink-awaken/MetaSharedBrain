---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 08-infrastructure/INDEX.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L4
Constraint: REQUIRED
---
## 0. 形式化摘要 ≝

```
Neural pulsar spec ≝ { ... }
```



# Specification: Neural Pulsar (PAO Engine Core)

## 1. 核心概念

**Neural Pulsar** 是 SharedBrain 持续自动运营引擎 (PAO Engine) 的中枢。它模仿生物的心跳脉冲，以固定的时间频率 (默认 5 分钟) 驱动系统的感知、执行、评估与进化闭环。

## 2. 脉冲周期详解 (The Pulse Cycle)

每个 5 分钟的脉冲周期包含以下五个原子阶段：

| 阶段 | 动作 | 说明 | 核心依赖 |
| :--- | :--- | :--- | :--- |
| **P1: 感知 (Sense)** | 扫描输入源 | 检查 `08-infrastructure/01-hive/Bulletin.md`、环境传感器及十柱矩阵状态。 | Hive, Matrix CLI |
| **P2: 对齐 (Align)** | 治理校验 | 使用 `In-situ Governor` 验证当前任务是否符合 L0 物理法则。 | In-situ Governor |
| **P3: 执行 (Act)** | 任务作业 | 采用 **Code Agent** 模式，直接编写 Python 脚本解决任务，而非 Tool-calling。 | Python Runtime |
| **P4: 评估 (Eval)** | 性质验证 | 采用 **Rowboat 评估模式**，自动检查输出是否满足预定义的 Property-based 约束。 | Rowboat Logic |
| **P5: 进化 (Evolve)**| 反馈自优化 | 使用 **Active-Zero 算法** 识别学习机会，更新上下文模板或晋升 Skill。 | Evolution Engine |

## 3. 运行规范 (Operating Standards)

### 3.1 时间约束 (Rule-T)
- **频率**: 300s (5min)。
- **超时**: 单个动作阶段不得超过 60s。
- **漂移控制**: 若心跳延迟超过 30s，触发 `INT1` 系统校准。

### 3.2 资源配额 (Rule-R)
- **CPU 上限**: 持续运行时 CPU 占用率不得超过 15%。
- **内存上限**: 常驻内存占用不得超过 256MB。
- **Context 限制**: 单次脉冲产生的 Event Log 不得超过 100KB。

### 3.3 中断优先级 (Rule-I)
- PAO 运行于 `INT3` 级别。
- 当 `interrupt_queue.json` 中出现 `INT0` 或 `INT1` 任务时，Neural Pulsar 立即挂起执行，保存现场。

## 4. 架构集成

- **SSOT**: 每一跳的结果必须同步写入 `08-infrastructure/02-systems/matrix/matrix_data.json`。
- **记忆**: 评估后的高质量路径自动存入 `07-memory/05-knowledge/patterns/`。

## 5. 安全熔断 (Safety Cut-off)

当出现以下情况时，Neural Pulsar 必须立即进入自愈模式或停机：
1. **L0 拦截率降低**: 连续 3 次 `In-situ Governor` 拦截失败。
2. **反馈死循环**: 发现执行路径在 3 个脉冲内重复且无效。
3. **资源崩溃**: 触发 `HealthManager` 的 RC3 紧急停机。
