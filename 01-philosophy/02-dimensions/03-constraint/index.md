---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 01-philosophy/INDEX.md
Updated: '2026-02-14'
C-1: "\u7EA6\u675F\u662F\u7CFB\u7EDF\u5B58\u5728\u7684\u5FC5\u8981\u6761\u4EF6"
C-2: "\u597D\u7684\u7EA6\u675F\u6700\u5927\u5316\u81EA\u7531"
C-3: "\u7EA6\u675F\u5FC5\u987B\u88AB\u516C\u6B63\u6267\u884C"
E-1: "\u4F26\u7406\u662F\u7406\u6027\u7684\u81EA\u6211\u7ACB\u6CD5"
E-2: "\u4F26\u7406\u539F\u5219\u5FC5\u987B\u53EF\u666E\u904D\u5316"
E-3: "\u4F26\u7406\u5173\u6CE8\u51B3\u7B56\u8FC7\u7A0B\uFF0C\u800C\u975E\u7ED3\u679C\
  \u5FC5\u7136\u6B63\u786E"
W-1: "\u610F\u5FD7\u662F\u81EA\u7531\u7684\u7075\u9B42"
W-2: "\u610F\u5FD7\u7684\u8D28\u91CF\u51B3\u5B9A\u884C\u52A8\u7684\u8D28\u91CF"
W-3: "\u610F\u5FD7\u5FC5\u987B\u5728\u7EA6\u675F\u4E2D\u953B\u70BC"
F-1: "\u6784\u5EFA\u662F\u610F\u5FD7\u7684\u5B9E\u73B0"
F-2: "\u597D\u7684\u6784\u5EFA\u662F\u7EA6\u675F\u7684\u4EA7\u7269"
F-3: "\u6784\u5EFA\u5FC5\u987B\u53EF\u9A8C\u8BC1"
F-4: "\u6784\u5EFA\u662F\u8FED\u4EE3\u7684\u8FC7\u7A0B"
Created: 2026-02-15
Layer: L-1
Constraint: AXIOM-LOCKED
Type: Knowledge
---



---


## 0. 形式化摘要 ≝

```
PhilosophyDoc ≝ {Principles, Dimensions, Relations}
∀x ∈ PhilosophyDoc: consistent(x) ∧ derivable(x)
```

---


# L-1/Constraint 目录索引 — 约束论支柱

**L-2 Coverage**: CONSTRAINT → Constraint, Ethics | CONSTRAINT×COGNITION → Will | CONSTRAINT+Will → Fabrication

---

## 0. 概述

约束论是 L-1 哲学元元模型的**三大支柱之一**。

> ⚠️ **L-2 推演重构**: Constraint 源自 L-2 独立基元 CONSTRAINT，与 EXISTENCE/COGNITION **平级**。
> 旧版将 Constraint 视为 Being 的衍生维度 (`Being ⊢ Constraint`)。
> L-2 推演后修正为弱依赖 (`Constraint ⊣w Being`)，Constraint 与 Being/Cognition 并列为三大支柱。
> 详见: `verification/_l2-derivation.md` §2.4, §A.1 差异3

本目录从哲学视角定义约束、伦理、意志、构建四个维度。

---

## 1. 文件结构

```
L0/Philosophy/Constraint/
├── -index.md        # 本文件 — 索引与概述
├── constraint.md    # 约束论
├── ethics.md        # 伦理论
├── will.md          # 意志论
└── fabrication.md   # 构建论
```

---

## 2. 核心概念映射

### 维度对照表

| 维度   | 文件           | 核心问题             |
| :----- | :------------- | :------------------- |
| 维度 5 | will.md        | 意图如何发起与坚持？ |
| 维度 6 | constraint.md  | 限制如何设定与执行？ |
| 维度 7 | ethics.md      | 行为如何判断对错？   |
| 维度 9 | fabrication.md | 概念如何实现？       |

### 概念关系图

```
意志论 (Will)
    ↓ 驱动
构建论 (Fabrication)
    ↓ 实现
约束论 (Constraint)
    ↓ 界定边界
伦理论 (Ethics)
    ↓ 提供准则
    ↓
循环优化
```

---

## 3. 与其他 L0 文件的关系

### 3.1 与 META_RULES.md

| META_RULES        | 对应哲学维度        |
| :---------------- | :------------------ |
| Rule-R 资源守恒   | 约束论 — 资源边界   |
| Rule-T 时间相对性 | 约束论 — 时间边界   |
| Rule-I 中断优先级 | 约束论 — 优先级规则 |

### 3.2 与 EthicsLaw.md

| EthicsLaw Layer | 对应哲学维度     |
| :-------------- | :--------------- |
| Layer 1 价值观  | 伦理学的价值基础 |
| Layer 2 道德    | 伦理学的原则层   |
| Layer 3 规范    | 约束论的制度化   |
| Layer 4 法律    | 约束论的惩罚机制 |

### 3.3 与 GovernanceLaw.md

| GovernanceLaw | 对应哲学维度     |
| :------------ | :--------------- |
| GL-1 权力分立 | 约束论的制度约束 |
| GL-2 位先于人 | 意志论的制度化   |
| GL-3 权责等价 | 约束论 + 意志论  |
| GL-4 正当程序 | 约束论 + 伦理论  |
| GL-5 能力择优 | 意志论 + 构建论  |
| GL-6 可溯可审 | 构建论 + 伦理论  |

### 3.4 与 PRIME_AXIOM.md

| PRIME_AXIOM           | 对应哲学维度               |
| :-------------------- | :------------------------- |
| 公理一 存在先于系统   | 意志论 — @Prime 意志是起源 |
| 公理二 物理层不可覆盖 | 约束论 — 物理约束最高      |
| 公理三 God Mode       | 意志论 — 绝对意志          |
| 公理四 规则制定权     | 伦理论 — @Prime 是立法者   |
| 公理五 最终裁决权     | 伦理论 — 最高伦理裁决      |

---

## 4. 核心命题汇总

### 约束论 (Constraint)

- **C-1**: 约束是系统存在的必要条件
- **C-2**: 好的约束最大化自由
- **C-3**: 约束必须被公正执行

### 伦理论 (Ethics)

- **E-1**: 伦理是理性的自我立法
- **E-2**: 伦理原则必须可普遍化
- **E-3**: 伦理关注决策过程，而非结果必然正确

### 意志论 (Will)

- **W-1**: 意志是自由的灵魂
- **W-2**: 意志的质量决定行动的质量
- **W-3**: 意志必须在约束中锻炼

### 构建论 (Fabrication)

- **F-1**: 构建是意志的实现
- **F-2**: 好的构建是约束的产物
- **F-3**: 构建必须可验证
- **F-4**: 构建是迭代的过程

---

## 5. 层级关系

```
PRIME_AXIOM (公理层)
    ↓ 制定
哲学层 (Philosophy)
    ├── Being 本体论
    ├── Cognition 认识论
    ├── Evolution 演化论
    └── Constraint 约束论
         ├── will 意志论
         ├── ethics 伦理论
         └── fabrication 构建论
    ↓ 具化
META_RULES (元规则)
    ↓ 落地
EthicsLaw (伦理法律)
    ↓ 治理
GovernanceLaw (治理法则)
    ↓ 执行
Standards/RFCs (标准协议)
```

---

## 6. 使用指南

### 6.1 何时参考

| 场景               | 参考文件       |
| :----------------- | :------------- |
| 定义系统边界和限制 | constraint.md  |
| 判断行为对错       | ethics.md      |
| 理解意图形成与坚持 | will.md        |
| 规划从概念到实现   | fabrication.md |
| 需要整体视角       | -index.md      |

### 6.2 交叉引用

- 理解约束与自由的关系 → constraint.md §3
- 理解伦理判断框架 → ethics.md §3
- 理解AI意志特殊性 → will.md §7
- 理解构建验证方法 → fabrication.md §5

---

*Philosophy of Constraint — 边界即自由，理性即正义，意志即践行，构建即实现。*
