"""
RuleEvaluator - 规则评估器

加载并执行 YAML 规则配置
支持 layer_flow、derivation、bootstrap、coverage 等约束类型
支持策略文件 (.policy) - security_policy, access_control_policy, resource_policy
"""

import sys
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

import yaml


class Severity(Enum):
    """严重级别"""

    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


@dataclass
class Violation:
    """违规记录"""

    rule_id: str
    rule_name: str
    message: str
    severity: str
    source: str | None = None
    target: str | None = None
    layer: str | None = None
    details: dict | None = None


@dataclass
class EvaluationResult:
    """评估结果"""

    total_rules: int
    violation_count: int
    violations: list[Violation]
    passed: bool
    blocked: bool


class RuleEvaluator:
    """规则评估器"""

    def __init__(self, rules_dir: Path, graph_loader=None):
        """
        初始化评估器

        Args:
            rules_dir: rules/ 目录路径
            graph_loader: GraphLoader 实例（可选）
        """
        self.rules_dir = Path(rules_dir)
        self.graph_loader = graph_loader
        self.rules = self._load_rules()

    def _load_rules(self) -> dict:
        """加载所有规则文件"""
        rules = {}
        if not self.rules_dir.exists():
            return rules

        for yaml_file in self.rules_dir.glob("*.yaml"):
            try:
                with open(yaml_file, encoding="utf-8") as f:
                    data = yaml.safe_load(f)
                    rules[yaml_file.stem] = data
            except Exception as e:
                print(f"Warning: Failed to load {yaml_file}: {e}")

        return rules

    def reload_rules(self):
        """重新加载规则"""
        self.rules = self._load_rules()

    def evaluate(self, target: str = None, rule_filter: list[str] = None) -> EvaluationResult:
        """
        执行约束检查

        Args:
            target: 目标节点（可选）
            rule_filter: 规则文件过滤列表（可选）

        Returns:
            EvaluationResult 对象
        """
        violations = []
        total_rules = 0

        # 遍历所有规则
        for rule_name, rule_data in self.rules.items():
            # 规则过滤
            if rule_filter and rule_name not in rule_filter:
                continue

            rules_list = rule_data.get("rules", [])
            total_rules += len(rules_list)

            for rule in rules_list:
                # 检查规则是否启用
                if not rule.get("enabled", True):
                    continue

                # 执行规则检查
                results = self._evaluate_rule(rule, target)
                violations.extend(results)

        # 判断是否阻断
        blocked = any(v.severity == "critical" for v in violations)

        return EvaluationResult(
            total_rules=total_rules,
            violation_count=len(violations),
            violations=violations,
            passed=len(violations) == 0,
            blocked=blocked,
        )

    def _evaluate_rule(self, rule: dict, target: str = None) -> list[Violation]:
        """评估单条规则"""
        condition = rule.get("condition", {})
        condition_type = condition.get("type")

        if condition_type == "layer_flow":
            return self._check_layer_flow(rule, target)
        elif condition_type == "layer_jump":
            return self._check_layer_jump(rule, target)
        elif condition_type == "derivation":
            return self._check_derivation(rule, target)
        elif condition_type == "bootstrap":
            return self._check_bootstrap(rule)
        elif condition_type == "coverage":
            return self._check_coverage(rule)
        elif condition_type == "pattern":
            return self._check_pattern(rule, target)
        elif condition_type == "exemption":
            return self._check_exemption(rule, target)

        return []

    def _check_layer_flow(self, rule: dict, target: str = None) -> list[Violation]:
        """检查层级流向"""
        violations = []
        condition = rule.get("condition", {})
        pattern = condition.get("pattern", "")
        direction = condition.get("direction", "forward")

        # 获取豁免配置
        exemptions = rule.get("exemptions", [])

        if not self.graph_loader:
            return violations

        try:
            edges = self.graph_loader.get_edges(node=target)
        except Exception:
            return violations

        # 解析模式，如 "L0→L3"
        if "→" in pattern:
            src_pattern, tgt_pattern = pattern.split("→")

            for edge in edges:
                flow = edge.layer_flow
                if "→" not in flow:
                    continue

                src_layer, tgt_layer = flow.split("→")

                # 检查豁免
                if self._is_exempted(edge.source, exemptions):
                    continue

                # 正向检查：src → target
                if direction == "forward":
                    if self._match_layer(src_layer, src_pattern) and self._match_layer(
                        tgt_layer, tgt_pattern
                    ):
                        violations.append(
                            Violation(
                                rule_id=rule["id"],
                                rule_name=rule["name"],
                                message=rule.get("action", {}).get(
                                    "message", "Layer flow violation"
                                ),
                                severity=rule.get("severity", "high"),
                                source=edge.source,
                                target=edge.target,
                                layer=src_layer,
                                details={"flow": flow, "pattern": pattern},
                            )
                        )

                # 反向检查：禁止低层级依赖高层级 (L3→L0)
                elif direction == "reverse":
                    # pattern = "L3→L0" 意思是禁止 L3 指向 L0
                    # 检查边的 layer_flow 是否等于 pattern
                    if self._match_layer(src_layer, src_pattern) and self._match_layer(
                        tgt_layer, tgt_pattern
                    ):
                        violations.append(
                            Violation(
                                rule_id=rule["id"],
                                rule_name=rule["name"],
                                message=rule.get("action", {}).get(
                                    "message", "Reverse layer flow violation"
                                ),
                                severity=rule.get("severity", "critical"),
                                source=edge.source,
                                target=edge.target,
                                layer=src_layer,
                                details={"flow": flow, "pattern": pattern},
                            )
                        )

        return violations

    def _is_exempted(self, source: str, exemptions: list[dict]) -> bool:
        """检查源是否豁免"""
        if not exemptions:
            return False

        for exemption in exemptions:
            # 精确匹配
            if "source" in exemption:
                if source == exemption["source"]:
                    return True
            # 模式匹配
            if "source_pattern" in exemption:
                import fnmatch

                if fnmatch.fnmatch(source, exemption["source_pattern"]):
                    return True

        return False

    def _match_layer(self, layer: str, pattern: str) -> bool:
        """匹配层级模式"""
        if pattern == "*":
            return True
        if pattern.endswith("*"):
            prefix = pattern[:-1]
            return layer.startswith(prefix)
        return layer == pattern

    def _check_derivation(self, rule: dict, target: str = None) -> list[Violation]:
        """检查推导关系"""
        violations = []
        condition = rule.get("condition", {})
        required_source = condition.get("required_source")

        if not self.graph_loader or not target:
            return violations

        try:
            # 获取入边（依赖关系）
            edges = self.graph_loader.get_edges(node=target, direction="in")
            has_derivation = False

            for edge in edges:
                if edge.type == "derivation":
                    if required_source:
                        if self._match_layer(edge.source_layer, required_source):
                            has_derivation = True
                            break
                    else:
                        has_derivation = True
                        break

            if not has_derivation:
                violations.append(
                    Violation(
                        rule_id=rule["id"],
                        rule_name=rule["name"],
                        message=rule.get("action", {}).get(
                            "message", "Missing required derivation"
                        ),
                        severity=rule.get("severity", "high"),
                        target=target,
                        details={"required_source": required_source},
                    )
                )

        except Exception as e:
            print(f"Warning: Derivation check failed: {e}")

        return violations

    def _check_bootstrap(self, rule: dict) -> list[Violation]:
        """检查 Bootstrap 闭环 (支持多节点深度检测)"""
        violations = []
        if not self.graph_loader:
            return violations

        try:
            # 获取所有节点
            nodes = self.graph_loader.get_nodes()
            adj = {node.id: [] for node in nodes}

            # 构建邻接表 (仅关注逻辑/推导边)
            for node in nodes:
                edges = self.graph_loader.get_edges(node=node.id, direction="out")
                for edge in edges:
                    if edge.type in ["derivation", "dependency"]:
                        if edge.target in adj:
                            adj[node.id].append(edge.target)

            # Tarjan 或 DFS 检测环
            visited = set()
            stack = set()
            path = []

            def find_cycle(u):
                visited.add(u)
                stack.add(u)
                path.append(u)

                for v in adj.get(u, []):
                    if v not in visited:
                        if find_cycle(v):
                            return True
                    elif v in stack:
                        # 发现环
                        cycle_path = path[path.index(v) :] + [v]
                        violations.append(
                            Violation(
                                rule_id=rule["id"],
                                rule_name=rule["name"],
                                message=f"Circular dependency detected: {' -> '.join(cycle_path)}",
                                severity=rule.get("severity", "medium"),
                                source=u,
                                target=v,
                                details={"path": cycle_path},
                            )
                        )
                        return True

                stack.remove(u)
                path.pop()
                return False

            for node in nodes:
                if node.id not in visited:
                    find_cycle(node.id)

        except Exception as e:
            print(f"Warning: Bootstrap check failed: {e}")

        return violations

    def _check_coverage(self, rule: dict) -> list[Violation]:
        """检查覆盖度 (加权 Protocol-T 检查)"""
        violations = []
        condition = rule.get("condition", {})
        min_coverage = condition.get("min_coverage", 0.8)
        target_layer = condition.get("target_layer")
        # 权重配置：核心协议节点权重更高
        weights = rule.get("weights", {"protocol": 2.0, "default": 1.0})

        if not self.graph_loader:
            return violations

        try:
            nodes = self.graph_loader.get_nodes()
            total_weighted_points = 0.0
            covered_weighted_points = 0.0

            for node in nodes:
                if target_layer and not self._match_layer(node.layer, target_layer):
                    continue

                # 1. 基础类型权重
                node_type = node.node_type
                if node.metadata and "type" in node.metadata:
                    node_type = node.metadata["type"]

                weight = weights.get(node_type, weights.get("default", 1.0))

                # 2. 语义深度权重：更深层级的协议节点重要性更高
                depth = node.metadata.get("depth", 1) if node.metadata else 1
                semantic_multiplier = 1.0 + (0.1 * depth)
                final_weight = weight * semantic_multiplier

                total_weighted_points += final_weight

                # 检查是否有入边（被覆盖）
                # 语义增强：不仅检查入边，还检查入边的语义类型
                edges = self.graph_loader.get_edges(node=node.id, direction="in")
                if edges:
                    # 如果被核心推导边覆盖，计为全分；否则按 0.5 计分
                    has_strong_link = any(e.type == "derivation" for e in edges)
                    covered_weighted_points += (
                        final_weight if has_strong_link else (final_weight * 0.5)
                    )

            if total_weighted_points > 0:
                coverage = covered_weighted_points / total_weighted_points
                if coverage < min_coverage:
                    violations.append(
                        Violation(
                            rule_id=rule["id"],
                            rule_name=rule["name"],
                            message=f"Weighted semantic coverage {coverage:.2%} below threshold {min_coverage:.2%}",
                            severity=rule.get("severity", "medium"),
                            details={"coverage": coverage, "threshold": min_coverage},
                        )
                    )

        except Exception as e:
            print(f"Warning: Coverage check failed: {e}")

        return violations

    def _check_layer_jump(self, rule: dict, target: str = None) -> list[Violation]:
        """检查层级跳跃"""
        violations = []
        condition = rule.get("condition", {})
        pattern = condition.get("pattern", "")
        max_gap = condition.get("max_gap", 2)

        if not self.graph_loader:
            return violations

        layer_order = {"L-2": 0, "L-1": 1, "L0": 2, "L1": 3, "L2": 4, "L3": 5, "L4": 6}

        try:
            edges = self.graph_loader.get_edges(node=target)
        except Exception:
            return violations

        # 解析模式，如 "L0→L4"
        if "→" in pattern:
            src_pattern, tgt_pattern = pattern.split("→")

            for edge in edges:
                flow = edge.layer_flow
                if "→" not in flow:
                    continue

                src_layer, tgt_layer = flow.split("→")

                # 检查是否匹配源和目标层级
                if self._match_layer(src_layer, src_pattern) and self._match_layer(
                    tgt_layer, tgt_pattern
                ):
                    src_rank = layer_order.get(src_layer, 6)
                    tgt_rank = layer_order.get(tgt_layer, 6)
                    gap = abs(tgt_rank - src_rank)

                    if gap > max_gap:
                        violations.append(
                            Violation(
                                rule_id=rule["id"],
                                rule_name=rule["name"],
                                message=rule.get("action", {}).get(
                                    "message", f"Layer jump exceeds {max_gap}"
                                ),
                                severity=rule.get("severity", "high"),
                                source=edge.source,
                                target=edge.target,
                                layer=f"{src_layer}→{tgt_layer}",
                                details={"gap": gap, "max_gap": max_gap},
                            )
                        )

        return violations

    def _check_pattern(self, rule: dict, target: str = None) -> list[Violation]:
        """检查模式匹配"""
        violations = []
        condition = rule.get("condition", {})
        pattern = condition.get("pattern", "")

        if not target:
            return violations

        import re

        try:
            if not re.match(pattern, target):
                violations.append(
                    Violation(
                        rule_id=rule["id"],
                        rule_name=rule["name"],
                        message=rule.get("action", {}).get("message", "Pattern mismatch"),
                        severity=rule.get("severity", "medium"),
                        source=target,
                    )
                )
        except re.error as e:
            print(f"Warning: Invalid regex pattern: {pattern}, {e}")

        return violations

    def _check_exemption(self, rule: dict, target: str = None) -> list[Violation]:
        """检查豁免说明"""
        violations = []
        condition = rule.get("condition", {})
        required_field = condition.get("required_field", "exemption_reason")

        if not self.graph_loader or not target:
            return violations

        try:
            node = self.graph_loader.get_node(target)
            if not node:
                return violations

            # 检查是否标记为豁免
            metadata = node.metadata or {}
            if metadata.get("exempted", False):
                # 如果豁免，必须有理由
                if not metadata.get(required_field):
                    violations.append(
                        Violation(
                            rule_id=rule["id"],
                            rule_name=rule["name"],
                            message=f"Exempted node missing {required_field}",
                            severity=rule.get("severity", "medium"),
                            target=target,
                        )
                    )
        except Exception:
            pass

        return violations

    def get_available_rules(self) -> list[dict]:
        """获取可用规则列表"""
        result = []
        for rule_name, rule_data in self.rules.items():
            layer = rule_data.get("layer", "unknown")
            rules_list = rule_data.get("rules", [])
            for r in rules_list:
                result.append(
                    {
                        "file": rule_name,
                        "id": r.get("id"),
                        "name": r.get("name"),
                        "layer": layer,
                        "severity": r.get("severity"),
                        "enabled": r.get("enabled", True),
                    }
                )
        return result


class PolicyEvaluator:
    """策略评估器 - 加载和执行 .policy 文件中的策略"""

    def __init__(self, policies_dir: Path = None, graph_loader=None):
        """
        初始化策略评估器

        Args:
            policies_dir: policies/ 目录路径，默认 04-governance/policies/
            graph_loader: GraphLoader 实例（可选）
        """
        if policies_dir is None:
            # 默认路径: 04-governance/policies/
            # evaluator.py is at: 08-infrastructure/02-systems/governance/constraints/engine/evaluator.py
            # Need to go up 6 levels: engine -> constraints -> governance -> 02-systems -> 08-infrastructure -> root
            root = Path(__file__).parent.parent.parent.parent.parent.parent
            policies_dir = root / "04-governance" / "policies"

        self.policies_dir = Path(policies_dir)
        self.policies_dir_abs = self.policies_dir.resolve()
        print(f"[PolicyEvaluator] Policies dir: {self.policies_dir_abs}")
        self.graph_loader = graph_loader
        self.policies = self._load_policies()
        self.config = self._load_config()

    def _load_config(self) -> dict:
        """加载系统配置"""
        config = {
            "enforcement": {
                "mode": "STRICT",
                "blocking_severities": ["critical", "high"],
                "audit_enabled": True,
            }
        }

        # 尝试从 config_manager 加载
        try:
            root = Path(__file__).parent.parent.parent.parent.parent
            sys.path.append(str(root))
            from config_manager import get_config

            cfg = get_config()
            if cfg:
                config["enforcement"]["mode"] = cfg.get("governance.enforcement.mode", "STRICT")
        except Exception:
            pass

        return config

    def _load_policies(self) -> dict:
        """加载所有策略文件"""
        policies = {}
        policies_dir = getattr(self, "policies_dir_abs", self.policies_dir)

        if not policies_dir.exists():
            print(f"[PolicyEvaluator] Warning: Policies dir not found: {policies_dir}")
            return policies

        for policy_file in policies_dir.glob("*.policy"):
            try:
                with open(policy_file, encoding="utf-8") as f:
                    data = yaml.safe_load(f)
                    policies[policy_file.stem] = data
                    print(f"[PolicyEvaluator] Loaded policy: {policy_file.name}")
            except Exception as e:
                print(f"[PolicyEvaluator] Warning: Failed to load {policy_file}: {e}")

        return policies

    def reload_policies(self):
        """重新加载策略"""
        self.policies = self._load_policies()

    def evaluate(
        self, target: str = None, policy_type: str = None, context: dict = None
    ) -> EvaluationResult:
        """
        执行策略评估

        Args:
            target: 目标节点（可选）
            policy_type: 策略类型过滤 (security|access_control|resource)
            context: 额外上下文信息

        Returns:
            EvaluationResult 对象
        """
        violations = []
        total_policies = 0

        # 策略类型到实际键的映射
        policy_key_map = {
            "security": "security_policy",
            "access_control": "access_control_policy",
            "resource": "resource_policy",
        }

        for _policy_name, policy_data in self.policies.items():
            # 策略类型过滤
            if policy_type:
                actual_key = policy_key_map.get(policy_type, policy_type)
                if actual_key not in policy_data:
                    continue

            # 安全策略
            if policy_type in [None, "security"]:
                security_rules = policy_data.get("security_policy", [])
                total_policies += len(security_rules)
                for rule in security_rules:
                    results = self._evaluate_security(rule, target, context)
                    violations.extend(results)

            # 访问控制策略
            if policy_type in [None, "access_control"]:
                access_rules = policy_data.get("access_control_policy", [])
                total_policies += len(access_rules)
                for rule in access_rules:
                    results = self._evaluate_access_control(rule, target, context)
                    violations.extend(results)

            # 资源策略
            if policy_type in [None, "resource"]:
                resource_rules = policy_data.get("resource_policy", [])
                total_policies += len(resource_rules)
                for rule in resource_rules:
                    results = self._evaluate_resource(rule, context)
                    violations.extend(results)

        # 判断是否阻断
        blocking_severities = self.config.get("enforcement", {}).get(
            "blocking_severities", ["critical"]
        )
        blocked = any(v.severity in blocking_severities for v in violations)

        return EvaluationResult(
            total_rules=total_policies,
            violation_count=len(violations),
            violations=violations,
            passed=len(violations) == 0,
            blocked=blocked,
        )

    def _evaluate_security(
        self, rule: dict, target: str = None, context: dict = None
    ) -> list[Violation]:
        """评估安全策略"""
        violations = []
        condition = rule.get("condition", {})
        condition_type = condition.get("type")
        operation = context.get("operation") if context else None

        # L0-Seal-Protection 检查
        if rule.get("id") == "sec-001":
            if target and target.startswith("L0/"):
                # 检查是否是禁止的操作
                forbidden_ops = condition.get("operation", ["WRITE", "DELETE", "MODIFY"])
                if operation in forbidden_ops:
                    action = rule.get("action", "BLOCK")
                    if action == "BLOCK":
                        violations.append(
                            Violation(
                                rule_id=rule["id"],
                                rule_name=rule["name"],
                                message=rule.get("description", "L0 layer is sealed"),
                                severity=rule.get("severity", "critical"),
                                target=target,
                                layer="L0",
                            )
                        )

        # Layer access 检查
        elif condition_type == "layer_access":
            target_layer = condition.get("target_layer")
            if target and target.startswith(target_layer):
                violations.append(
                    Violation(
                        rule_id=rule["id"],
                        rule_name=rule["name"],
                        message=rule.get("description"),
                        severity=rule.get("severity", "high"),
                        target=target,
                        layer=target_layer,
                    )
                )

        # Metric threshold 检查
        elif condition_type == "metric_threshold":
            metric = condition.get("metric")
            threshold = condition.get("threshold", 0.9)
            current_value = context.get(metric, 0) if context else 0

            if current_value >= threshold:
                violations.append(
                    Violation(
                        rule_id=rule["id"],
                        rule_name=rule["name"],
                        message=f"{metric} ({current_value}) exceeds threshold ({threshold})",
                        severity=rule.get("severity", "high"),
                        details={"metric": metric, "value": current_value, "threshold": threshold},
                    )
                )

        # Pattern 检查
        elif condition_type == "pattern":
            field = condition.get("field")
            pattern = condition.get("pattern")
            value = context.get(field, "") if context else ""

            import re

            if not re.match(pattern, str(value)):
                violations.append(
                    Violation(
                        rule_id=rule["id"],
                        rule_name=rule["name"],
                        message=f"{field} does not match pattern {pattern}",
                        severity=rule.get("severity", "medium"),
                        details={"field": field, "value": value, "pattern": pattern},
                    )
                )

        return violations

    def _evaluate_access_control(
        self, rule: dict, target: str = None, context: dict = None
    ) -> list[Violation]:
        """评估访问控制策略"""
        violations = []
        condition = rule.get("condition", {})
        condition_type = condition.get("type")

        # Layer access control
        if condition_type == "layer_access":
            target_layer = condition.get("target_layer")
            condition.get("operation", [])

            # 从 context 获取操作和层级
            current_layer = context.get("current_layer") if context else None
            current_operation = context.get("operation") if context else None

            if current_layer and target_layer:
                layer_order = {"L-2": 0, "L-1": 1, "L0": 2, "L1": 3, "L2": 4, "L3": 5, "L4": 6}
                current_rank = layer_order.get(current_layer, 0)
                target_rank = layer_order.get(target_layer, 0)

                # 检查是否尝试写入更高层级
                if current_rank < target_rank and current_operation in ["WRITE", "DELETE"]:
                    violations.append(
                        Violation(
                            rule_id=rule["id"],
                            rule_name=rule["name"],
                            message=f"Cannot {current_operation} from {current_layer} to {target_layer}",
                            severity=rule.get("severity", "high"),
                            details={"current_layer": current_layer, "target_layer": target_layer},
                        )
                    )

        # Cross-layer flow control
        if rule.get("id") == "acc-003":
            forbidden_flows = rule.get("forbidden_flows", [])
            source = context.get("source") if context else None
            target = context.get("target") if context else None

            for flow in forbidden_flows:
                if source == flow.get("source") and target in flow.get("target", []):
                    violations.append(
                        Violation(
                            rule_id=rule["id"],
                            rule_name=rule["name"],
                            message=f"Forbidden flow: {source} -> {target}",
                            severity=rule.get("severity", "high"),
                            source=source,
                            target=target,
                        )
                    )

        return violations

    def _evaluate_resource(self, rule: dict, context: dict = None) -> list[Violation]:
        """评估资源策略"""
        violations = []
        condition = rule.get("condition", {})
        condition_type = condition.get("type")

        # Resource threshold
        if condition_type == "resource_threshold":
            resource = condition.get("resource")
            threshold = condition.get("threshold", 0.9)
            current_value = context.get(resource, 0) if context else 0

            if current_value >= threshold:
                violations.append(
                    Violation(
                        rule_id=rule["id"],
                        rule_name=rule["name"],
                        message=f"{resource} resource usage ({current_value}) exceeds threshold ({threshold})",
                        severity=rule.get("severity", "medium"),
                        details={
                            "resource": resource,
                            "value": current_value,
                            "threshold": threshold,
                        },
                    )
                )

        return violations

    def check_l0_access(self, target: str, operation: str = "READ") -> bool:
        """
        检查 L0 访问权限

        Args:
            target: 目标路径
            operation: 操作类型

        Returns:
            是否允许访问
        """
        if not target.startswith("L0/"):
            return True

        # L0 只允许 READ 和 EXECUTE
        if operation in ["READ", "EXECUTE"]:
            return True

        # L0 写操作被阻止 - 这是安全策略
        result = self.evaluate(
            target=target,
            policy_type="security",
            context={"operation": operation},
        )

        # 如果有违规，则阻止访问
        if result.violation_count > 0:
            print(f"[PolicyEvaluator] L0 access blocked: {result.violations[0].message}")
            return False

        return True

    def get_policies(self) -> dict:
        """获取加载的策略"""
        return self.policies


def main():
    """CLI 测试入口"""
    import argparse

    parser = argparse.ArgumentParser(description="RuleEvaluator CLI")
    parser.add_argument("--rules-dir", type=str, help="Rules directory path")
    parser.add_argument("--target", type=str, help="Target node")
    parser.add_argument("--rules", nargs="+", help="Specific rule files")
    parser.add_argument("--list", action="store_true", help="List available rules")

    args = parser.parse_args()

    # 初始化
    rules_dir = Path(args.rules_dir) if args.rules_dir else Path(__file__).parent.parent / "rules"

    if args.list:
        evaluator = RuleEvaluator(rules_dir)
        rules = evaluator.get_available_rules()
        print("=== Available Rules ===")
        for r in rules:
            status = "✓" if r["enabled"] else "✗"
            print(f"  {status} [{r['file']}] {r['id']}: {r['name']} ({r['severity']})")
    else:
        evaluator = RuleEvaluator(rules_dir)
        result = evaluator.evaluate(target=args.target, rule_filter=args.rules)

        print("=== Evaluation Result ===")
        print(f"  Total Rules: {result.total_rules}")
        print(f"  Violations: {result.violation_count}")
        print(f"  Passed: {result.passed}")
        print(f"  Blocked: {result.blocked}")

        if result.violations:
            print("\n=== Violations ===")
            for v in result.violations:
                print(f"  [{v.severity.upper()}] {v.rule_id}: {v.message}")
                if v.source:
                    print(f"    Source: {v.source}")
                if v.target:
                    print(f"    Target: {v.target}")


if __name__ == "__main__":
    main()
