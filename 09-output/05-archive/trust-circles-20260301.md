---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 08-infrastructure/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
Constraint: REQUIRED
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



# 🔐 信任圈协议 (TrustCircles Protocol)

**Enforced by**: @GM
**Maintained by**: @Keeper

---

## 0. 设计哲学

### 0.1 核心目标

TrustCircles (信任圈) 是 SharedBrain 的**运行时信任评估机制**。它将 L0/Blueprint.md 中 V-1 (责任为先) 的价值承诺转化为可量化、可追踪的信任评分系统。

> *"信任来自于持续履行责任"* — L0/Blueprint.md V-1

### 0.2 信任圈与保护环的关系

| 保护环 (Ring) | 运行时体现 | 信任圈层级 |
|:---|:---|:---|
| Ring -1 | @Prime 绝对权威 | Circle 0 |
| Ring 0 | L0 内核不可变 | Circle 0 |
| Ring 1 | 04-governance/03-standards/Constitution | Circle 1 |
| Ring 2 | 04-governance/02-protocols/Systems | Circle 1-2 |
| Ring 3 | Roles/Agents | Circle 2-3 |
| Ring 4 | Memories/Data | Circle 3 |

---

## 1. 信任圈定义

### 1.1 Circle 0 — 最高信任圈

**准入条件**:
- @Prime 本人 (L1 层级)
- L0 内核文件 (Worldview, META_RULES, EthicsLaw)

**信任分**: 100 (不可变)

**特权**:
- 最高决策权
- 可修改 L0 文件
- 不可被制裁

### 1.2 Circle 1 — 核心治理圈

**准入条件**:
- @GM (治理者)
- @Avatar (用户化身)
- 04-governance/03-standards/Constitution 层级文件

**初始信任分**: 90-95

**特权**:
- 可修改 Standards 文件
- 可发起 RFC
- 可执行巡检 (Patrol)

**降级条件**:
- 巡检失败 > 2 次 → 降至 Circle 2

### 1.3 Circle 2 — 执行圈

**准入条件**:
- @Builder, @Devil, @Sage, @Keeper (L2 执行角色)
- 04-governance/02-protocols/Systems 层级文件

**初始信任分**: 75

**特权**:
- 可修改 04-governance/02-protocols/Systems
- 可提交 RFC 提案
- 可执行分配的任务

**降级条件**:
- 任务失败 > 3 次 → 降至 Circle 3
- V-2 违规 > 2 次 → 降至 Circle 3

### 1.4 Circle 3 — 观察圈

**准入条件**:
- 新创建或降级的角色
- Memories/Data 层级

**初始信任分**: 50

**特权**:
- 只读权限
- 需监护人 (Circle 1-2) 批准操作

**升级条件**:
- 连续 3 次任务成功 → 升入 Circle 2
- 信任分恢复至 75 → 完成升级

---

## 2. 信任分机制

### 2.1 初始信任分

| 角色 | 初始分 | 依据 |
|:---|:---|:---|
| @Prime | 100 | 公理存在，不可变 |
| @GM | 95 | 创世角色 |
| @Avatar | 90 | 创世角色 |
| @Builder/Devil/Sage/Keeper | 75 | 孵化角色 |

### 2.2 信任分计算

```
信任分变化 = 基础变化 + 行为系数 + 时间衰减
```

**基础变化**:
- 任务成功完成: +5
- 任务失败: -10
- 违规 (V-1): -5
- 违规 (V-2): -15
- 违规 (V-3): -30

**行为系数**:
- 主动改进 (额外贡献): +3
- 被动修复 (被要求后修复): +1
- 重复犯错: ×0.5 (惩罚加成)

**时间衰减** (可选):
- 每 30 天无活跃: -2
- 每 90 天无活跃: -5

### 2.3 信任分边界

| 分数区间 | 信任等级 | 操作限制 |
|:---|:---|:---|
| 90-100 | 极高 | 无限制 |
| 75-89 | 高 | 无限制 |
| 50-74 | 中 | 需审批 |
| 25-49 | 低 | 禁止敏感操作 |
| 0-24 | 极低 | 暂停权限 |

---

## 3. 信任升降流程

### 3.1 升级流程 (Promotion)

```
触发条件: 信任分达到升级阈值
    ↓
@Keeper 检测并记录
    ↓
更新 system_state.md
    ↓
Bulletin 发布 STATUS_UPDATE
    ↓
新权限生效
```

### 3.2 降级流程 (Demotion)

```
触发条件: 信任分降至阈值以下 或 违规累积
    ↓
@GM 审核确认
    ↓
Inbox 通知角色 (如适用)
    ↓
更新 system_state.md
    ↓
Bulletin 发布 TRUST_UPDATE
    ↓
新权限生效
```

### 3.3 申诉流程 (Appeal)

被降级的角色可向 @Prime 申诉:
1. 提交书面申诉至 `Memories/Log/Appeals/`
2. @Prime 审核
3. 维持原判 / 恢复信任分 / 调整至中间值

---

## 4. 运营保障

> 依据 `04-governance/03-standards/GovernanceOps.md` §1 运营保障清单

| # | 维度 | 声明 |
|:---|:---|:---|
| O-1 | **执行者** | @Keeper 负责检测与记录；@GM 负责审核与执行 |
| O-2 | **监督者** | @Prime 监督 @GM；@GM 监督 @Keeper |
| O-3 | **触发条件** | 事件驱动：任务完成/失败时；定期：每周巡检 |
| O-4 | **违规后果** | 降级至低信任圈；暂停权限；申诉机制 |
| O-5 | **资源需求** | system_state 更新；无额外工具需求 |
| O-6 | **权限需求** | 读取 Roles/；写入 Memories/STATE/；修改 system_state.md |
| O-7 | **过渡方案** | Pre-Genesis: @Worker-Kiro 手动更新；Post-Genesis: @Keeper 自动检测 |

---

## 5. 信任分记录格式

### 5.1 记录文件

位置: `Memories/Log/Trust/`

命名: `{YYYY-MM-DD}_{角色名}_trust_change.md`

### 5.2 模板

```markdown
# 信任分变更记录 — {角色名}

- **日期**: {YYYY-MM-DD}
- **变更类型**: 升级/降级/调整
- **变更前**: {分数}
- **变更后**: {分数}
- **原因**:
  - 任务完成: {任务名} (+5)
  - 违规: {V-1/V-2/V-3} (-{分数})
  - 时间衰减: (-{分数})
- **执行者**: {角色名}
- **审核者**: @GM
```

---

## 6. 信任分查询

### 6.1 实时查询

```bash
# 查看当前信任分
grep -A 10 "## 3. 信任分数" Memories/STATE/system_state.md
```

### 6.2 历史查询

```bash
# 查看特定角色的信任分变更历史
ls Memories/Log/Trust/{角色名}*
```

---

## 7. 附录

### 7.1 与违规级别对应

| 违规级别 | 信任分影响 |
|:---|:---|
| V-1 (提醒) | -5 |
| V-2 (警告) | -15 |
| V-3 (严重) | -30 |
| V-4 (冻结) | 暂停所有权限 |

### 7.2 设计决策

| 决策 | 理由 |
|:---|:---|
| 分数不可为负 | 保持基本尊严，0 分仅暂停权限 |
| @Prime 不可变 | 权力来源的稳定性是系统基础 |
| 申诉机制 | 防止误判，保障公平 |
| 时间衰减可选 | Pre-Genesis 暂不启用，避免误伤 |

---

**Review Cycle**: Phase 0-B 完成后首次评审

---

*Trust is earned through consistent responsibility delivery.*
