---
Type: RFC
ID: RFC-UNIFIED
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



# RFC: 04.5 约束层 — 统一约束框架 (Unified Constraint Framework)


---

## 摘要

设计并实现一个跨层统一的约束层框架，整合现有散落的约束检查工具链，实现：
1. **统一规则管理** — 所有约束规则以 YAML 格式集中定义
2. **形式化推理能力** — 支持 primitives 符号系统进行推导
3. **自动化约束检查** — 覆盖元规则、层级流向、十柱覆盖等核心约束
4. **与现有工具链深度集成** — synapse.py、governance_check.py、ltp_check.py 等统一调用

---

## 1. 背景与动机

### 1.1 当前问题

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        现有工具链散落现状                                │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  10-support/01-scripts/                                                │
│  ├── synapse.py         → 层级违规检测、孤岛检测                        │
│  ├── governance_check.py → 元数据检查、章节检查                         │
│  ├── ltp_check.py       → 思考流程验证                                 │
│  ├── lpp.py            → 层级归纳协议                                 │
│  ├── link_check.py     → 链接检查                                     │
│  └── naming-governance.py → 命名规范                                  │
│                                                                         │
│  问题:                                                                  │
│  ├── 规则散落各地，无统一管理                                           │
│  ├── 缺乏形式化推理能力                                                │
│  ├── 无法支持 ⊢⊕⟲ 符号推导                                            │
│  ├── 十柱覆盖度依赖人工检查                                             │
│  └── Bootstrap 闭环验证缺失                                            │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 1.2 核心需求

| 需求 | 当前状态 | 约束层解决方案 |
|:---|:---|:---|
| 统一规则管理 | 散落各地 | YAML 集中定义 |
| 形式化推理 | 无 | primitives 符号系统 |
| 元规则检查(R/T/I) | 人工 | 自动化检查 |
| 十柱覆盖验证 | 人工 | 自动化覆盖度 |
| Bootstrap 闭环 | 无 | 推导验证 |

---

## 2. 架构设计

### 2.1 约束层定位

```
十柱架构演化:

原有架构:
L-2 → L-1 → L0 → L1 → L2 → L3 → L4 → L5 → ... → L10

方案B架构:
L-2 → L-1 → L0 → L1 → L2 → L2.5(约束层) → L3 → L4 → ... → L10
                                           ↑
                              04-governance/04-constraints/
```

**约束层定位**:
- 是 Governance（治理规则定义）和 Support（工具执行实现）的**桥梁**
- 规则定义归属 Governance 层（元规则、协议标准）
- 引擎实现归属 Support 层（工具能力）
- 形式化基座关联 Philosophy 层（primitives）

### 2.2 系统架构

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    04.5 约束层系统架构                                   │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  04-governance/                                                       │
│  └── 04-constraints/                                                  │
│      ├── __init__.py                                                   │
│      ├── constraint.md          ← 约束层宪法 (Constitution)              │
│      │                                                                    │
│      ├── rules/                   ★ 规则定义层 (YAML)                  │
│      │   ├── meta-rules.yaml     ← L0 元规则 (R/T/I)                  │
│      │   ├── layer-flow.yaml     ← 层级流向约束                        │
│      │   ├── naming.yaml         ← 命名规范                            │
│      │   ├── protocol-t.yaml     ← 十柱覆盖验证                        │
│      │   ├── bootstrap.yaml      ← Bootstrap 闭环验证                  │
│      │   ├── ltp.yaml           ← 思考流程约束                         │
│      │   ├── metadata.yaml      ← 元数据标准                           │
│      │   └── conflict.yaml      ← 冲突检测                            │
│      │                                                                    │
│      ├── engine/                  ★ 引擎实现层 (Python)                │
│      │   ├── __init__.py                                               │
│      │   ├── loader.py          ← GraphLoader (.brain/graph.json)     │
│      │   ├── parser.py          ← PrimitivesParser (符号解析)         │
│      │   ├── evaluator.py       ← RuleEvaluator (规则执行)            │
│      │   ├── derive.py          ← Deriver (形式化推导)                │
│      │   └── reporter.py        ← ReportGenerator (报告生成)         │
│      │                                                                    │
│      ├── primitives/              ★ 形式化基座                         │
│      │   └── mapping.py         ← 符号映射表                          │
│      │                                                                    │
│      ├── cli.py                  ★ 统一CLI入口                        │
│      │                                                                    │
│      └── config.yaml             ← 引擎配置                            │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 2.3 数据流

```
┌─────────────────────────────────────────────────────────────────────────┐
│                       约束层数据流                                       │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  输入:                                                                  │
│  ├── .brain/graph.json         → 图谱数据                             │
│  ├── 文档内容                  → 元数据、层级                         │
│  ├── primitives.md             → 形式化符号                           │
│  ├── META_RULES                → L0 元规则                            │
│  └── rules/*.yaml              → 约束规则配置                          │
│              ↑                                                        │
│              └──────────────── 运行时加载                              │
│                                                                         │
│  处理:                                                                  │
│  ┌─────────────────────────────────────────────────────────────┐       │
│  │                    Constraint Engine                         │       │
│  │                                                              │       │
│  │   ┌───────────┐   ┌───────────┐   ┌───────────────┐       │       │
│  │   │  Loader   │ → │  Parser   │ → │  Evaluator    │       │       │
│  │   └───────────┘   └───────────┘   └───────┬───────┘       │       │
│  │                                            │                │       │
│  │                                            ▼                │       │
│  │   ┌───────────┐   ┌───────────┐   ┌───────────────┐       │       │
│  │   │ Deriver   │ ← │ Violation │   │    Report     │       │       │
│  │   │  推导器   │   │   检测    │   │   生成器      │       │       │
│  │   └───────────┘   └───────────┘   └───────────────┘       │       │
│  │                                                              │       │
│  └─────────────────────────────────────────────────────────────┘       │
│                                                                         │
│  输出:                                                                  │
│  ├── constraint-report.json    → 违规报告                              │
│  ├── 告警/阻断                → pre-commit 集成                       │
│  ├── 推导结果                 → LPP/LTP 支持                         │
│  └── 覆盖度矩阵               → Protocol-T 验证                     │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 3. 核心组件设计

### 3.1 规则定义层 (rules/)

#### 3.1.1 元规则约束 (meta-rules.yaml)

```yaml
# L0 元规则检查
version: "1.0"
layer: "L0"

rules:
  - id: "R001"
    name: "资源规则检查"
    description: "验证资源分配是否合理"
    condition:
      type: "derivation"
      expression: "Resource ⊢"  # 检查资源是否有派生
    severity: "critical"
    action:
      message: "违反R-资源元规则"
      block: true

  - id: "T001"
    name: "时间规则检查"
    description: "验证时间分配是否合理"
    condition:
      type: "derivation"
      expression: "Time ⊢"
    severity: "critical"

  - id: "I001"
    name: "中断规则检查"
    description: "验证中断处理是否合规"
    condition:
      type: "derivation"
      expression: "Interrupt ⊢"
    severity: "high"
```

#### 3.1.2 层级流向约束 (layer-flow.yaml)

```yaml
# 层级流向规则
version: "1.0"
layer: "L2"

rules:
  - id: "LF001"
    name: "禁止逆流"
    description: "低层级不能直接依赖高层级"
    condition:
      type: "layer_flow"
      pattern: "L0→L3"  # 禁止 L0 直接依赖 L3
      direction: "reverse"
    severity: "critical"
    action:
      message: "公理层不可直接依赖运营层"
      block: true

  - id: "LF002"
    name: "必经过渡"
    description: "层级跳跃需要中间层"
    condition:
      type: "layer_jump"
      max_jump: 2  # 最多跳跃2层
    severity: "high"

  - id: "LF003"
    name: "元规则优先"
    description: "L0 规则必须被所有层遵守"
    condition:
      type: "dependency"
      source: "L0"
      target: "all"
    severity: "critical"
```

#### 3.1.3 十柱覆盖约束 (protocol-t.yaml)

```yaml
# Protocol-T 自动验证
version: "1.0"
layer: "L1"

rules:
  - id: "PT001"
    name: "Tier-1 必检"
    description: "00, 02, 03 必须100%覆盖"
    condition:
      type: "coverage"
      tier: 1
      threshold: 1.0  # 100%
    severity: "critical"
    action:
      message: "Tier-1 覆盖度未达标"

  - id: "PT002"
    name: "综合覆盖度"
    description: "综合评分必须≥60%"
    condition:
      type: "coverage"
      tier: "all"
      threshold: 0.6
    severity: "high"

  - id: "PT003"
    name: "豁免说明"
    description: "未达标时必须说明理由"
    condition:
      type: "exemption"
      required: true
    severity: "medium"
```

#### 3.1.4 Bootstrap 闭环约束 (bootstrap.yaml)

```yaml
# Bootstrap 闭环验证
version: "1.0"
layer: "L-1"

rules:
  - id: "BS001"
    name: "维度闭环"
    description: "12维度必须形成闭环"
    condition:
      type: "bootstrap"
      expression: "ℒ ⟲"  # 所有维度闭环
      dimensions: ["Being", "Dynamics", "Cognition", "Constraint"]
    severity: "critical"
    action:
      message: "维度网络不完整"
      block: true

  - id: "BS002"
    name: "自举验证"
    description: "系统必须能自我验证"
    condition:
      type: "self_derivation"
      expression: "S ⊢ S"  # 自指
    severity: "critical"

  - id: "BS003"
    name: "依赖环检测"
    description: "检测循环依赖"
    condition:
      type: "cycle"
      expression: "⟲"
    severity: "high"
```

### 3.2 引擎实现层 (engine/)

#### 3.2.1 GraphLoader

```python
# engine/loader.py
from pathlib import Path
import json

class GraphLoader:
    """加载 .brain/graph.json 图谱数据"""

    def __init__(self, brain_dir: Path = None):
        self.brain_dir = brain_dir or Path(".brain")
        self.graph_path = self.brain_dir / "graph.json"

    def load(self) -> dict:
        """加载图谱数据"""
        with open(self.graph_path) as f:
            return json.load(f)

    def get_nodes(self, layer_filter: list = None) -> dict:
        """获取节点，支持层级过滤"""
        graph = self.load()
        nodes = graph.get("nodes", {})
        if layer_filter:
            return {k: v for k, v in nodes.items()
                   if v.get("layer") in layer_filter}
        return nodes

    def get_edges(self, node: str = None) -> list:
        """获取边"""
        graph = self.load()
        edges = graph.get("edges", [])
        if node:
            return [e for e in edges
                   if e["source"] == node or e["target"] == node]
        return edges

    def find_islands(self) -> list:
        """识别孤岛文件"""
        nodes = self.get_nodes()
        edges = self.get_edges()
        connected = set()
        for e in edges:
            connected.add(e["source"])
            connected.add(e["target"])
        return [n for n in nodes if n not in connected]
```

#### 3.2.2 PrimitivesParser

```python
# engine/parser.py
import re

class PrimitivesParser:
    """解析 primitives 形式化符号"""

    SYMBOL_MAPPING = {
        # 集合论
        '∈': 'member_of',
        '⊆': 'subset_of',
        '∪': 'union',
        '∩': 'intersection',

        # 逻辑
        '¬': 'not',
        '∧': 'and',
        '∀': 'for_all',
        '∃': 'exists',

        # 关系（核心）
        '⊢': 'derives',        # 推导
        '⊣': 'depends_on',     # 依赖
        '⊕': 'conflicts',      # 冲突
        '⟲': 'bootstrap',      # 闭环
        '⇸': 'validates',     # 验证
        '→': 'flows_to',       # 流向

        # 时序
        '◁': 'precedes',
        '▷': 'follows',
    }

    def parse(self, expression: str) -> dict:
        """解析表达式为 AST"""
        # 简单的表达式解析
        # 例如: "Being ⊢ Dynamics" -> {"op": "derives", "left": "Being", "right": "Dynamics"}
        for symbol, name in self.SYMBOL_MAPPING.items():
            if symbol in expression:
                parts = expression.split(symbol)
                if len(parts) == 2:
                    return {
                        "op": name,
                        "left": parts[0].strip(),
                        "right": parts[1].strip(),
                        "symbol": symbol
                    }
        return {"raw": expression}

    def normalize(self, text: str) -> str:
        """规范化文本中的符号"""
        result = text
        for symbol, name in self.SYMBOL_MAPPING.items():
            result = result.replace(symbol, f"[{name}]")
        return result
```

#### 3.2.3 RuleEvaluator

```python
# engine/evaluator.py
from pathlib import Path
import yaml
from dataclasses import dataclass
from typing import List, Optional

@dataclass
class Violation:
    rule_id: str
    rule_name: str
    message: str
    severity: str
    source: Optional[str] = None
    target: Optional[str] = None

class RuleEvaluator:
    """规则评估器 - 核心组件"""

    def __init__(self, rules_dir: Path, graph_loader):
        self.rules_dir = rules_dir
        self.graph_loader = graph_loader
        self.rules = self._load_rules()

    def _load_rules(self) -> dict:
        """加载所有规则文件"""
        rules = {}
        for yaml_file in self.rules_dir.glob("*.yaml"):
            with open(yaml_file) as f:
                data = yaml.safe_load(f)
                rules[yaml_file.stem] = data
        return rules

    def evaluate(self, target: str = None, rule_filter: list = None) -> dict:
        """执行约束检查"""
        violations = []

        # 遍历所有规则
        for rule_name, rule_data in self.rules.items():
            if rule_filter and rule_name not in rule_filter:
                continue

            for rule in rule_data.get("rules", []):
                result = self._evaluate_rule(rule, target)
                if result:
                    violations.extend(result)

        return {
            "violations": violations,
            "total_rules": sum(len(r.get("rules", [])) for r in self.rules.values()),
            "violation_count": len(violations)
        }

    def _evaluate_rule(self, rule: dict, target: str = None) -> List[Violation]:
        """评估单条规则"""
        condition = rule.get("condition", {})
        condition_type = condition.get("type")

        if condition_type == "layer_flow":
            return self._check_layer_flow(rule, target)
        elif condition_type == "derivation":
            return self._check_derivation(rule, target)
        elif condition_type == "bootstrap":
            return self._check_bootstrap(rule)
        elif condition_type == "coverage":
            return self._check_coverage(rule)

        return []

    def _check_layer_flow(self, rule: dict, target: str = None) -> List[Violation]:
        """检查层级流向"""
        violations = []
        edges = self.graph_loader.get_edges(target)
        pattern = rule["condition"].get("pattern", "")

        # 例如: "L0→L3" 禁止
        if "→" in pattern:
            src, tgt = pattern.split("→")
            for edge in edges:
                if edge.get("layer_flow") == pattern:
                    violations.append(Violation(
                        rule_id=rule["id"],
                        rule_name=rule["name"],
                        message=rule["action"]["message"],
                        severity=rule["severity"],
                        source=edge["source"],
                        target=edge["target"]
                    ))

        return violations

    def _check_derivation(self, rule: dict, target: str = None) -> List[Violation]:
        """检查推导关系"""
        # 实现推导检查逻辑
        return []

    def _check_bootstrap(self, rule: dict) -> List[Violation]:
        """检查 Bootstrap 闭环"""
        # 实现闭环检测
        return []

    def _check_coverage(self, rule: dict) -> List[Violation]:
        """检查覆盖度"""
        # 实现 Protocol-T 覆盖度检查
        return []
```

#### 3.2.4 Deriver

```python
# engine/derive.py
from typing import Optional

class Deriver:
    """形式化推导器"""

    def __init__(self, graph_loader, parser):
        self.graph = graph_loader
        self.parser = parser

    def derive(self, expression: str) -> dict:
        """执行形式化推导

        例如:
        - 输入: "Being ⊢ Dynamics"
        - 输出: {"result": True, "path": ["Being", "Dynamics"]}

        - 输入: "Will ⊕ Constraint"
        - 输出: {"result": True, "type": "conflict", "suggestion": "Prime_Directive"}

        - 输入: "ℒ ⟲"
        - 输出: {"result": True, "closure": "complete"}
        """
        ast = self.parser.parse(expression)

        if ast.get("op") == "derives":
            return self._derive_entailment(ast)
        elif ast.get("op") == "conflicts":
            return self._derive_conflict(ast)
        elif ast.get("op") == "bootstrap":
            return self._derive_bootstrap(ast)

        return {"result": False, "error": "unknown operation"}

    def _derive_entailment(self, ast: dict) -> dict:
        """推导 entailment (⊢)"""
        left = ast.get("left")
        right = ast.get("right")

        # 查询图中是否存在从 left 到 right 的推导边
        edges = self.graph.get_edges()
        for edge in edges:
            if (edge.get("source") == left and
                edge.get("target") == right and
                edge.get("relation") in ["derives", "⊢"]):
                return {
                    "result": True,
                    "path": [left, right],
                    "relation": "⊢"
                }

        return {"result": False, "path": [], "reason": "no derivation edge found"}

    def _derive_conflict(self, ast: dict) -> dict:
        """推导冲突 (⊕)"""
        left = ast.get("left")
        right = ast.get("right")

        edges = self.graph.get_edges()
        for edge in edges:
            if (edge.get("source") == left and
                edge.get("target") == right and
                edge.get("relation") in ["conflicts", "⊕"]):
                return {
                    "result": True,
                    "type": "conflict",
                    "pair": [left, right],
                    "suggestion": "resolve via Prime_Directive"
                }

        return {"result": False, "type": "no_conflict"}

    def _derive_bootstrap(self, ast: dict) -> dict:
        """推导 Bootstrap 闭环 (⟲)"""
        dimensions = ast.get("dimensions",
            ["Being", "Dynamics", "Cognition", "Constraint"])

        # 检查是否所有维度都相互连接
        edges = self.graph.get_edges()

        # 简化检查：验证每个维度都有出边和入边
        connected = set()
        for edge in edges:
            connected.add(edge["source"])
            connected.add(edge["target"])

        missing = [d for d in dimensions if d not in connected]

        return {
            "result": len(missing) == 0,
            "closure": "complete" if not missing else "incomplete",
            "missing": missing
        }
```

### 3.3 CLI 入口

```python
# cli.py
#!/usr/bin/env python3
"""约束层统一CLI入口"""

import argparse
import sys
from pathlib import Path

# 添加当前目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from engine.loader import GraphLoader
from engine.parser import PrimitivesParser
from engine.evaluator import RuleEvaluator
from engine.derive import Deriver

def cmd_check(args):
    """执行约束检查"""
    brain_dir = Path(args.brain_dir) if args.brain_dir else Path(".brain")
    rules_dir = Path(__file__).parent / "rules"

    loader = GraphLoader(brain_dir)
    evaluator = RuleEvaluator(rules_dir, loader)

    result = evaluator.evaluate(
        target=args.target,
        rule_filter=args.rules
    )

    print(f"检查完成:")
    print(f"  总规则数: {result['total_rules']}")
    print(f"  违规数: {result['violation_count']}")

    if result['violations']:
        print("\n违规详情:")
        for v in result['violations']:
            print(f"  [{v.severity}] {v.rule_name}: {v.message}")
            if v.source:
                print(f"    {v.source} → {v.target}")

    return 1 if result['violations'] else 0

def cmd_derive(args):
    """执行形式化推导"""
    brain_dir = Path(args.brain_dir) if args.brain_dir else Path(".brain")

    loader = GraphLoader(brain_dir)
    parser = PrimitivesParser()
    deriver = Deriver(loader, parser)

    result = deriver.derive(args.expression)

    print(f"推导结果:")
    print(f"  输入: {args.expression}")
    print(f"  输出: {result}")

    return 0 if result.get("result") else 1

def cmd_report(args):
    """生成约束报告"""
    # 报告生成逻辑
    pass

def main():
    parser = argparse.ArgumentParser(description="统一约束框架 CLI")
    subparsers = parser.add_subparsers(dest="command", help="子命令")

    # check 子命令
    check_parser = subparsers.add_parser("check", help="执行约束检查")
    check_parser.add_argument("--brain-dir", help=".brain 目录路径")
    check_parser.add_argument("--target", help="目标节点")
    check_parser.add_argument("--rules", nargs="+", help="指定规则")
    check_parser.set_defaults(func=cmd_check)

    # derive 子命令
    derive_parser = subparsers.add_parser("derive", help="形式化推导")
    derive_parser.add_argument("--brain-dir", help=".brain 目录路径")
    derive_parser.add_argument("expression", help="推导表达式")
    derive_parser.set_defaults(func=cmd_derive)

    # report 子命令
    report_parser = subparsers.add_parser("report", help="生成报告")
    report_parser.set_defaults(func=cmd_report)

    args = parser.parse_args()

    if hasattr(args, "func"):
        sys.exit(args.func(args))
    else:
        parser.print_help()
        sys.exit(1)

if __name__ == "__main__":
    main()
```

---

## 4. 与现有工具的集成

### 4.1 synapse.py 集成

```python
# 在 synapse.py 中添加约束引擎调用

def cmd_health(args):
    # 原有逻辑...

    # 新增：调用约束引擎
    if args.constraint_check:
        from engine.loader import GraphLoader
        from engine.evaluator import RuleEvaluator

        loader = GraphLoader()
        rules_dir = Path(__file__).parent / ".." / "04-governance" / "04-constraints" / "rules"

        if rules_dir.exists():
            evaluator = RuleEvaluator(rules_dir, loader)
            result = evaluator.evaluate()

            data["constraint_violations"] = result["violations"]
            data["constraint_status"] = "PASS" if result["violation_count"] == 0 else "FAIL"
```

### 4.2 governance_check.py 集成

```python
# 替换原有检查逻辑，使用约束层

def check_file_compliance(filepath, rules):
    # 原有逻辑...

    # 新增：调用约束引擎进行元数据检查
    from engine.loader import GraphLoader
    from engine.evaluator import RuleEvaluator

    rules_dir = Path(__file__).parent.parent / "04-governance" / "04-constraints" / "rules"

    if rules_dir.exists():
        loader = GraphLoader()
        evaluator = RuleEvaluator(rules_dir / "metadata.yaml", loader)

        # 检查当前文件
        rel_path = Path(filepath).relative_to(root)
        result = evaluator.evaluate(target=str(rel_path))

        errors.extend(result["violations"])
```

### 4.3 pre-commit hook 集成

```bash
#!/bin/bash
# hooks/pre-commit 中添加约束检查

echo "🔍 执行约束检查..."
python3 04-governance/04-constraints/cli.py check --rules meta-rules layer-flow

if [ $? -ne 0 ]; then
    echo "❌ 约束检查未通过"
    exit 1
fi

echo "✅ 约束检查通过"
```

---

## 5. 规则能力矩阵

| 约束类型 | 符号 | 规则文件 | 引擎实现 | 优先级 |
|:---|:---|:---|:---|:---|
| **层级流向** | ⊢→ | layer-flow.yaml | _check_layer_flow | P0 |
| **元规则R** | R→ | meta-rules.yaml | _check_derivation | P0 |
| **元规则T** | T→ | meta-rules.yaml | _check_derivation | P0 |
| **元规则I** | I→ | meta-rules.yaml | _check_derivation | P0 |
| **十柱覆盖** | ⊙ | protocol-t.yaml | _check_coverage | P1 |
| **命名规范** | ≡ | naming.yaml | _check_pattern | P1 |
| **Bootstrap** | ⟲ | bootstrap.yaml | _check_bootstrap | P1 |
| **冲突检测** | ⊕ | conflict.yaml | _check_conflict | P2 |
| **推导验证** | ⇸ | derivation.yaml | _check_validation | P2 |

---

## 6. 实施计划

### 6.1 时间线

| 阶段 | 周 | 任务 | 产出 | 依赖 |
|:---|:---:|:---|:---|:---|
| **Phase 1** | Week 1 | 目录结构搭建 + constraint.md | 约束层宪法 | - |
| **Phase 1** | Week 1 | loader.py + graph.json 集成 | 图谱加载器 | graph.json |
| **Phase 2** | Week 2 | parser.py + 符号映射 | 符号解析器 | primitives.md |
| **Phase 2** | Week 2 | evaluator.py 基础框架 | 规则评估器 | Phase 1 |
| **Phase 3** | Week 3 | meta-rules.yaml + layer-flow.yaml | 首批规则 | Phase 2 |
| **Phase 3** | Week 3 | _check_layer_flow 实现 | 层级检查 | Phase 2 |
| **Phase 4** | Week 4 | naming.yaml + metadata.yaml | 扩展规则 | Phase 3 |
| **Phase 4** | Week 4 | derive.py + _check_derivation | 推导引擎 | Phase 2 |
| **Phase 5** | Week 5 | bootstrap.yaml + 闭环检测 | 闭环验证 | Phase 4 |
| **Phase 5** | Week 5 | protocol-t.yaml + 覆盖度检查 | 十柱验证 | Phase 3 |
| **Phase 6** | Week 6 | CLI 入口 + 与现有工具集成 | 统一入口 | Phase 1-5 |
| **Phase 7** | Week 7 | pre-commit hook + 测试 | CI/CD集成 | Phase 6 |
| **Phase 8** | Week 8 | 文档 + 优化 | 可运行系统 | Phase 7 |

**预估总工时：8周（可并行推进）**

### 6.2 里程碑

| 里程碑 | 时间 | 验收标准 |
|:---|:---:|:---|
| **M1** | Week 2 | 图谱加载 + 基础评估框架可用 |
| **M2** | Week 4 | 核心规则(lf/meta)执行正常 |
| **M3** | Week 6 | CLI 统一入口完成 |
| **M4** | Week 8 | 与现有工具集成完成，系统可运行 |

---

## 7. 风险评估

### 7.1 技术风险

| 风险 | 等级 | 缓解措施 |
|:---|:---:|:---|
| 形式化推理复杂度 | 🟠 中 | 限定推理深度，分阶段实现 |
| 循环依赖检测性能 | 🟠 中 | 图算法优化，设置超时 |
| 规则配置维护性 | 🟡 低 | YAML + 版本控制 |
| 与现有工具冲突 | 🟢 低 | 增量集成，非替代 |

### 7.2 治理风险

| 风险 | 等级 | 缓解措施 |
|:---|:---:|:---|
| 约束层自身需被验证 | 🟠 中 | 形式化自举验证 |
| 规则变更影响现有流程 | 🟡 低 | 增量部署，充分测试 |

### 7.3 资源风险

| 资源 | 当前 | 需要 | 差距 |
|:---|:---:|:---:|:---:|
| 开发人力 | - | 1 Agent | 需申请 |
| Token 预算 | 8K/任务 | +500/检查 | 需规划 |

---

## 8. 收益分析

### 8.1 量化收益

| 指标 | 当前 | 实施后 | 改善 |
|:---|:---:|:---:|:---:|
| **元规则检查** | 人工(100%) | 自动(90%) | 效率提升10x |
| **十柱覆盖验证** | 人工 自动(80%) | 效率(100%) |提升5x |
| **层级违规检测** | 部分自动 | 全面自动 | 覆盖率+40% |
| **Bootstrap验证** | 无 | 自动 | 从0到1 |
| **冲突检测** | 无 | 自动 | 从0到1 |

### 8.2 战略收益

1. **支撑 Protocol-T** — 十柱覆盖自动化，技术保障
2. **统一工具链** — 散落工具整合，降低维护成本
3. **形式化推理能力** — 支持 ⊢⊕⟲ 符号推导
4. **自洽性保障** — Bootstrap 闭环自动化

---

## 9. 待决定事项

1. **实施优先级**：是否按上述8周计划执行？
2. **资源分配**：由哪个 Worker 负责开发？
3. **首批规则范围**：是否聚焦 L0 元规则 + 层级流向？
4. **与现有工具集成策略**：增量还是替换？

---

## 10. 变更管理流程

### 10.1 规则变更

| 变更类型 | 审批权限 | 流程 |
|:---|:---|:---|
| **重大变更** | @Prime | RFC提案 → 审议 → 批准 |
| **增量规则** | @CTO | PR → 代码审查 → 合并 |
| **配置调整** | @Keeper | 直接修改 → 记录 |

**重大变更定义**：
- 规则数量增加超过 20%
- 涉及 L0 元规则修改
- 影响现有工具集成方式
- 修改引擎核心逻辑

### 10.2 引擎升级

- 引擎代码变更走标准 RFC 流程
- 兼容性变更需向后兼容测试
- 版本号遵循语义化版本 (semver)

### 10.3 版本管理

```
规则版本格式: major.minor.patch
├── major: 重大结构变化（如新增约束类型）
├── minor: 新增规则（向后兼容）
└── patch: 规则参数调整

引擎版本: 与规则版本独立管理
```

---

## 11. 角色与职责

### 11.1 角色矩阵

| 角色 | 职责 | 审批权 | 管辖范围 |
|:---|:---|:---|:---|
| **@Prime** | 约束层宪法审批 | 重大变更批准 | 规则宪法 |
| **@CTO** | 日常规则审批 | 增量规则批准 | rules/*.yaml |
| **@Keeper** | 引擎维护开发 | 代码合并 | engine/*, cli.py |
| **@Worker** | 规则执行使用 | 使用权 | 日常使用 |

### 11.2 协作流程

```
规则变更流程:

@Worker 提出 → @CTO 审查 → @Keeper 技术评审
                                      ↓
                              @Prime (如需重大)
                                      ↓
                              合并 → 发布
```

### 11.3 问责机制

- 规则错误导致系统故障 → @CTO 负责
- 引擎缺陷导致误报/漏报 → @Keeper 负责
- 违规操作 → @Worker 负责

---

## 12. 约束层自省

### 12.1 元约束问题

⚠️ **约束层自身不能形成"元约束的约束"——这会陷入无限递归**

```
避免情况:
约束层 → 检查约束层 → 检查约束层的约束 → ... (无限)

正确做法:
约束层 → 检查其他层 → 不检查自己
```

### 12.2 约束数量限制

```
建议约束规则数量控制在 20 条以内

理由:
├── 过多规则会降低执行效率
├── 规则维护复杂度指数增长
└── 违背 KISS 原则
```

### 12.3 自举验证

约束层自身需要被验证，但不通过自身规则：

```
验证方式:
├── 通过外部工具（如 synapse.py）验证
├── 通过人工抽检
└── 通过 Protocol-T 间接验证
```

### 12.4 退出机制

如约束层项目失败：

1. **回退到现有工具链** — 所有功能由原工具链支持
2. **规则配置保留** — 可被其他工具引用
3. **引擎代码归档** — 保留以备后用

---

## 13. 参考文档

| 文档 | 位置 | 关联 |
|:---|:---|:---|
| RFC: Constraint Engine v1.0 | `06-context/30-areas/rfc/active/rfc-constraint-engine-v1-20260215.md` | CE 原始提案 |
| primitives.md | `01-philosophy/02-dimensions/primitives.md` | 形式化符号 |
| graph.json | `.brain/graph.json` | 图谱数据 |
| Protocol-T | `04-governance/02-protocols/protocol-t-ten-pillar.md` | 十柱协议 |
| META_RULES | `02-heaven/03-constraint/meta-rules.md` | L0 元规则 |
| 可行性分析 | `09-output/01-09-output/01-reports/constraint-engine-feasibility-analysis.md` | 前期分析 |

---

*RFC Version: 1.1*
*Author: @Worker-Claude*
*Layer: L3.5 (Constraint Layer)*
*Created: 2026-02-15*
*Updated: 2026-02-15*

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
