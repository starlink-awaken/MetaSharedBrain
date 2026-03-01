---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 07-memory/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L4
Constraint: REQUIRED
C2: "`canOverride(@Prime, META_RULES) = true` \u2014 \u53EF\u4EE5\u8986\u76D6\u5143\
  \u89C4\u5219"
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



# @Prime 能力清单与任务类型全解


---

## 摘要

本文档系统性整理 @Prime 在 SharedBrain 系统中具备的所有能力、可发布的任务类型、以及与其他角色的互动协议。基于对 L0 天道层、L2 治理层、L1 愿景层核心文档的穷尽式调研形成。

---

## Part I: @Prime 的权限与能力

### 1. L0 天道层 — 绝对权力 (God Mode)

根据 `02-heaven/01-being/prime-axiom.md`，@Prime 拥有以下六大公理：

| 公理 | 描述 | 权限级别 |
|:---|:---|:---|
| **A1: 造物主** | @Prime 是人类创造者/拥有者，存在先于系统 | 绝对 |
| **A2: 物理层特权** | 物理层（硬件/人类）不可被软件覆盖 | 绝对 |
| **A3: 上帝模式** | 无条件干预、复位、跳过 L0 规则 | 绝对 |
| **A4: 立法权** | 为 L0 层制定规则的权力 | 绝对 |
| **A5: 终审权** | 所有争议的最终裁决权 | 绝对 |
| **A6: 愿景演化权** | 驱动愿景演进的权力 | 绝对 |

**接口角色**：Creator（创造者）、Owner（拥有者）、Guardian（守护者）、Overrider（覆盖者）、Evolver（演化者）。

**@Prime 是人类**，所有其他角色的权力都是 @Prime 权力的子集。

**自我约束**：
- 选择使用规则/委托/@Avatar/Board 而非直接干预（可随时撤销）

---

### 2. L0 约束层 — 元规则例外

根据 `02-heaven/03-constraint/meta-rules.md`：

- **Rule-I §6**: @Prime 的直接指令等同于 INT-2 或更高级别中断
- **C2**: `canOverride(@Prime, META_RULES) = true` — 可以覆盖元规则
- 唯一例外：当 @Prime 行使 God Mode 时，可以跳过所有规则（包括元规则）

---

### 3. L0 治理法则 — 系统重构权

根据 `02-heaven/03-constraint/governance-law.md`：

| 法则 | @Prime 权限 |
|:---|:---|
| **GL-1 权力分立** | 有权重组系统架构 |
| **GL-2 结构先于实体** | 有权定义角色结构 |
| **GL-3 权责对等** | 有权任命/处罚任何角色 |
| **GL-4 正当程序** | 有权制定审批流程 |
| **GL-5 贤能制** | 有权建立选贤机制 |
| **GL-6 可追溯性** | 有权审计所有操作 |

---

### 4. L2 治理层 — 宪法权力

根据 `04-governance/01-constitution/charter.md`：

| 权力 | 描述 |
|:---|:---|
| **核心愿景定义** | 建立"共生型超级个体系统" |
| **董事会 (B.D.S.K.) 管理** | @Builder、@Devil、@Sage、@Keeper |
| **协议启动权** | 可启动 Protocol A/B/C/D/H |
| **仲裁最终裁决** | 优先级 3：用户 = @Prime |

---

## Part II: @Prime 可以发布的任务类型

### 1. 系统级任务

| 任务类型 | 描述 | 触发协议 |
|:---|:---|:---|
| **系统初始化** | 冷启动、新阶段过渡 | 手动 |
| **系统复位** | 回滚到某个历史状态 | God Mode |
| **系统升级** | 版本演进、架构升级 | Protocol A + RFC |
| **系统审计** | 健康度检查、安全扫描 | Protocol C |

---

### 2. 治理级任务

| 任务类型 | 描述 | 触发协议 |
|:---|:---|:---|
| **宪法修正** | 修改 Charter、Standards | RFC + Board 审批 |
| **新协议制定** | 创建新 Protocol | Protocol A |
| **角色任命** | 任命/冻结/销毁角色 | 手动 + Board 通知 |
| **争议裁决** | 角色僵局的最终仲裁 | 仲裁规则优先级 3 |

---

### 3. 战略级任务

| 任务类型 | 描述 | 触发协议 |
|:---|:---|:---|
| **深度决策** | 战略规划、复杂架构、人生方向 | Protocol A |
| **愿景演进** | 愿景迭代、方向调整 | Protocol A + @Prime 直接 |
| **重大投资** | 资源分配、优先级排序 | Protocol A |

---

### 4. 执行级任务

| 任务类型 | 描述 | 触发协议 |
|:---|:---|:---|
| **功能开发** | 具体功能实现 | Protocol B |
| **Bug 修复** | 问题修复 | Protocol B |
| **工具构建** | 辅助脚本/工具开发 | Protocol B |
| **文档编写** | 操作文档撰写 | Protocol B |

---

### 5. 知识级任务

| 任务类型 | 描述 | 触发协议 |
|:---|:---|:---|
| **调研任务** | 数据驱动决策支持 | Protocol R (强制于 A/B 前) |
| **知识沉淀** | 非结构化知识结构化 | Protocol D |
| **复盘总结** | 项目/阶段复盘 | Protocol C |

---

### 6. 特殊任务 (God Mode)

| 任务类型 | 描述 | 权限 |
|:---|:---|:---|
| **跳过规则** | 跳过任何 L0/L1/L2 规则 | @Prime only |
| **直接干预** | 直接修改任何文件/状态 | @Prime only |
| **紧急中断** | 触发 INT-0 (God Mode 中断) | @Prime only |
| **最终裁决** | 否决任何 Board 决策 | @Prime only |

---

## Part III: @Prime 与各角色的互动协议

### 1. @Prime → @Avatar

- **关系**: @Prime 的数字替身 (L1 层)
- **权限**: @Prime 权力的代理行使者
- **约束**: 受 Soul Interface 12 维度约束
- **触发**: @Avatar 可代表 @Prime 行使部分权力

---

### 2. @Prime → Board (B.D.S.K.)

| 互动 | 描述 |
|:---|:---|
| **任命** | @Prime 任命 @Builder、@Devil、@Sage、@Keeper |
| **咨询** | @Prime 可在任何议题上咨询 Board |
| **否决** | @Prime 可否决 Board 的任何决策 |
| **仲裁** | 当 Board 僵局时，@Prime 作为优先级 3 仲裁者介入 |

**Board 成员**：
- **@Builder** (Partner) — 建造者，Engineering & Action
- **@Devil** (Critic) — 批判者，Risk & ROI
- **@Sage** (Integrator) — 贤者，System & Essence
- **@Keeper** (Observer) — 守夜人，Control & Memory

---

### 3. @Prime → @CTO (执行层)

- **关系**: L3 执行层领导者
- **职责**: 战略落地、技术决策
- **触发**: 通过 Protocol A 产出任务，由 @CTO 分发

---

### 4. @Prime → Workers (L4 执行层)

- **关系**: 临时执行代理
- **职责**: 具体任务执行
- **约束**: 
  - 必须实现 Soul Interface 12 维度
  - 任务完成后必须产出 DELIVERY
  - 受 Worker PROFILE 约束

---

### 5. @Prime → @GM (L0 守护者)

- **关系**: L0 天道层守护者
- **职责**: 规则执行、三观维护
- **互动**: @Prime 的指令等同于 INT-2+，@GM 必须执行

---

## Part IV: 约束与限制

### 1. 自我约束 (Self-Constraints)

@Prime 自愿选择：
- 使用规则系统而非直接干预
- 通过 @Avatar 代理行使权力
- 通过 Board 集体决策
- 遵循调研优先原则 (Protocol R)

### 2. 物理层约束

- **A2 物理层特权**: 硬件故障、人类生命不可被 AI 覆盖
- @Prime 的物理存在先于系统

### 3. 流程约束 (可选撤销)

| 约束 | 描述 |
|:---|:---|
| **Protocol R** | 重大决策前必须调研（可跳过但不推荐） |
| **RFC 流程** | L0/L1 变更需要 RFC 审批（可绕过） |
| **Heartbeat Check** | 每 3-5 轮对话状态对齐（可忽略） |

---

## Part V: 任务发布格式

### 标准任务格式

```markdown
## TASK_{ID}
- **发布者**: @Prime
- **类型**: [系统级/治理级/战略级/执行级/知识级]
- **协议**: [A/B/C/D/H/R/手动]
- **描述**: {任务描述}
- **验收标准**: {Acceptance Criteria}
- **截止时间**: {可选}
```

### God Mode 格式

```markdown
## GOD_MODE_{ID}
- **发布者**: @Prime
- **类型**: 特殊任务
- **权限**: 跳过所有规则
- **描述**: {干预描述}
- **执行**: 立即生效
```

---

## 附录：核心文档索引

| 文档 | 位置 | 关键内容 |
|:---|:---|:---|
| Prime Axiom | `02-heaven/01-being/prime-axiom.md` | A1-A6 六大公理 |
| Meta Rules | `02-heaven/03-constraint/meta-rules.md` | 元规则与中断系统 |
| Governance Law | `02-heaven/03-constraint/governance-law.md` | GL-1~GL-6 治理法则 |
| Charter | `04-governance/01-constitution/charter.md` | Board、Protocols、仲裁规则 |
| Soul Interface | `04-governance/03-standards/soul-interface.md` | 角色接口标准 |
| RFC Protocol | `04-governance/02-protocols/rfc.md` | 提案审批流程 |
| Protocol A | `04-governance/02-protocols/protocol-a.md` | 深度决策模式 |
| Protocol B | `04-governance/02-protocols/protocol-b.md` | 快速迭代模式 |
| Protocol C | `04-governance/02-protocols/protocol-c.md` | 复盘模式 |
| Protocol R | `04-governance/02-protocols/r-research.md` | 调研协议 |
| Worldview | `02-heaven/02-cognition/worldview.md` | 世界观、人生观、价值观 |

---

*本文档由 @Worker-OpenCode 根据 L0/L1/L2 核心文档穷尽式调研生成。*

*Last Updated: 2026-02-15*
