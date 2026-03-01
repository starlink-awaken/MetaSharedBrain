---
Version: 1.0
Type: RFC
ID: RFC-032
Title: Visual Gravity v2 — Immune Response Visualization
Status: IMPLEMENTED
Implementation-Note: "ImmuneSubscriber in hive/subscribers/ publishes threat_overlay.json + immune_alert events on system_pulse"
Author: '@Prime'
Owner: '@Prime'
Created: '2026-02-27'
Updated: '2026-02-27'
Layer: L4
Pillars: [08-infrastructure, 07-memory]
Authority: 06-context/INDEX.md
---

# 🛡️ RFC-032: Visual Gravity v2 — 免疫响应可视化

## 0. 形式化摘要 ≝

```
ImmuneResponse : Process
内涵  ≝ {L0_Audit → ThreatOverlay, Pulse → ImmuneScan}
规则  ≝
    (R1) every(6 pulses) → scan(l0_audit.db)
    (R2) violations(24h) → compute(threat_level ∈ {CLEAN, WARN, CRITICAL})
    (R3) write(threat_overlay.json) ∧ publish(immune_alert)
    (R4) threat_level(0) = CLEAN ∧ threat_level(1..5) = WARN ∧ threat_level(>5) = CRITICAL
状态  🟢 IMPLEMENTED
```

---

## 1. 背景与驱动 (Context & Drivers)

### 1.1 现状痛点

现有 3D 相干图（RFC-008）提供了系统状态的空间拓扑视图，但**缺乏威胁感知层**：

- L0 审计数据库（`l0_audit.db`）持续记录违规事件（`violations`）和异常事件（`audit_events`），但这些数据孤立存在，无法实时反映到系统健康视图中。
- 运维人员无法在脉冲周期内及时感知近 24 小时内的安全态势变化。
- `HivePulseEngine` 已建立模块化的 Ring 订阅者架构（RFC-026），为免疫层提供了天然的接入点。

### 1.2 目标

**Phase 1** — 通过 `ImmuneSubscriber` 将 L0 审计事件转化为标准化的**威胁叠加层（Threat Overlay）**：

1. 每 6 个脉冲（约 30 分钟）扫描一次 L0 审计数据库。
2. 生成结构化 JSON 威胁叠加文件，供上层可视化组件消费。
3. 通过 `EventBus` 广播 `immune_alert` 事件，使其他订阅者可响应威胁态势变化。

---

## 2. 架构规范 (Specification)

### 2.1 ImmuneSubscriber (Ring 4)

**文件**：`08-infrastructure/02-systems/hive/subscribers/immune_subscriber.py`

| 属性 | 值 |
|------|-----|
| Ring | 4（可观测性 / 免疫层） |
| 触发条件 | `system_pulse` 事件，每 6 次触发一次扫描 |
| 订阅名称 | `immune_service` |
| 扫描目标 | `l0_audit.db` → `violations` + `audit_events` 表 |
| 输出产物 | `07-memory/08-cache/threat_overlay.json` + `immune_alert` 事件 |

### 2.2 威胁等级逻辑

```
violations_24h == 0          → CLEAN   🟢
1 ≤ violations_24h ≤ 5      → WARN    🟡
violations_24h > 5           → CRITICAL 🔴
```

### 2.3 threat_overlay.json 结构

```json
{
  "generated_at": "<ISO 8601 UTC>",
  "pulse_id": 6,
  "threat_level": "CLEAN | WARN | CRITICAL",
  "violations_24h": 0,
  "anomalies_24h": 0,
  "recent_violations": [],
  "recent_anomalies": []
}
```

**路径**：`{root_dir}/07-memory/08-cache/threat_overlay.json`

### 2.4 immune_alert 事件形状

```json
{
  "sender": "immune_service",
  "receiver": "all",
  "intent": "immune_alert",
  "payload": {
    "threat_level": "CLEAN | WARN | CRITICAL",
    "pulse_id": 6
  }
}
```

---

## 3. 实施计划 (Implementation)

| 阶段 | 任务 | 状态 |
|------|------|------|
| P0 | 创建 `immune_subscriber.py` | ✅ 完成 |
| P1 | 创建 `tests/test_rfc032_immune_subscriber.py` | ✅ 完成 |
| P2 | 更新 `HIVE_CORE.db` RFC-032 状态 | ✅ 完成 |
| P3 | 接入 `pulse_engine.py`（可选，需显式添加到订阅者列表） | ⏳ 待定 |

> **注意**：`ImmuneSubscriber` 当前为**可选接入**（opt-in）。需在 `pulse_engine.py` 的初始化列表中显式添加后才会随脉冲引擎启动。这是有意的设计决策，允许运维人员在需要时才激活免疫扫描，避免对低资源环境造成额外 I/O 负担。

---

## 4. 验收标准 (Acceptance)

- [x] `ImmuneSubscriber` 可实例化并订阅 `EventBus`。
- [x] 非 `system_pulse` 事件被正确忽略。
- [x] `pulse_count` 在每次 `system_pulse` 后自增。
- [x] `_scan_violations()` 仅在第 6、12、18... 次脉冲时触发。
- [x] `threat_overlay.json` 在每次扫描后写入 `07-memory/08-cache/`（目录不存在时自动创建）。
- [x] `immune_alert` 事件在每次扫描后发布至 `EventBus`。
- [x] 威胁等级判断：0 → CLEAN，1-5 → WARN，>5 → CRITICAL。
- [x] `l0_audit.db` 不存在时优雅跳过扫描并打印警告。
- [x] 全部 7 项单元测试通过。

---

## 5. 依赖关系

- **上游**：RFC-026（`HivePulseEngine` + `EventBus`）
- **下游**：RFC-033（Phase 2，计划中）— 将 `threat_overlay.json` 接入 3D 可视化界面

---

_"免疫系统的价值不在于它从不触发，而在于它始终在监视。"_

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
