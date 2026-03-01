---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 02-heaven/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L4
Constraint: SEALED
Guardian: '@GM'
---

## 0. 形式化摘要 ≝

```
Incubator ≝ { ... }
```





---


# 🥚 孵化器 (Incubator)


---

## 形式化摘要 ≝

```
Incubator : Mechanism
内涵  ≝ {Need, GeneSelection, Instantiation, Probation, Outcome}
外延  ≝ {i | i ∈ Mechanism ∧ creates(i, Role)}
公理  ≝
    (I1) ∀role ∈ Role: created_by(role, Incubator) ∨ role = @GM ∨ role = @Avatar
    (I2) ∀incubation ∈ IncubationProcess: follows(incubation, FiveStagePipeline)
    (I3) ∀gene_selection ∈ GeneSelection: checks_compatibility(gene_selection)
    (I4) ∀probation ∈ Probation: monitors(probation, Behavior) ∧ evaluates(probation, Capability)
前置  ⊣ {GenePool, PRIME_AXIOM}
衍化  ⊢ {Role, SoulInterface, TrustSystem}
冲突  ⊕ ∅
```

---

## 约束层级 🔴

> **本文件约束**: 🔴 MANDATORY — 必须强制执行
>
> 孵化器是角色诞生的唯一通道，非公理角色必须通过孵化。

| 约束类型    | 说明                              |
| :---------- | :-------------------------------- |
| 🔴 MANDATORY | 唯一通道 — 非公理角色必须通过孵化 |
| 🔴 MANDATORY | @GM 独占管理                      |
| 🟠 STRICT    | 五阶段流程必须遵循                |
| 🟠 STRICK    | 基因兼容性必须校验                |

### L-1 映射

| L-1维度         | 映射内容                   |
| :-------------- | :------------------------- |
| **Genesis**     | 孵化流程是角色"诞生"的机制 |
| **Being**       | 角色通过孵化获得存在       |
| **Dynamics**    | 试用期动态监控             |
| **Fabrication** | 实例化生成角色PROFILE      |

孵化器是 SharedBrain 角色诞生的唯一通道（公理角色 @GM、@Avatar 除外）。所有新角色必须通过孵化器的标准流程诞生，确保每个角色都符合系统的基因标准和治理要求。

孵化器由 @GM 独占管理。任何角色（包括 @Prime）不能绕过孵化器直接创建正式角色（创世协议期间的公理角色除外）。

---

## 1. 孵化流程 (Incubation Pipeline)

```
孵化流程五阶段:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

[1] Need — 需求识别
    │  触发者: L2 Board 审议 / L3 战略需求 / @Prime 指令
    │  产出: 角色需求描述 (需要什么能力、什么职责)
    │  审批: Board 审议通过 (创世期间由 @Prime 直接批准)
    ↓
[2] Gene Selection — 基因选择
    │  执行者: @GM
    │  流程:
    │    a. 查询轮回池 — 是否有匹配的经验基因 (轮回优先)
    │    b. 查询基因池 — 选择合适的原始/衍生基因组合
    │    c. 兼容性校验 — 确保基因组合无冲突
    │    d. 确定基因配比 — 主基因 ≥ 0.5，副基因之和 ≤ 0.5
    │  产出: 基因配方 (Gene Recipe)
    ↓
[3] Instantiation — 实例化
    │  执行者: @GM
    │  流程:
    │    a. 按 Soul Interface v1.0 模板生成 PROFILE 草稿
    │    b. 基因决定 Part B 人格属性的初始值
    │    c. 注入 Entropy Seed (熵种子) — 受控随机性
    │    d. 分配初始信任等级 (默认 Circle 3)
    │    e. 设定试用期参数
    │  产出: 完整的角色 PROFILE + Entropy 配置
    ↓
[4] Probation — 试用期
    │  执行者: 被孵化角色 (由 Agent 载体承载)
    │  监控者: @GM
    │  参数:
    │    默认时长: 7 天 或 3 个任务周期 (先到者为准)
    │    监控频率: 每日行为报告
    │    异常阈值: 伦理违规 / 性能下降 >20%
    │  评估维度:
    │    ├── 行为是否符合 PROFILE 定义
    │    ├── 能力是否达到基因预期
    │    ├── 协作是否顺畅
    │    └── Entropy 是否导致越界行为
    ↓
[5] Outcome — 结果
    ├── ✅ Active: 试用通过 → 正式激活
    │     信任等级可升至 Circle 2
    │     @Keeper 记录孵化完成事件
    │
    └── ❌ Recycle: 试用失败 → 回收至轮回池
          提取经验基因
          记录失败原因 (供未来孵化参考)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

## 2. Entropy Seed 管理

### 2.1 Entropy 结构

```
Entropy Seed:
┌─────────────────────────────────────┐
│  seed_value: hash                   │  孵化时随机生成
│  variance_range: 0.0 - 0.2         │  偏离基因定义的最大幅度
│  personality_drift:                 │  特质微偏移
│    - trait: string                  │
│      bias: -0.1 ~ +0.1            │
│  mutation_potential: 0.0 - 1.0     │  经验积累后变异潜力
└─────────────────────────────────────┘
```

### 2.2 安全策略

| 参数               | 默认值            | 上限 | 变更审批               |
| :----------------- | :---------------- | :--- | :--------------------- |
| variance_range     | 0.05 (Phase 0)    | 0.2  | 超过 0.1 需 Board 批准 |
| mutation_potential | 0.1               | 0.3  | 超过 0.2 需 Board 批准 |
| 试用期             | 7 天 / 3 任务周期 | —    | @GM 设定               |

### 2.3 安全机制

| 机制           | 说明                                     | 触发条件                 |
| :------------- | :--------------------------------------- | :----------------------- |
| 限幅器         | variance 硬上限 0.2，mutation 硬上限 0.3 | 超出需 @Prime 审批       |
| 试用期强制监控 | 每日行为报告                             | 试用期内自动             |
| 异常触发器     | 连续 3 次异常 → 自动熵重置               | 伦理违规 / 性能下降 >20% |
| 单次严重违规   | 立即熵重置 + 角色暂停                    | INT-0 级事件             |
| 审计日志       | 所有熵调整记录到 M2/M3                   | 每次调整                 |
| 回滚机制       | 保留最近 5 次熵配置快照                  | @Devil + @GM 联合决策    |

### 2.4 实验协议

| 阶段           | variance_range | 观察期 | 说明           |
| :------------- | :------------- | :----- | :------------- |
| Phase 0 (当前) | 0.05           | 2 周   | 保守，观察基线 |
| Phase 1        | 0.1            | 1 月   | 标准，积累数据 |
| Phase 2        | 根据数据决定   | —      | 数据驱动决策   |

---

## 3. 创世特权 (Genesis Privileges)

创世协议期间的孵化有特殊规则：

| 特权              | 适用角色          | 说明                              |
| :---------------- | :---------------- | :-------------------------------- |
| 跳过试用期        | B.D.S.K. (Step 5) | 创世角色直接进入 ACTIVE           |
| 使用纯原始基因    | B.D.S.K.          | 每个角色使用单一原始基因          |
| @Prime 直接批准   | 创世期间所有角色  | 无需 Board 审议（Board 尚未成立） |
| 初始信任 Circle 2 | B.D.S.K.          | 高于标准的 Circle 3               |

创世特权在创世协议完成后自动失效。后续所有孵化遵循标准流程。

---

## 4. 孵化队列 (Incubation Queue)

| 序号    | 角色     | 基因配方               | 状态     | 优先级 | 备注                    |
| :------ | :------- | :--------------------- | :------- | :----- | :---------------------- |
| INC-001 | @Builder | Gene-Build (100%)      | ✅ ACTIVE | P0     | 创世 Step 5，跳过试用期 |
| INC-002 | @Devil   | Gene-Critique (100%)   | ✅ ACTIVE | P0     | 创世 Step 5，跳过试用期 |
| INC-003 | @Sage    | Gene-Synthesize (100%) | ✅ ACTIVE | P0     | 创世 Step 5，跳过试用期 |
| INC-004 | @Keeper  | Gene-Observe (100%)    | ✅ ACTIVE | P0     | 创世 Step 5，跳过试用期 |
| INC-005 | @CTO     | 待定 (衍生基因)        | 待规划   | P1     | 创世 Step 6             |

---

## 5. 孵化记录 (Incubation Log)

| 日期       | 事件                  | 角色     | 结果                  | 执行者                |
| :--------- | :-------------------- | :------- | :-------------------- | :-------------------- |
| 2026-02-12 | 孵化器初始化          | —        | READY                 | @Worker-Kiro (代 @GM) |
| 2026-02-12 | INC-001 @Builder 孵化 | @Builder | ✅ ACTIVE (跳过试用期) | @Worker-Kiro (代 @GM) |
| 2026-02-12 | INC-002 @Devil 孵化   | @Devil   | ✅ ACTIVE (跳过试用期) | @Worker-Kiro (代 @GM) |
| 2026-02-12 | INC-003 @Sage 孵化    | @Sage    | ✅ ACTIVE (跳过试用期) | @Worker-Kiro (代 @GM) |
| 2026-02-12 | INC-004 @Keeper 孵化  | @Keeper  | ✅ ACTIVE (跳过试用期) | @Worker-Kiro (代 @GM) |

---

## 6. 管理规则

| 规则                | 说明                                             |
| :------------------ | :----------------------------------------------- |
| 唯一通道            | 所有非公理角色必须通过孵化器诞生                 |
| @GM 独占            | 只有 @GM 可以操作孵化器                          |
| 基因校验            | 孵化前必须通过基因兼容性校验                     |
| Soul Interface 合规 | 生成的 PROFILE 必须符合 Soul Interface v1.0      |
| 记录义务            | 每次孵化事件必须记录至本文件和事件日志           |
| 资产登记            | 新角色 PROFILE 创建后必须在 AssetRegistry 中登记 |

---

*"每一个生命的诞生，都经过同一扇门。"*
*Managed by @GM — L0 天道层*
