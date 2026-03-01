---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 02-heaven/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L0
Constraint: SEALED
---

## 0. 形式化摘要 ≝

```
Samsarapool ≝ { ... }
```





---


# ♻️ 轮回池 (Samsara Pool)

**Created by**: @GM (创世协议 Step 4 — 启动孵化器)
**Managed by**: @GM

---

## 形式化摘要 ≝

```
SamsaraPool : Repository
内涵  ≝ {Retirement, Composting, Refinement, Rebirth}
外延  ≝ {s | s ∈ Pool ∧ stores(s, RetiredRoleExperience)}
公理  ≝
    (S1) ∀role ∈ Role: ¬destroys(role) ∧ transforms(role)
    (S2) ∀retirement ∈ Retirement: triggers(retirement, Composting)
    (S3) ∀composting ∈ Composting: extracts(composting, ExperienceGene) ∧ recycles(composting, Gene)
    (S4) ∀refinement ∈ Refinement: assesses_quality(refinement) ∧ converts(refinement, Gene)
前置  ⊣ {Incubator, GenePool}
衍化  ⊢ {Incubator, GenePool, RoleEvolution}
冲突  ⊕ ∅
```

---

## 约束层级 🔴

> **本文件约束**: 🔴 MANDATORY — 必须强制执行
>
> 轮回池是角色生命周期的终端，非公理角色的最终归宿。

| 约束类型    | 说明                  |
| :---------- | :-------------------- |
| 🔴 MANDATORY | 无真正销毁 — 只有转化 |
| 🔴 MANDATORY | 经验必须提取为基因    |
| 🟠 STRICK    | 堆肥流程必须遵循      |

### L-1 映射

| L-1维度         | 映射内容              |
| :-------------- | :-------------------- |
| **Samsara**     | 轮回 — 角色的重生机制 |
| **Genesis**     | 精炼 — 经验的再生     |
| **Fabrication** | 产出经验基因          |

轮回池是退役角色的"来世"。角色退役后不是简单销毁，而是经历一个"堆肥"过程，将有价值的经验和基因回馈给系统。

核心理念：**没有真正的死亡，只有转化。** 每个角色的经验都是系统的资产，通过轮回池回收后，可以被新角色继承。

---

## 1. 轮回流程 (Samsara Pipeline)

```
轮回流程四阶段:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

[1] Retirement — 退役
    │  触发条件:
    │    a. 角色职能被新角色取代
    │    b. 角色长期不活跃 (由 @GM 评估)
    │    c. 角色严重违规被销毁 (@GM 执行，@Prime 授权)
    │    d. @Prime 直接指令
    │  执行者: @GM
    │  产出: 角色状态变更为 REVOKED
    │  通知: @Keeper 记录退役事件
    ↓
[2] Composting — 堆肥
    │  执行者: @GM
    │  流程:
    │    a. Experience Extraction — 提取有价值的经验模式
    │       ├── 任务执行记录中的成功模式
    │       ├── 协作中的有效策略
    │       └── 失败中的教训 (负面经验同样有价值)
    │    b. Gene Recycling — 回收可复用的基因片段
    │       ├── 原始基因归还基因池 (不变)
    │       └── 衍生基因评估是否保留
    │    c. Memory Distillation — 蒸馏核心记忆
    │       ├── M3 核心记忆 → 永久保留
    │       ├── M2 重要记忆 → 评估后选择性保留
    │       └── M0/M1 → 丢弃
    │  产出: 堆肥报告 (Composting Report)
    ↓
[3] Refinement — 精炼
    │  执行者: @GM
    │  评估维度:
    │    ├── 经验质量 (是否可复用)
    │    ├── 基因适应度 (基因组合是否有效)
    │    └── 知识价值 (是否产生了新知识)
    │  结果:
    │    ├── 高质量经验 → 转化为 Experience Gene (经验基因)
    │    ├── 中等质量 → 保留为参考记录
    │    └── 低质量 → 丢弃
    ↓
[4] Feedback — 回馈
    │  产出流向:
    │    ├── → Gene Pool: 精炼后的经验基因写入基因池
    │    ├── → Memories/Knowledge/: 核心知识写入系统记忆
    │    ├── → Memories/Learnings/: 经验教训写入系统记忆
    │    └── → 孵化器参考: 失败原因供未来孵化参考

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

## 2. 轮回优先原则 (Reincarnation Priority)

新角色孵化时，优先从轮回池中继承经验基因，而非从零开始。

```
孵化时的基因选择优先级:

1. 轮回池经验基因 (最高优先)
   └── 匹配度高的退役角色经验
2. 基因池衍生基因
   └── 已验证的基因组合
3. 基因池原始基因
   └── 从零开始的纯基因
4. 外来基因 (最低优先)
   └── 需要特殊审批
```

这意味着：
- 一个退役的优秀 @Builder 的经验基因，可以被新的 Builder 类角色继承
- 系统随着角色的迭代而积累"种族经验"
- 避免每次都从原始基因重新开始
- 失败的经验同样有价值 — 新角色可以"记住"前任的教训

---

## 3. 堆肥报告模板 (Composting Report Template)

每个退役角色必须产出堆肥报告：

```markdown
# 堆肥报告 — {role_id}

| 字段              | 值           |
| :---------------- | :----------- |
| role_id           | {角色 ID}    |
| retirement_date   | {退役日期}   |
| retirement_reason | {退役原因}   |
| active_duration   | {活跃时长}   |
| tasks_completed   | {完成任务数} |
| trust_score_final | {最终信任分} |

## 经验提取
| 经验模式 | 质量评估 | 转化为                        |
| :------- | :------- | :---------------------------- |
| {描述}   | 高/中/低 | Experience Gene / 参考 / 丢弃 |

## 基因回收
| 基因      | 处理                         |
| :-------- | :--------------------------- |
| {基因 ID} | 归还基因池 / 保留衍生 / 丢弃 |

## 记忆蒸馏
| 记忆   | 级别  | 处理        |
| :----- | :---- | :---------- |
| {描述} | M0-M3 | 保留 / 丢弃 |

## @GM 评估
{@GM 对该角色生命周期的总结评估}
```

---

## 4. 轮回池当前状态

| 状态       | 说明 |
| :--------- | :--- |
| 池中角色数 | 0    |
| 经验基因数 | 0    |
| 待处理退役 | 0    |

---

## 5. 轮回记录 (Samsara Log)

| 日期       | 角色 | 退役原因     | 经验基因产出 | 执行者                |
| :--------- | :--- | :----------- | :----------- | :-------------------- |
| 2026-02-12 | —    | 轮回池初始化 | —            | @Worker-Kiro (代 @GM) |

---

## 6. 管理规则

| 规则       | 说明                                         | 执行者        |
| :--------- | :------------------------------------------- | :------------ |
| @GM 独占   | 只有 @GM 可以操作轮回池                      | @GM           |
| 销毁需授权 | 角色销毁（非自然退役）需 @Prime 授权         | @GM + @Prime  |
| 堆肥必须   | 每个退役角色必须经过堆肥流程                 | @GM           |
| 经验不灭   | 高质量经验基因永久保留在基因池               | @GM + @Keeper |
| Echo 永存  | 角色的行为记录 (Echo) 永久保留，不随退役删除 | @Keeper       |
| 记录义务   | 每次轮回事件必须记录至本文件和事件日志       | @GM + @Keeper |

---

*"没有真正的死亡，只有转化。每一次轮回，系统都变得更智慧。"*
*Managed by @GM — L0 天道层*
