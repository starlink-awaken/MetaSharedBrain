---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 00-origin/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L-2
Constraint: GENESIS-LOCKED
---

## 0. 形式化摘要 ≝

```
Generation ≝ { ... }
```


# 框架生成协议 (Framework Generation Protocol)

> **层级**: L-2 元元元层
> **类型**: 核心协议文件
> **版本**: 1.0.0
> **创建**: 2026-02-14
> **依赖**: `_primitives.md`, `_patterns.md`, `_operators.md`, `_axioms.md`

---

## 形式化摘要

```
GenerationProtocol ≝ {
    目的: 从 L-2 生成 L-1 哲学元元模型,
    方法: 五步生成法,
    输入: L-2 基元 + 领域约束,
    输出: 领域特定框架 (L-1),
    验证: L-2 公理 × 8
}
```

---

## 1. 生成协议总览

### 1.1 协议定位

```
生成协议是 L-2 → L-1 的桥梁文件。

L-2 基元定义 (_primitives.md)
    ↓ 提供原材料
生成协议 (本文件)
    ↓ 定义如何生成
L-1 框架 (生成产物)
    ↓ 实例化
L0 规则 (最终应用)
```

### 1.2 生成方法

```
五步生成法:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Step 1: 定义领域约束 (Define Domain Constraints)
Step 2: 应用基元涌现 (Apply Primitives - EMERGE)
Step 3: 建立关系网络 (Establish Relations - RELATE)
Step 4: 应用约束公理 (Apply Constraints - CONSTRAIN)
Step 5: 验证框架 (Verify Framework - VERIFY)
Step 6: 外部锚定 (Ground in Reality - GROUND)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

算子组合:
    GenerateFramework ≝ EMERGE |> RELATE |> CONSTRAIN |> VERIFY |> GROUND
```

---

## 2. L-2 基元到 L-1 维度的映射

### 2.1 映射总表

```
L-2 基元 → L-1 维度映射:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

P1: EXISTENCE (存在元)
内涵 ≝ { entity, relation, property, state }
映射:
    entity + relation + property → Being (本体论)
    state + EVOLUTION.variation → Dynamics (演化论)
    state (初始化) → Genesis (生成论)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

P2: COGNITION (认知元)
内涵 ≝ { perceive, remember, express, time }
映射:
    perceive → Cognition (认知论)
    remember → Mnemosyne (记忆论)
    express → Semiosis (语言论)
    time → Chronotope (时空论)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

P3: CONSTRAINT (约束元)
内涵 ≝ { boundary, rule, value, penalty }
映射:
    boundary + rule → Constraint (约束论)
    value → Ethics (伦理论)
    rule + COGNITION.perceive → Will (意志论)
    penalty + Will → Fabrication (构建论)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

P4: CYCLE (循环元)
内涵 ≝ { loop, verify, return, anchor }
映射:
    loop + return → Samsara (轮回论)
    verify + anchor → Bootstrap 机制

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

P5: EVOLUTION (演化元)
内涵 ≝ { variation, selection, retention, fitness }
映射:
    不直接涌现独立维度
    作为跨维度运动原则参与:
        variation → Dynamics
        selection → Ethics
        retention → Mnemosyne
        fitness → Fabrication

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

### 2.2 映射矩阵

```
涌现映射矩阵 (5基元 × 12维度):

             EXIST  COGN   CONST  CYCLE  EVOL
Being         ★                           
Dynamics      ★                          ★  
Cognition            ★                    
Mnemosyne            ★                   (★)  
Semiosis             ★                    
Chronotope           ★                    
Genesis       ★                           
Samsara                           ★       
Constraint                  ★             
Ethics                      ★            (★)  
Will                 (★)    ★             
Fabrication                 ★            (★)  

★  = 主要涌现源    (★) = 辅助参与
```

### 2.3 完备性验证

```
映射完备性:

基元完备性 (每个基元至少映射 1 个维度):
    EXISTENCE → {Being, Dynamics, Genesis}       ✅
    COGNITION → {Cognition, Mnemosyne, Semiosis, Chronotope} ✅
    CONSTRAINT → {Constraint, Ethics, Will, Fabrication} ✅
    CYCLE → {Samsara, Bootstrap}                 ✅
    EVOLUTION → {跨维度参与}                      ✅

维度完备性 (每个维度至少有 1 个涌现源):
    12/12 维度都有明确的涌现源                     ✅
```

---

## 3. 模式到机制的映射

### 3.1 L-2 元元模式 → L-1 机制

```
模式到机制的映射:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

P1 层次涌现模式 → MOF 四层架构
    M3(维度) → M2(领域) → M1(模型) → M0(实例)
    机制: _hierarchy.md 中的层级映射

P2 关系原语模式 → 关系网络
    produces, depends, conflicts, independent
    机制: _relations.md 中的关系矩阵

P3 约束传播模式 → 分层约束
    高层约束传播到低层
    机制: _CONSTITUTION.md 中的约束层级

P4 自举验证模式 → Bootstrap 循环
    系统验证自身 + 外部锚点
    机制: 三大 Bootstrap 循环

P5 三元结构模式 → 三大支柱
    Being + Cognition + Constraint
    机制: -index.md 中的维度分类

P6 边界认知模式 → 三分法
    Known ∪ Unknown ∪ Unknowable
    机制: Cognition 维度的认知分类

P7 演化开放模式 → 开放原则
    ultimate_purpose = Open
    机制: _CONSTITUTION.md 中的 E-4 原则

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

## 4. 五步生成过程详解

### Step 1: 定义领域约束

```
Step 1: Define Domain Constraints
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

输入: 目标领域名称 + 限定语境
输出: 领域约束集 DC

过程:
    1.1 确定领域的核心追问（本体/认识/价值/演化）
    1.2 确定领域的不可还原问题
    1.3 形式化领域约束条件
    1.4 验证约束不与 L-2 公理矛盾

示例 (哲学):
    DC-1: 维度必须回答不可还原的根本问题
    DC-2: 维度之间不得存在根本矛盾
    DC-3: 维度必须能指导实践
    DC-4: 维度体系必须保持演化开放性
    DC-5: 维度体系必须承认认知边界

示例 (物理):
    DC-1: 维度必须描述可观测物理量
    DC-2: 维度必须遵守对称性原则
    DC-3: 维度必须可实验验证

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

### Step 2: 应用基元 (EMERGE)

```
Step 2: Apply Primitives - EMERGE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

输入: L-2 基元集 + 领域约束集 DC
输出: 领域维度集

过程:
    2.1 对每个 L-2 基元的每个内涵维度:
        EMERGE(∅, {primitive.aspect, DC}) → dimension
    2.2 检查交叉涌现可能性
    2.3 确认 EVOLUTION 的催化参与
    2.4 验证基元完备性和维度完备性

关键规则:
    R1: 每个基元的每个内涵至少贡献 1 个维度
    R2: 允许交叉涌现（多基元 → 1 维度）
    R3: 允许催化涌现（基元参与但不主导）

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

### Step 3: 建立关系 (RELATE)

```
Step 3: Establish Relations - RELATE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

输入: 领域维度集
输出: 维度关系网络

过程:
    3.1 依赖关系推导:
        如果 A 的涌现源包含 B → A depends B
    3.2 冲突关系推导:
        如果 A 和 B 的目标对立 → A conflicts B
    3.3 独立关系推导:
        如果 A 和 B 无共同涌现源且无逻辑关联 → A independent B
    3.4 自举循环推导:
        寻找可闭合的验证路径
    3.5 验证关系图的一致性:
        强依赖无环、冲突可平衡

关系类型:
    ⊢ 衍化 / ⊣ 依赖 / ⊕ 冲突 / ⊗ 独立
    ⊛ 包含 / ≋ 对偶 / ⇸ 验证 / ⤺ 反馈

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

### Step 4: 应用约束 (CONSTRAIN)

```
Step 4: Apply Constraints - CONSTRAIN
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

输入: 维度关系网络 + L-2 公理
输出: 受约束的框架

过程:
    4.1 对每个 L-2 公理:
        CONSTRAIN(framework, L2-axiom)
    4.2 实例化公理到领域特定约束:
        L2-1 → 存在性约束
        L2-2 → 认知边界约束
        L2-3 → 三元结构约束
        L2-4 → 约束传播约束
        L2-5 → 自举验证约束
        L2-6 → 演化开放约束
        L2-7 → 最小性约束
        L2-8 → 外部锚点约束
    4.3 验证所有约束不矛盾

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

### Step 5: 验证框架 (VERIFY)

```
Step 5: Verify Framework - VERIFY
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

输入: 受约束的框架
输出: 验证报告

过程:
    5.1 对每个 L-2 公理执行 VERIFY:
        VERIFY(framework, L2-1) → ✅/❌
        VERIFY(framework, L2-2) → ✅/❌
        ...
        VERIFY(framework, L2-8) → ✅/❌
    5.2 汇总验证结果
    5.3 如果任一公理不满足:
        报告失败原因
        建议修复方案
        返回 Step 2 或 Step 3 修正

通过标准:
    8/8 公理全部满足 → PASS
    任一公理不满足 → FAIL + 修复建议

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

### Step 6: 外部锚定 (GROUND)

```
Step 6: Ground in Reality - GROUND
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

输入: 已验证的框架
输出: 经外部锚定的最终框架

过程:
    6.1 定义外部锚点:
        人类决策: @Prime 裁决 / Board 投票
        实践反馈: 运行测试 / 应用效果
        用户确认: 最终用户审阅
    6.2 将框架提交外部锚点验证
    6.3 收集反馈并整合
    6.4 如有修改需求 → 返回相应步骤

外部锚点的作用:
    打破自指循环 (L2-8)
    提供超越框架自身的验证
    确保理论与实践的一致

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

## 5. 验证清单

### 5.1 生成前检查

```
生成前检查清单:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

□ 领域约束已定义且不与 L-2 公理矛盾
□ 所有 5 个 L-2 基元已准备就绪
□ 目标框架的预期规模已估算
□ 外部锚点已确定

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

### 5.2 生成后验证

```
生成后验证清单:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

□ L2-1 存在性公理: ∃ EXISTENCE 映射         ✅/❌
□ L2-2 认知边界公理: Known∪Unknown∪Unknowable ✅/❌
□ L2-3 三元结构公理: ∃ 三元结构              ✅/❌
□ L2-4 约束传播公理: 约束可传播              ✅/❌
□ L2-5 自举验证公理: ∃ Bootstrap循环         ✅/❌
□ L2-6 演化开放公理: 开放性保障              ✅/❌
□ L2-7 最小性公理: 基元数 ≤ 上界             ✅/❌
□ L2-8 外部锚点公理: ∃ 外部锚点             ✅/❌

通过标准: 8/8 全部 ✅

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

### 5.3 质量评审

```
质量评审清单:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

□ 基元映射完备性 (每个基元 ≥ 1 维度)
□ 维度映射完备性 (每个维度 ≥ 1 涌现源)
□ 关系图无强依赖环
□ 所有冲突对有平衡机制
□ Bootstrap 循环包含外部锚点
□ 演化目的保持开放
□ 符合最小性原则

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

## 6. 跨领域生成示例

### 6.1 已生成的领域框架

```
已生成框架:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

L-1 Philosophy (哲学):
    维度数: 12
    公理满足: 8/8 ✅
    详见: L-1_Philosophy/

Physics (物理):
    维度数: 6 (Matter, Energy, Spacetime, Interaction, Conservation, Symmetry)
    公理满足: 8/8 ✅
    详见: domains/_physics.md

Biology (生物):
    维度数: 6 (Organism, Genetics, Evolution, Ecology, Development, Adaptation)
    公理满足: 8/8 ✅
    详见: domains/_biology.md

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

### 6.2 待生成的领域框架

```
候选领域:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Psychology (心理学):
    预期映射: COGNITION → 心理过程, CONSTRAINT → 行为模式
    预期维度: 6~8

Sociology (社会学):
    预期映射: EXISTENCE → 社会结构, CONSTRAINT → 规范
    预期维度: 6~8

Computer Science (计算机科学):
    预期映射: EXISTENCE → 数据, COGNITION → 算法
    预期维度: 6~8

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

## 7. 与其他文件的映射

```
映射关系:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

本文件                    相关文件
──────────────────────────────────────────
基元定义 (输入)         ← core/_primitives.md
模式定义 (参考)         ← core/_patterns.md
算子定义 (工具)         ← generation/_operators.md
公理定义 (约束)         ← verification/_axioms.md
外部锚点 (锚定)        ← verification/_external_anchor.md
测试套件 (验证)         ← verification/_test_suite.md
物理领域 (示例)         → domains/_physics.md
生物领域 (示例)         → domains/_biology.md
L-1 哲学 (主要产出)    → L-1_Philosophy/

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

*生成协议 = L-2 到 L-1 的桥梁。五步生成法确保每个领域框架都有坚实的形式化根基。*

_— L-2 MetaMetaMeta Framework, v1.0.0_
