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
---

## 0. 形式化摘要 ≝

```
Filesystem ≝ { ... }
```





---


# 文件治理规则 (FileRule)

**L-1约束**: FileConstraint (constraint_extended.md)

---

## 形式化摘要 ≝

```
FileRule : Rule
内涵  ≝ {Naming, Format, Lifecycle, Ownership}
外延  ≝ {f | f ∈ Artifact ∧ governs(f, File)}
规则  ≝
    (R1) ∀f ∈ File: matchesPattern(f.naming)
    (R2) ∀f ∈ File: followsStructure(f.format)
    (R3) ∀f ∈ File: hasState(f.lifecycle)
    (R4) ∀f ∈ File: hasAgent(f.owner)
前置  ⊣ {L-1: FileConstraint}
衍化  ⊢ {L1: FileStandard}
```

---

## 约束层级 ⛔

> **本规则约束**: ⛔ ABSOLUTE — 必须强制执行
>
> 本文件定义文件治理的基本规则，违反将导致系统失效。

---

## 1. 命名规则 (Naming Rule) ⛔

### 1.1 强制命名模式

```
命名格式：[层级前缀]_[类型前缀]_[描述].md

层级前缀：
├── L-1_   → L-1 Philosophy 维度文件
├── L0_     → L0 天道层文件
├── L1_     → L1 标准层文件
├── L2_     → L2 协议层文件
├── L3_     → L3 实施层文件
├── Vision_  → 愿景文件
├── Meta_   → 元文件
└── Protocol_ → 协议文件

类型前缀（按层级）：
├── Philosophy/  → 维度文件
├── Standard/    → 标准文件
├── Protocol/    → 协议文件
├── Rule/        → 规则文件
├── _            → 入口/索引文件
```

### 1.2 命名禁止项

```
禁止规则：
├── 禁止：中文字符
├── 禁止：空格
├── 禁止：特殊符号（除 - 和 _）
├── 禁止：大写字母
└── 强制：.md 后缀
```

### 1.3 命名示例

| 正确                     | 错误               |
| :----------------------- | :----------------- |
| L-1_Philosophy_Being.md  | L-1_本体论.md      |
| L0_META_RULES.md         | L0_元规则.md       |
| Protocol_C-Hive.md       | Protocol_C-Hive.md |
| Vision_DigitalSpecies.md | 数字物种愿景.md    |

---

## 2. 格式规则 (Format Rule) ⛔

### 2.1 必需头部

```
所有.md文件必须包含以下头部字段：

---
Status: [ACTIVE|DRAFT|DEPRECATED]
Version: X.Y
Created: YYYY-MM-DD
Authority: [RFC_xxx|L-1_Philosophy|...]
Layer: [层级标识]
---
```

### 2.2 层级格式要求

| 层级    | Layer 0 | Layer 1 | Layer 2 |
| :------ | :------ | :------ | :------ |
| **L-1** | ✅ 必需  | ✅ 推荐  | 按需    |
| **L0**  | ✅ 必需  | 按需    | 按需    |
| **L1**  | ✅ 必需  | 按需    | -       |
| **L2**  | 建议    | -       | -       |
| **L3**  | -       | -       | -       |

### 2.3 形式化符号使用

```
Layer 0 必须使用的符号（仅L-1层级）：
├── ≝  (定义)
├── ∀   (全称)
├── ∃   (存在)
├── □   (必然)
└── ◇   (可能)

其他层级：
└── 按需使用
```

---

## 3. 生命周期规则 (Lifecycle Rule) ⛔

### 3.1 状态定义

```
文件生命周期状态：
┌─────────────────────────────────────────────────────┐
│                                                      │
│   Draft ──→ Review ──→ Approved ──→ Active        │
│                        ↓                            │
│                       Reject                         │
│                        ↓                            │
│                       Draft                          │
│                        ↓                            │
│                     Deprecated                       │
│                                                      │
└─────────────────────────────────────────────────────┘
```

### 3.2 状态规则

| 状态           | 权限            | 修改规则     |
| :------------- | :-------------- | :----------- |
| **Draft**      | 创建者          | 可任意修改   |
| **Review**     | 创建者+Guardian | 需审批       |
| **Approved**   | Guardian        | 禁止修改     |
| **Active**     | Owner           | 需走变更流程 |
| **Deprecated** | Auditor         | 仅供查阅     |

### 3.3 变更流程

```
变更流程：
1. Owner 发起变更请求
2. 说明变更原因和内容
3. Guardian 评审
4. 批准 → 更新版本号
5. 拒绝 → 驳回
```

---

## 4. 所有权规则 (Ownership Rule) ⛔

### 4.1 角色定义

```
所有权角色：
├── Creator（创建者）
│   └── 负责初始内容创建
│   └── 首次发布后转移Owner
├── Owner（所有者）
│   └── 负责内容维护更新
│   └── 决定生命周期状态
├── Guardian（守护者）
│   └── 负责合规性审查
│   └── 批准/拒绝变更
└── Auditor（审计者）
    └── 负责定期检查
    └── 标记问题
```

### 4.2 必需元数据

```
每个文件必须声明：
---
Owner: @角色名
Guardian: @角色名
Created: YYYY-MM-DD
Updated: YYYY-MM-DD
Status: ACTIVE
---
```

### 4.3 默认规则

```
默认值（未声明时）：
├── Owner: @Prime
├── Creator: @系统
├── Status: DRAFT
└── Guardian: @GM
```

---

## 5. 目录结构规则 ⛔

### 5.1 强制目录

```
SharedBrain/
├── METAX.md              # 推理框架入口 (P0)
├── SOUL.md               # 行为准则入口 (P0)
├── Vision/                # 愿景层
│   └── VISION_*.md
├── L-1_Philosophy/       # 哲学元元层
│   ├── _CONSTITUTION.md
│   ├── _primitives.md
│   ├── _hierarchy.md
│   ├── Being/
│   ├── Dynamics/
│   ├── Cognition/
│   └── Constraint/
│       ├── constraint.md
│       └── constraint_extended.md
├── L0/                   # 天道层
│   ├── META_RULES.md
│   ├── EthicsLaw.md
│   ├── GovernanceLaw.md
│   └── *_Rule.md        # 规则文件
├── L1/                   # 标准层
├── L2/                   # 协议层
│   └── Protocols/
└── L3/                   # 实施层
    └── Agents/
```

### 5.2 禁止规则

```
禁止：
├── 根目录放置非入口文件
├── 多余的嵌套层级
├── 无索引文件的目录
└── 空目录
```

---

## 6. 文档类型规则

### 6.1 类型定义

```
文档类型（必需在文件名体现）：
├── 维度文件 (Dimension)     → *_dimension.md
├── 规则文件 (Rule)         → *_rule.md
├── 标准文件 (Standard)      → *_standard.md
├── 协议文件 (Protocol)     → *_protocol.md
├── 入口文件 (Index)       → README.md / *-index.md
├── 愿 Vision)            → VISION_*.md
└── 宪法文件 (Constitution) → _CONSTITUTION.md
```

---

## 7. 违规处理

### 7.1 违规级别

```
违规级别定义：
├── P0-阻断：无法通过系统检查
│   └── 命名不符合规范
│   └── 缺少必需头部
├── P1-警告：需要人工确认
│   └── 格式不完全规范
│   └── 缺少可选字段
└── P2-建议：优化项
    └── 建议添加内容
    └── 优化建议
```

### 7.2 处理方式

```
违规处理流程：
├── 系统自动检测
├── 标记违规项
├── 阻止提交（ P0）
└── 警告提醒（P1）
```

---

## 附录：检查清单

```
创建文件前检查：
□ 命名符合 [层级]_[类型]_[描述].md 格式？
□ 使用英文字母、数字、-、_ ？
□ 包含必需头部（Status/Version/Created/Layer）？
□ L-1文件包含形式化摘要？
□ 声明了Owner和Guardian？
□ 放置在正确的目录层级？

```

---

*FileRule — 无规矩不成方圆。*

_— @Worker-Kiro, 2026-02-14_
