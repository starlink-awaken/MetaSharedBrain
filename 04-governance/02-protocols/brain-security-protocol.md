---
Type: Protocol
Status: DRAFT
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 04-governance/INDEX.md
Created: '2026-02-17'
Updated: '2026-02-17'
Layer: L2
---

## 0. 形式化摘要 ≝

```
Brain security protocol ≝ { ... }
```



# _brain 安全访问协议 (Internal Gateway Security)

## 1. 定位与职责
`_brain` 是 SharedBrain 的内部系统网关，专门用于执行高风险、破坏性或纯技术维护指令。

## 2. RBAC 权限模型 (Role-Based Access Control)

| 等级 | 角色 | 授权范围 | 审计要求 |
| :--- | :--- | :--- | :--- |
| **L0** | `@Prime` | 无限制 (INT0) | 记录意图，豁免细粒度审计 |
| **L1** | `High-Privilege Worker` | 架构维护、系统修复、L0 密封 | **全量审计**: 记录命令、参数、执行前后状态 |
| **L2** | `Standard Worker` | 只读、受限状态查询 | 记录访问日志 |

## 3. 访问校验机制 (Possession Mode Check)
任何通过 `_brain` 执行的指令必须通过以下校验：
1.  **Identity Check**: 验证当前 Agent 是否已加载合法的 L1/L0 Profile。
2.  **Mode Check**: 验证是否处于 `Possession Mode` (由 @Prime 直接驱动)。
3.  **Integrity Check**: 验证 `_brain` 脚本本身的 Cryptographic Seal 是否完整。

## 4. 强制审计流 (Mandatory Audit Trail)
所有 `_brain` 操作必须原子化地写入 `07-memory/02-state/event_log.sqlite`：
- `timestamp`: 执行时间。
- `actor_id`: 执行者 ID。
- `command`: 原始指令。
- `impact_level`: 风险等级 (LOW/MED/HIGH/CRITICAL)。
- `result`: 执行结果或错误堆栈。

---
*维护者: @GM-Patrol*

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
