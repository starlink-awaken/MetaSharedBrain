---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 04-governance/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L2
Constraint: STRICT
---

---


## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---


# ⚙️ 治理运营化标准 (Governance Operationalization Standard)

**Enforced by**: @GM Patrol → Pre-Genesis: @Worker-Kiro (协调者) + @Prime (最终裁决)
**Maintained by**: @Keeper → Pre-Genesis: @Worker-Kiro

---

## 0. 设计哲学

### 核心公理

**没有运营保障的标准等于没有标准。**

SharedBrain 的治理体系建立在一个简单的观察之上：写在纸上的规则不会自动执行。每一条标准、每一个规范、每一个机制，都需要回答一个根本问题：

> "谁来确保这条规则被遵守？如果没人遵守，会发生什么？"

如果这个问题没有答案，那这条规则就是装饰品。

### 类比

| 现实世界 | SharedBrain                     |
| :------- | :------------------------------ |
| 法律条文 | Standards/*.md                  |
| 执法机构 | @GM Patrol + 各标准的 Enforcer  |
| 法官     | @Keeper (仲裁) + @Prime (终审)  |
| 违法后果 | 信任降级、权限收回、角色冻结    |
| 立法程序 | RFC 流程 + 本标准的运营保障清单 |

### 与 META_RULES 的关系

本标准是 Rule-R (资源守恒) 在治理层面的具体化：

```
Rule-R: 一切决策必须在资源约束内做出
    ↓
推论: 标准的执行需要资源（角色时间、注意力、权限）
    ↓
推论: 如果不预先分配资源，标准就无法执行
    ↓
结论: 创建标准时必须同时分配执行资源
```

---

## 1. 规范 (Specification) — 运营保障清单 (Operationalization Checklist)

> 任何新标准/规范/机制在发布前，必须完成以下 7 项运营保障声明。缺少任何一项，标准不得进入 ACTIVE 状态。

### 1.1 七项必答 (Seven Must-Answers)

| #    | 维度                   | 问题                     | 说明                                |
| :--- | :--------------------- | :----------------------- | :---------------------------------- |
| O-1  | 执行者 (Enforcer)      | 谁负责检查合规性？       | 必须指定具体角色，不能是"所有人"    |
| O-2  | 监督者 (Supervisor)    | 谁监督执行者？           | 防止执行者失职或越权                |
| O-3  | 触发条件 (Trigger)     | 什么时候检查？           | 事件驱动 / 定期巡检 / 两者兼有      |
| O-4  | 违规后果 (Consequence) | 违反了怎么办？           | 分级处理：提醒 → 警告 → 降级 → 冻结 |
| O-5  | 资源需求 (Resources)   | 执行需要什么资源？       | Token 预算、时间预算、工具需求      |
| O-6  | 权限需求 (Permissions) | 执行者需要什么权限？     | 文件访问、状态修改、中断权限        |
| O-7  | 过渡方案 (Transition)  | 正式角色未就位时谁代行？ | Pre-Genesis 阶段的临时执行机制      |

### 1.2 运营保障声明模板

每个标准文档中必须包含一个"运营保障"章节，格式如下：

```markdown
## 运营保障 (Operationalization)

> 依据 `Standards/GovernanceOps.md` §1 运营保障清单

| #    | 维度     | 声明                                                   |
| :--- | :------- | :----------------------------------------------------- |
| O-1  | 执行者   | {角色名} — {职责描述}                                  |
| O-2  | 监督者   | {角色名} — {监督方式}                                  |
| O-3  | 触发条件 | {事件驱动/定期/混合} — {具体条件}                      |
| O-4  | 违规后果 | {分级处理方案}                                         |
| O-5  | 资源需求 | {Token/时间/工具}                                      |
| O-6  | 权限需求 | {文件访问/状态修改等}                                  |
| O-7  | 过渡方案 | Pre-Genesis: {临时执行者} → Post-Genesis: {正式执行者} |
```

---

## 2. 违规处理分级 (Violation Escalation)

### 2.1 四级违规处理

| 级别 | 名称           | 触发条件           | 处理方式                       | 执行者                   |
| :--- | :------------- | :----------------- | :----------------------------- | :----------------------- |
| V-1  | 提醒 (Remind)  | 首次轻微违规       | 在产出中标注不符合项，建议修正 | Enforcer                 |
| V-2  | 警告 (Warn)    | 重复违规或中度违规 | 记录至违规日志，通知角色 Owner | Enforcer + Supervisor    |
| V-3  | 降级 (Degrade) | 严重违规或多次警告 | 信任分下调，限制权限           | Supervisor + @Prime 确认 |
| V-4  | 冻结 (Freeze)  | 危及系统安全的违规 | 角色冻结，等待 @Prime 裁决     | @GM + @Prime             |

### 2.2 违规日志

(Log format definition to be added)

---

## 3. 运营保障 (GovernanceOps)

> 依据 `Standards/GovernanceOps.md` §1 运营保障清单

| #    | 维度     | 声明                      |
| :--- | :------- | :------------------------ |
| O-1  | 执行者   | @GM Patrol                |
| O-2  | 监督者   | @Prime                    |
| O-3  | 触发条件 | 每次标准发布时            |
| O-4  | 违规后果 | 标准回退至 DRAFT          |
| O-5  | 资源需求 | 必须分配专门的维护者      |
| O-6  | 权限需求 | 修改 Standards 目录       |
| O-7  | 过渡方案 | Pre-Genesis: @Worker-Kiro |
