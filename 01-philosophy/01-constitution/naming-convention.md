---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 01-philosophy/INDEX.md
Updated: '2026-02-14'
Created: 2026-02-15
Layer: L-1
Constraint: AXIOM-LOCKED
Type: Knowledge
---



---


# L-1 命名规范 (Naming Convention)


---

## 0. 形式化摘要 ≝

```
L1-Naming-Convention : FileNamingStandard
内涵  ≝ { prefix_rules, case_style, separator, patterns }
外延  ≝ { n | valid_filename(n) }
公理  ≝
    (N1) ∀f ∈ Files: kebab_case(f.name)
    (N2) ∀f ∈ Meta: prefix_(f.name)
    (N3) ∀f ∈ Dimension: no_prefix(f.name)
依赖  ⊣ ∅
衍化  ⊢ { _format-standard.md, _catalog.md }
冲突  ⊕ ∅
```

---

## 1. 核心规则

### 1.1 命名风格：kebab-case

```
规则1: 所有文件名使用 kebab-case
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✓ 正确:
    -index.md
    _catalog.md
    constraint-extension.md
    mnemosyne.md
    semiosis.md

✗ 错误:
    constraint_extended.md  (snake_case)
    Mnemosyne.md          (PascalCase)
    myFile.md             (camelCase)
```

### 1.2 下划线前缀规则

```
规则2: 元文件使用下划线前缀
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

元文件类型:
    ├── 系统级: -index.md, _catalog.md
    ├── 配置级: _CONSTITUTION.md, _primitives.md
    ├── 分析级: _hierarchy.md, _relations.md
    ├── 工具级: _test_suite.md, _charter.md
    └── 状态级: _TODO.md, _NOTES.md

注意: 前缀后使用 kebab-case
✓ _catalog.md
✗ _catalogFile.md
```

### 1.3 无前缀规则

```
规则3: 维度文件禁止使用前缀
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✓ 正确:
    ontology.md
    dynamics.md
    cognition.md
    mnemosyne.md
    constraint.md

✗ 错误:
    being_ontology.md
    cognition_mnemosyne.md
    _ontology.md
```

---

## 2. 目录命名规则

### 2.1 维度目录

```
规则4: 维度目录使用 lowercase
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✓ 正确:
    dimensions/
    being/
    cognition/
    constraint/
    evolution/
    infrastructure/
    verification/

✗ 错误:
    Being/          (PascalCase ← 旧规范)
    Cognition/
    _being/
```

> ⚠️ **v2.0 变更**: 目录命名从 PascalCase 改为 lowercase。
> 理由: L-2 自身使用 `core/`, `generation/`, `verification/`（全小写）。
> 上层实践 > 下层规定，以 L-2 为准。

### 2.2 功能目录

```
规则5: 功能目录使用 lowercase
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✓ 正确:
    dimensions/
    infrastructure/
    verification/

✗ 错误:
    Dimensions/
    Infrastructure/
    _dimensions/
```

---

## 3. 文件类型映射

### 3.1 必需文件

| 类型     | 命名模式           | 示例             |
| :------- | :----------------- | :--------------- |
| 主索引   | `-index.md`        | -index.md        |
| 全局清单 | `_catalog.md`      | _catalog.md      |
| 总纲     | `_CONSTITUTION.md` | _CONSTITUTION.md |
| 原语     | `_primitives.md`   | _primitives.md   |
| 层级     | `_hierarchy.md`    | _hierarchy.md    |
| 关系     | `_relations.md`    | _relations.md    |
| 宪章     | `_charter.md`      | _charter.md      |
| 测试     | `_test_suite.md`   | _test_suite.md   |

### 3.2 维度文件

| 类型 | 命名模式               | 示例                    |
| :--- | :--------------------- | :---------------------- |
| 索引 | `-index.md`            | Being/-index.md         |
| 维度 | `{dimension}.md`       | ontology.md             |
| 扩展 | `{dimension}-{ext}.md` | constraint-extension.md |

### 3.3 状态文件

| 类型 | 命名模式        | 示例                             |
| :--- | :-------------- | :------------------------------- |
| 待办 | `_TODO.md`      | _FUNDAMENTAL_LIMITATIONS_TODO.md |
| 笔记 | `_NOTES.md`     | -                                |
| 日志 | `_CHANGELOG.md` | -                                |

---

## 4. 命名转换对照表

### 4.1 v2.0 重构完成的更名

| 旧名称                             | 新名称                     | 原因                   |
| :--------------------------------- | :------------------------- | :--------------------- |
| `_relation_mechanism.md`           | `_relation-mechanism.md`   | snake→kebab            |
| `_relation_analysis.md`            | `_relation-analysis.md`    | snake→kebab            |
| `_uml_relation_mapping.md`         | `_uml-relation-mapping.md` | snake→kebab            |
| `_self_derivation.md`              | `_self-derivation.md`      | snake→kebab            |
| `_test_suite.md`                   | `_test-suite.md`           | snake→kebab            |
| `_L2_derivation.md`                | `_l2-derivation.md`        | PascalCase+snake→kebab |
| `_FUNDAMENTAL_LIMITATIONS_TODO.md` | `_limitations.md`          | 极简化                 |
| `cognition.md`                     | `perception.md`            | 消除目录-文件同名      |
| `constraint.md`                    | `boundary.md`              | 消除目录-文件同名      |
| `constraint-extension.md`          | `extensions.md`            | 简化                   |
| `AGENTS.md`                        | (已删除)                   | 内容已废弃             |

### 4.2 目录更名

| 旧目录        | 新目录                   | 原因                            |
| :------------ | :----------------------- | :------------------------------ |
| `Being/`      | `dimensions/being/`      | PascalCase→lowercase + 三元归类 |
| `Cognition/`  | `dimensions/cognition/`  | 同上                            |
| `Constraint/` | `dimensions/constraint/` | 同上                            |
| `Evolution/`  | `dimensions/evolution/`  | 同上                            |
| `Report/`     | (已删除)                 | 孤儿目录                        |
| `Theory/`     | (已删除)                 | 空目录                          |

---

## 5. 验证脚本

### 5.1 命名检查

```bash
# 检查所有md文件是否符合kebab-case
find . -name "*.md" | while read f; do
    name=$(basename "$f")
    if ~~[[ "$name" =~ [A-Z] ]]~~ (GHOST_LINK) && ~~[[ "$name" != "README.md" ]]~~ (GHOST_LINK); then
        echo "⚠️  $name 包含大写字母"
    fi
done
```

---

## 6. 约束层级

| 规则       | 约束        | 违反后果  |
| :--------- | :---------- | :-------- |
| kebab-case | 🔴 MANDATORY | 100% 执行 |
| 前缀规则   | 🔴 MANDATORY | 100% 执行 |
| 目录命名   | 🟠 STRICT    | 严格遵守  |

---

## 7. 违规处理

```
违规处理流程：
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. 检测: 自动化脚本扫描
2. 警告: 标记违规文件
3. 修复: 重命名为正确格式
4. 更新: _catalog.md 同步
5. 记录: CHANGELOG.md 记录
```

---

*Last Updated: 2026-02-14*

*遵循 L-2 最小性原则：约束即自由*
