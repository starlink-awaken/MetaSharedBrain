---
Type: RFC
ID: RFC-CONSTRAINT
Status: CANCELLED
Version: '1.0'
Owner: '@Worker-Antigravity'
Pack: GOVERNANCE-v1
Authority: 06-context/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L3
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



# RFC: Constraint Engine v1.0 — 动态规则引擎


---

## 摘要

设计并实现一个约束层工具链核心引擎，实现：
1. 读取 `.brain/graph.json` 图数据进行形式化分析
2. 调用 `primitives.md` 中的形式语言符号进行推导
3. 动态化规则配置和执行

---

## 1. 背景与动机

### 1.1 现有工具链问题

| 工具 | 问题 |
|:---|:---|
| `synapse.py` | 仅做表层检查，无法深层推导 |
| `lpp.py` | 规则硬编码，无法动态配置 |
| `ltp_check.py` | 各自独立，无法联动 |
| 整体 | 缺乏形式化推理能力 |

### 1.2 核心需求

```
┌─────────────────────────────────────────────────────────────┐
│                     期望能力                                  │
├─────────────────────────────────────────────────────────────┤
│  ✓ 加载.brain图数据进行动态分析                              │
│  ✓ 使用形式语言符号(⊢, ⊕, ⟲)进行推导                      │
│  ✓ YAML/JSON规则配置，运行时加载                           │
│  ✓ 支持增量检查和增量规则添加                               │
│  ✓ 支持复杂约束关系检测(如Bootstrap闭环)                   │
└─────────────────────────────────────────────────────────────┘
```

---

## 2. 架构设计

### 2.1 系统架构

```
┌─────────────────────────────────────────────────────────────────────┐
│                    Constraint Engine v1.0                           │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │  Graph Loader │  │  Primitives  │  │   Rule Configurator  │  │
│  │ (.brain/json) │  │    Parser    │  │   (YAML Rules)      │  │
│  └──────┬───────┘  └──────┬───────┘  └──────────┬───────────┘  │
│         │                 │                      │               │
│         ▼                 ▼                      ▼               │
│  ┌─────────────────────────────────────────────────────────────┐  │
│  │              Rule Execution Engine (REE)                    │  │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────────┐    │  │
│  │  │ Constraint  │  │  Derivation │  │   Validation    │    │  │
│  │  │  Evaluator  │  │   Engine   │  │    Engine      │    │  │
│  │  └─────────────┘  └─────────────┘  └─────────────────┘    │  │
│  └─────────────────────────────────────────────────────────────┘  │
│         │                 │                      │               │
│         ▼                 ▼                      ▼               │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │  Violation   │  │  Derivation  │  │      Report          │  │
│  │   Detector   │  │    Graph     │  │   Generator         │  │
│  └──────────────┘  └──────────────┘  └──────────────────────┘  │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

### 2.2 数据流

```
.brain/graph.json ──► GraphLoader ──► RuleEngine ◄── PrimitivesParser
                                              │
                                              ▼
                          ┌───────────────────────────────┐
                          │      Execution Modes         │
                          │ 1. evaluate_all() - 全量    │
                          │ 2. evaluate_delta() - 增量  │
                          │ 3. add_rule() - 动态添加   │
                          │ 4. derive() - 形式化推导    │
                          └───────────────────────────────┘
                                              │
                                              ▼
                                   Violation Report / Derivation Result
```

---

## 3. 核心组件设计

### 3.1 Graph Loader

```python
class GraphLoader:
    """加载并解析.brain/graph.json"""

    def get_nodes(self, layer_filter: list = None) -> dict:
        """获取节点，支持层级过滤"""

    def get_edges(self, node: str = None) -> list:
        """获取边"""

    def find_islands(self) -> list:
        """识别孤岛文件"""

    def find_hotspots(self, top_n: int = 10) -> list:
        """识别热点文件"""
```

### 3.2 Primitives Parser

```python
# 形式语言符号映射
SET_THEORY = {
    '∈': 'member_of',
    '⊆': 'subset_of',
    '∪': 'union',
    '∩': 'intersection'
}

LOGIC = {
    '¬': 'not',
    '∧': 'and',
    '∀': 'for_all',
    '∃': 'exists'
}

RELATIONS = {
    '⊢': 'derives',      # 推导
    '⊣': 'depends_on',   # 依赖
    '⊕': 'conflicts',    # 冲突
    '⟲': '闭环'           # Bootstrap闭环
}
```

### 3.3 Rule Engine

```python
class ConstraintEngine:
    def __init__(self, brain_dir: Path, rules_path: Path)
    def load_graph(self) -> Graph
    def load_rules(self) -> list[Rule]
    def evaluate(self, target: str = None) -> EvaluationResult
    def add_rule(self, rule: Rule) -> None  # 动态添加
    def derive(self, expr: str) -> DerivationResult  # 形式化推导
```

---

## 4. 规则配置格式

### 4.1 YAML规则配置

```yaml
# constraint-rules.yaml
version: "1.0"

rules:
  - id: "layer-derivation"
    name: "层级衍化规则"
    priority: 1
    enabled: true
    condition:
      type: "layer_flow"
      pattern: "L0→L3"  # 禁止L0直接依赖L3
    action:
      severity: "critical"
      message: "公理层不可直接依赖运营层"
      block: true

  - id: "naming-convention"
    name: "命名规范检查"
    priority: 2
    condition:
      type: "pattern"
      pattern: "^rfc--[a-z0-9-]+--[0-9]{8}\\.md$"
    action:
      severity: "high"

  - id: "bootstrap-closure"
    name: "Bootstrap闭环验证"
    priority: 1
    condition:
      type: "formal"
      expression: "ℒ ⟲"  # 使用形式化符号
    action:
      severity: "critical"
```

---

## 5. 执行模式

### 5.1 全量检查

```bash
python constraint_engine.py check --mode full
```

### 5.2 增量检查

```bash
python constraint_engine.py check --mode delta --files changed.md
```

### 5.3 动态规则添加

```bash
python constraint_engine.py rule add --file new-rule.yaml
```

### 5.4 形式化推导

```bash
# 推导 Being ⊢ Dynamics
python constraint_engine.py derive "Being ⊢ Dynamics"

# 推导结果:
# True, 推导路径: [Being] ⊢ [Dynamics]
```

---

## 6. 形式化推导示例

### 6.1 层级推导

```
输入: Being ⊢ Dynamics
引擎查询: 存在从Being到Dynamics的⊢边?
返回: True, 推导路径: [Being] ⊢ [Dynamics]
```

### 6.2 冲突检测

```
输入: Will ⊕ Constraint
引擎查询: Will和Constraint是否存在⊕关系?
返回: True, 冲突类型: 价值冲突, 建议: Prime_Directive
```

### 6.3 Bootstrap闭环验证

```
输入: ℒ ⟲
引擎遍历所有维度验证链路:
  Being ⇸ Dynamics → True
  Dynamics ⇸ Cognition → True
  ...
返回: 闭环完整性报告
```

---

## 7. 文件结构

```
10-support/
└── 02-tools/
    └── constraint_engine/
        ├── __init__.py
        ├── loader.py          # GraphLoader
        ├── primitives.py     # PrimitivesParser
        ├── engine.py         # RuleEngine
        ├── config.py         # RuleConfig
        ├── rules/
        │   └── constraint-rules.yaml
        └── cli.py            # CLI入口
.brain/
├── constraint-graph.json    # 约束关系图(自动生成)
└── constraint-report.json   # 检查报告
```

---

## 8. 实施计划

| 阶段 | 任务 | 预估时间 |
|:---|:---|:---|
| Phase 1 | 核心引擎框架搭建 | 2d |
| Phase 2 | GraphLoader实现 | 1d |
| Phase 3 | PrimitivesParser实现 | 2d |
| Phase 4 | RuleEngine与配置加载 | 2d |
| Phase 5 | 与现有工具链集成 | 1d |
| Phase 6 | 测试与文档 | 1d |

---

## 9. 待决定问题

1. 规则配置存储位置 (`.brain/` 或独立目录?)
2. 是否支持实时规则热更新
3. 如何处理循环依赖检测性能问题

---

*参考: .brain/graph.json, primitives.md, synapse.py*

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
