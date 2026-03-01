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

# 🏛️ Constitution — 治理索引

**Last Updated**: 2026-02-12
**Status**: Pre-v2 遗产 + Architecture v2 过渡中
**Maintainer**: @Worker-Kiro (Pre-Genesis)

---

## 当前状态说明

> ⚠️ 本目录的治理文档来自 Architecture v2 之前的旧系统。
> `Charter.md` 是 v1.4 版本，定义了旧的 B.D.S.K. 四角色模型和六协议。
> Architecture v2 Genesis (APPROVED) 引入了 L0-L4 五层架构、Soul Interface、创世协议等新机制。
> 旧宪法内容将在创世完成后 (Phase 0-B) 按 Architecture v2 正式升级。

---

## 文件索引

| 文件                              | 说明                                                | 状态           |
| :-------------------------------- | :-------------------------------------------------- | :------------- |
| `charter.md`                      | 宪法主干 v1.4 — B.D.S.K. 四角色 + 六协议 + 仲裁规则 | Pre-v2，待升级 |
| `amendments.md`                   | 修正案历史记录                                      | ✅ ACTIVE      |
| `amendment-03-agent-governance.md` | Agent 治理框架 — 已生效修正案                       | ✅ ENACTED     |
| `governance-index.md`             | 本索引文件                                          | ✅ ACTIVE      |
| `Drafts/`                         | 修正案草稿和流程                                    | 见下表         |

### Drafts/ 子目录

| 文件                        | 说明                               | 状态        |
| :-------------------------- | :--------------------------------- | :---------- |
| `PROCESS.md`                | 修正案 RFC 流程定义                | ✅ ACTIVE   |
| `ratification-checklist.md` | 批准检查清单                       | ✅ ACTIVE   |
| `Archive/`                  | 已归档的草稿 (Amendment 01, 02 等) | 📦 ARCHIVED |

---

## 治理架构 (Architecture v2)

Architecture v2 定义的五层治理：

| 层级      | 治理主体         | 说明                          |
| :-------- | :--------------- | :---------------------------- |
| L0 天道层 | @GM              | 公理、三观、元规则 — 见 `L0/` |
| L1 愿景层 | @Prime + @Avatar | 使命、愿景、方向              |
| L2 宪法层 | B.D.S.K. 董事会  | 治理规则、协议、仲裁 — 本目录 |
| L3 战略层 | @CTO + @Avatar   | 战略规划、资源分配            |
| L4 执行层 | AI Agents        | 任务执行、协作                |

角色接口标准: `04-governance/03-standards/soul-interface.md`
主架构文档: `06-context/30-areas/rfc/archive/completed/rfc--trinity-os-architecture--20260215.md`

---

## RFC 流程

```
DRAFT → RFC (开放讨论) → COMMITTEE_REVIEW → BOARD_REVIEW → APPROVED/REJECTED → ENACTED
```

详见 `Drafts/PROCESS.md`。

---

## 新 Agent 入门

1. 读 [`SOUL.md`](../../SOUL.md) — 统一入口
2. 读你的 Worker PROFILE — `05-actors/03-workers/@worker-{名字}.md`
3. 读 `07-memory/02-state/system-state.md` — 当前状态
4. 按需读本目录的宪法文件

---

_索引义务：新增宪法文件或修正案时必须更新本文件。_
