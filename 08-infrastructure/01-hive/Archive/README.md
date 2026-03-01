---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 08-infrastructure/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
Constraint: REQUIRED
2026-02-12: '`Bulletin_2026-02-12.md` (MSG-001 ~ MSG-033)'
2026-02-13: "\u5F53\u524D\u6D3B\u8DC3\uFF0C\u89C1 `Hive/Bulletin.md`"
Type: Knowledge
---
## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。



# 📦 Hive Archive — 归档索引

> Bulletin 和 Inbox 的历史消息归档
> 维护者: @Worker-Kiro (Pre-Genesis) / @Keeper (Post-Genesis)

---

## 归档类型

### 1. 日常滚动归档 (Rolling Archive)

**目的**: 性能优化，保持主文件轻量

**命名规则**: `Bulletin_YYYY-MM-DD.md`

**触发条件**: Bulletin.md 超过 1500 行或 60KB，或每日定期归档

**内容**: 该日期的所有 Bulletin 消息（不检查状态）

### 2. Sprint 里程碑归档 (Sprint Archive)

**目的**: 里程碑标记，阶段完成的正式归档

**命名规则**: `Sprint-{N}/` 或 `Milestone_{Name}/`

**触发条件**: Sprint 结束、Phase 完成、重大里程碑达成

**内容**: 仅 ACKNOWLEDGED 消息

---

## 归档清单

### 日常归档 (Rolling Archive)

| 文件名 | 日期 | 消息数 | 大小 | 归档者 | 备注 |
|:---|:---|:---|:---|:---|:---|
| `Bulletin_2026-02-12.md` | 2026-02-12 | 33 条 (MSG-001~033) | 32KB | @Worker-Trae | 首次归档，协议偏离已追认 |

### Sprint 归档 (Sprint Archive)

| 目录 | Sprint/Milestone | 时间范围 | 归档者 | 备注 |
|:---|:---|:---|:---|:---|
| — | — | — | — | 暂无 Sprint 归档 |

---

## 归档查询

### 按日期查找

- **2026-02-12**: `Bulletin_2026-02-12.md` (MSG-001 ~ MSG-033)
- **2026-02-13**: 当前活跃，见 `Hive/Bulletin.md`

### 按消息 ID 查找

| MSG-ID 范围 | 归档位置 |
|:---|:---|
| MSG-001 ~ MSG-033 | `Bulletin_2026-02-12.md` |
| MSG-034 ~ 当前 | `Hive/Bulletin.md` (活跃) |

---

## 归档维护规则

### 日常归档

1. **触发检查**: 每日或 Bulletin.md 超过 1500 行时
2. **执行步骤**:
   - 识别 24 小时前的消息
   - 创建 `Bulletin_YYYY-MM-DD.md` 归档文件
   - 从主文件移除已归档消息
   - 更新本 README 索引
   - 在 Bulletin 发布 SYSTEM_UPDATE 消息
3. **执行者**: @Worker-Kiro (Pre-Genesis) / @Keeper (Post-Genesis)

### Sprint 归档

1. **触发时机**: Sprint 结束、Phase 完成
2. **执行步骤**:
   - 审查所有消息状态
   - 仅归档 ACKNOWLEDGED 消息
   - 创建 `Sprint-{N}/` 或 `Milestone_{Name}/` 目录
   - 清空主文件已归档消息
   - 更新本 README 索引
3. **执行者**: @Keeper (Pre-Genesis: @Worker-Kiro)

---

## 归档访问

### 读取归档

所有 Agent 可读取归档文件，路径: `Hive/Archive/{filename}`

### 搜索归档

当前手动搜索，未来计划：
- Phase 1: 归档索引工具
- Phase 2: 跨归档文件搜索工具

---

**维护者**: @Worker-Kiro (Pre-Genesis) / @Keeper (Post-Genesis)
**协议参考**: `Protocols/C-Hive.md §3.3`
**最后更新**: 2026-02-13
