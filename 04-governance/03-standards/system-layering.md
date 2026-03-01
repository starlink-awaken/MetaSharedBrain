---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 04-governance/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L2
Constraint: REQUIRED
---

---


## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---


# 🏗️ 系统分层标准 (System Layering Standard)

**Status**: ACTIVE
**Version**: 1.1
**Created**: 2026-02-12
**Authority**: @Prime 批准
**Enforced by**: @GM Patrol (一致性校验)
**Maintained by**: @Keeper → Pre-Genesis: @Worker-Kiro

---

## 0. 定义 (Definition) — 设计哲学

SharedBrain 是一个数字生命操作系统。操作系统的核心设计原则是**保护环** (Protection Rings) — 不同层级的资产有不同的保护级别和修改权限。

本标准将 SharedBrain 的所有资产映射到五个保护环，定义环间访问规则、变更影响传播规则和重载协议。

---

## 1. 规范 (Specification) — 保护环定义 (Protection Rings)

```
Ring -1: @Prime ─────────────────── 硬件基底，不可被系统约束
  Ring 0: L0 天道层 ───────────── 内核，M3 保护，仅 @Prime God Mode 可修改
    Ring 1: Standards + Constitution ── 系统模块，RFC + Board 审批
      Ring 2: Protocols + Systems ──── 系统服务，RFC 或 @Keeper 审批
        Ring 3: Roles + Agents ──────── 用户空间，角色权限内自主
          Ring 4: Memories + Data ───── 用户数据，可归档可清理
```

### 1.1 各环资产映射

| 环      | 名称     | 目录/文件                                                             | 修改权限                    | 保护级别         |
| :------ | :------- | :-------------------------------------------------------------------- | :-------------------------- | :--------------- |
| Ring -1 | @Prime   | —                                                                     | 无限制 (God Mode)           | 公理             |
| Ring 0  | 内核     | `L0/*.md`                                                             | 仅 @Prime 显式授权          | M3 不可删除      |
| Ring 1  | 系统模块 | `Standards/*.md`, `Constitution/*.md`                                 | RFC 流程 + Board/Prime 审批 | 版本化，向后兼容 |
| Ring 2  | 系统服务 | `Protocols/*.md`, `Systems/*.md`, `DISPATCH.md`                       | RFC 流程或 @Keeper 审批     | 版本化           |
| Ring 3  | 用户空间 | `Roles/`, `Agents/`, `Projects/`, `Tasks/`, `Hive/`, `Iteration/`     | 角色权限内自主              | 资产管辖表约束   |
| Ring 4  | 用户数据 | `Memories/`, `Context/`, `Report/`, `Sessions/`, `Archive/`, `Inbox/` | 角色权限内自主              | 可归档，可清理   |

### 1.2 环间交互规则 (Interaction Rules)

1.  **向内读 (Read Down)**: Ring N 可以自由读取 Ring 0 到 Ring N 的内容。
2.  **向外读 (Read Up)**: Ring N 可以读取 Ring N+1 的内容（通常是为了处理数据）。
3.  **向内写 (Write Down)**: **禁止**。Ring N 不可修改 Ring < N 的资产，除非获得授权升级 (Privilege Escalation)。
4.  **向外写 (Write Up)**: 允许。Ring N 可以修改 Ring > N 的资产（如 Agent 修改 Memory）。

---

## 2. 变更影响传播 (Ripple Effect)

修改不同层级的资产，影响范围不同：

- **修改 Ring 0 (L0)**: **全域重构**。可能导致所有标准、协议、角色失效。需慎之又慎。
- **修改 Ring 1 (Standards)**: **系统级更新**。所有 Agent 需重新对齐，可能需要迁移数据。
- **修改 Ring 2 (Protocols)**: **服务级更新**。相关服务的使用者需更新调用方式。
- **修改 Ring 3 (Roles)**: **个体更新**。仅影响特定角色或 Agent。
- **修改 Ring 4 (Data)**: **无影响**。仅作为数据变动。

---

## 3. 运营保障 (GovernanceOps)

> 依据 `Standards/GovernanceOps.md` §1 运营保障清单

| #    | 维度     | 声明                                   |
| :--- | :------- | :------------------------------------- |
| O-1  | 执行者   | @GM Patrol                             |
| O-2  | 监督者   | @Prime                                 |
| O-3  | 触发条件 | 文件修改时                             |
| O-4  | 违规后果 | V-3 降级 (拒绝非法层级修改)            |
| O-5  | 资源需求 | 权限校验计算                           |
| O-6  | 权限需求 | 文件系统权限                           |
| O-7  | 过渡方案 | Pre-Genesis: 依靠 git hooks 或人工审查 |
