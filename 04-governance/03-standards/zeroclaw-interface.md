---
Type: Knowledge
Status: ACTIVE
Version: 1.0
Owner: '@Prime'
Created: 2026-02-18
Layer: L2
Authority: 04-governance/INDEX.md
---


# 🦀 ZeroClaw 硬件接口规范 (ZeroClaw Interface Spec)

## 0. 形式化摘要 ≝

```
ZeroClaw_Interface ≝ { Command, State, Telemetry }
Command ⊢ Physical_Action
State ⊢ Digital_Mirror
```

## 1. 核心指令集 (Command Set)
| 指令 ID | 说明 | 参数示例 |
| :--- | :--- | :--- |
| `LED_SIGNAL` | 控制系统状态指示灯 | `{"state": "PULSING", "color": "blue"}` |
| `POWER_CONTROL` | 系统能效管理 | `{"level": 0.5}` |
| `HAPTIC_FEEDBACK` | 触觉反馈 (仅限支持设备) | `{"pattern": "alert"}` |

## 2. 状态映射 (State Mapping)
硬件状态必须在 `09-output/zeroclaw_physical_state.json` 中实时同步镜像，确保 Matrix 能够扫描物理态一致性。

## 3. 安全约束
- 任何写操作必须通过 `AuthorityManager` 校验。
- 只有 `SENIOR` 级及以上 Worker 可触发 `POWER_CONTROL`。