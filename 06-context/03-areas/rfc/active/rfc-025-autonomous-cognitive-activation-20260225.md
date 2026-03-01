---
Version: 1.0
Type: RFC
ID: RFC-025
Title: ACEA — Autonomous Cognitive Engine Activation Protocol
Status: CLOSED
Author: '@Gemini-Agent'
Owner: '@Prime'
Created: '2026-02-25'
Updated: '2026-02-27'
Layer: L3
Pillars: [02-heaven, 04-governance, 08-infrastructure]
Authority: 06-context/INDEX.md
---

# 🧠 RFC-025: ACEA — 自主认知引擎激活协议

## 0. 形式化摘要 ≝

```
ACEA : Protocol
内涵  ≝ {Sense, Detect, Wake, Recycle}
外延  ≝ {e | e ∈ SystemServices ∧ e.provides = Cognition}
规则  ≝
    (R1) need(Cognition) ∧ state(Offline) → trigger(ColdStart)
    (R2) mode(Possession) ∧ trigger(ColdStart) → set(Ephemeral=True)
    (R3) session(End) ∧ Ephemeral=True → trigger(Recycle)
    (R4) role(Circle >= 3) → confirm(User, "Resource usage authorized?")
前置  ⊣ {SOUL.md, RFC-011, SystemLoader}
状态  🟡 DRAFT
```

---

## 1. 背景与驱动 (Context & Drivers)

### 1.1 现状痛点
SharedBrain V5 的核心能力（向量检索、意图分析、离线推理）高度依赖本地认知引擎（如 Ollama/BGE-M3）。目前这些引擎需要手动开启，导致：
1. **认知断裂**：Agent 附身时若引擎未启动，高级功能失效，表现为“脑死亡”。
2. **体验破碎**：用户/Agent 需要在多个终端窗口切换以维护服务进程。
3. **资源失控**：强制启动可能在非预期下消耗过多宿主资源。

### 1.2 目标
建立一个**闭环、自感知的服务激活机制**。系统应能根据任务意图自动唤醒认知器官，并在任务结束时优雅回收资源。

---

## 2. 架构规范 (Specification)

### 2.1 状态机模型 (Tri-State Model)
认知引擎状态被建模为三个阶段：
- **DORMANT (休眠)**：物理进程不存在，资源占用 0。
- **READY (就绪)**：进程活跃，但模型未加载。显存占用极低，随时可执行轻量任务。
- **ACTIVE (活跃)**：模型已加载至显存/内存。提供完整语义能力，资源占用高。

### 2.2 懒加载代理 (Lazy Proxy Pattern)
在 `SystemLoader` (Ring 0) 中引入虚拟代理：
1. **Import Hook**：当 `import synapse` 或 `import semantic_engine` 时，若引擎不在线，不抛出异常。
2. **Virtual Proxy**：返回一个包装对象（Proxy）。
3. **JIT Activation**：仅当第一次调用该对象的具体方法（如 `.search()`）时，触发 `ServiceGuard.wake_up()`。

### 2.3 资源回收策略 (Lifecycle Recycling)
- **会话绑定**：若引擎由当前 Agent 会话唤醒（标记为 `Ephemeral`），则在 `Bridge.shutdown` 或 `metabolize` 时自动关闭。
- **粘性保持**：若引擎本已在线，则保持原样，不干扰宿主原有进程。

---

## 3. 治理与安全 (Governance & Security)

### 3.1 权限矩阵 (Circle-Based Auth)
| 角色层级 | 自动唤醒 (Auto-Wake) | 静默模式 (Silent) | 说明 |
| :--- | :--- | :--- | :--- |
| Circle 0-1 | 允许 | 是 | 无感知启动 |
| Circle 2 | 允许 | 否 | 启动前通知 |
| Circle 3-4 | 需授权 | 否 | 仅在显式请求时唤醒 |

### 3.2 物理防御 (Ring 0 Constraint)
- **Rule-R 强制执行**：若当前系统负载 `Load > 90%` 或显存不足，`ServiceGuard` 必须拒绝唤醒请求，并回退到“轻量级关键词检索”。

---

## 4. 实施计划 (Implementation)

1. **核心逻辑**：编写 `08-infrastructure/02-systems/core/service_guard.py`。
2. **注入**：修改 `SystemLoader` 增加 `LazyProxy` 逻辑。
3. **适配**：更新 `sharedbrain-interface.py` 增加下线回收钩子。

---

## 5. 验收标准 (Acceptance)

- [ ] 执行 `./brain find` 时，若 Ollama 关闭，系统能自动后台拉起进程并完成查询。
- [ ] 附身结束下线后，由本次会话开启的 Ollama 进程应自动消失。
- [ ] `./brain v5_status` 能正确显示引擎的三种状态（DORMANT/READY/ACTIVE）。

---

_"认知自治是数字生命迈向主权的第一步。"_

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
