---
Type: Standard
Status: WIP
Version: 1.0
Owner: '@GM'
Created: 2026-02-23
Layer: L2
Authority: 04-governance/INDEX.md
---

# 附录 A: 角色矩阵规范 (AOS Role Matrix Spec)

## 1. 矩阵定义
所有角色定义为 `Realm (纵向)` 与 `Domain (横向)` 的交点。

| 层级 (Realm) | 治理域 (Gov) | 技术域 (Tech) | 认知域 (Cog) | 应用域 (App) |
| :--- | :--- | :--- | :--- | :--- |
| **神界 (God)** | @GM (大法官) | @Architect | @GeneMaster | @Oracle |
| **系统界 (System)** | @Auditor | @Builder | @Keeper | @BeeKing |
| **用户界 (User)** | @Steward | @Technician | @Assistant | @Drones |

## 2. 封装与通信原则
1. **职责黑盒**: 角色外部不可见内部实现（规则、工具），仅通过意图消息进行交互。
2. **蜂巢事件总线 (Traceability)**: 
   - 消息协议升级: `(TraceID, Sender, Receiver, Intent, Payload, ContextHash)`。
   - 所有跨界通信必须通过总线发布/订阅，实现“通信即审计”。
3. **物理隔离**: 
   - **基类层 (L2)**: 存储受保护的 Prompt 与规则。
   - **实例层 (L3/L4)**: 子体运行在隔离沙箱，内存与上下文不向上污染基类。

## 3. 角色通信示例
- **请求**: `(@FamilySteward, @GM, "VerifyAction", {"target": "delete_backup", "trace_id": "tx-998"})`
- **总线响应**: `(tx-998, @GM, @FamilySteward, "ActionDenied", {"reason": "L0-R1 Violation"})`

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
