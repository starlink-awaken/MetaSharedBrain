---
Version: 1.0
Type: RFC
ID: RFC-026
Title: SharedBrain Architecture De-loading & Pulse Modernization
Status: IMPLEMENTED
Implementation-Note: "HivePulseEngine live in sharedbrain-interface.py via ModuleLoaders.load_pulse_engine()"
Author: '@Gemini-Agent'
Owner: '@Prime'
Created: '2026-02-25'
Updated: '2026-02-27'
Layer: L3
Pillars: [04-governance, 08-infrastructure]
Authority: 06-context/INDEX.md
---

# 🏗️ RFC-026: 架构去载与脉冲现代化

## 0. 形式化摘要 ≝

```
De-load : Process
内涵  ≝ {Monolith → Modular, Polling → Event-Driven}
规则  ≝
    (R1) remove(NeuralPulsarDaemon) ∧ add(HivePulseEmitter)
    (R2) logic(Pulsar) → map(Subscribers)
    (R3) event(system_pulse) → trigger(Health | Evolution | Welfare | Persistence)
    (R4) cleanup(V4_Artifacts) ⊢ state(Beta_Harden)
状态  🟡 DRAFT
```

---

## 1. 背景与驱动 (Context & Drivers)

### 1.1 现状痛点
SharedBrain V5 已经建立了强大的 `EventBus`，但核心心跳机制仍由 V4 时代的 `NeuralPulsarDaemon` 提供。该守护进程存在以下问题：
1. **单体瓶颈**：所有周期性任务（审计、演化、代谢、快照）硬编码在一个循环中，难以并行化或独立调试。
2. **资源冗余**：即使在空闲状态，单体进程也会维持高频率的 I/O 和计算，导致 Cortex Load 虚高。
3. **依赖陈旧**：使用了已废弃的提示词模板引擎 (`context-engineer.py`)。

### 1.2 目标
彻底下线单体 Pulsar，实现基于 `EventBus` 的模块化脉冲系统，降低系统负载并提升架构纯净度。

---

## 2. 架构规范 (Specification)

### 2.1 蜂巢脉冲发射器 (HivePulseEmitter)
在 `sharedbrain-interface.py` 或独立的微服务中运行一个极简的 Emitter：
- **职责**：每隔 N 秒发布一个 `system_pulse` 事件到 `EventBus`。
- **Payload**：包含当前的 `timestamp` 和 `pulse_id`。

### 2.2 逻辑订阅者 (Pulse Subscribers)
将原有 Pulsar 逻辑拆解为：
- **HealthSubscriber** (Ring 2): 监控系统负载、磁盘与内存。
- **EvolutionSubscriber** (Ring 2): 计算矩阵成熟度并更新 `matrix_data.json`。
- **WelfareSubscriber** (Ring 3): 发放 EU 补贴。
- **SnapshotSubscriber** (Ring 2): 执行自动化的逻辑快照。

### 2.3 遗产移除名单 (Decommissioning List)
- `08-infrastructure/02-systems/pao/neural-pulsar-daemon.py`
- `08-infrastructure/02-systems/pao/context-engineer.py`
- `08-infrastructure/02-systems/pao/context_templates.json`
- `10-support/01-scripts/activate-neural-pulsar.sh`

---

## 3. 实施计划 (Implementation)

1. **[P0] 核心微内核**：实现 `08-infrastructure/02-systems/hive/pulse_engine.py`。
2. **[P1] 逻辑迁移**：将演化和健康检查代码从旧 Daemon 搬迁至新订阅者。
3. **[P2] 桥接联调**：更新 `SharedBrainInterface`，切换到新脉冲引擎。
4. **[P3] 物理清理**：彻底删除被标记为废弃的文件。

---

## 4. 验收标准 (Acceptance)

- [ ] 系统能持续发布 `system_pulse` 事件。
- [ ] 矩阵成熟度随时间正常演化。
- [ ] EU 代谢（Welfare）按周期正常发放。
- [ ] Cortex Load 平均值下降 > 20%。

---

_"架构的演进不仅在于增加新的能力，更在于勇敢地舍弃过去的重担。"_

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
