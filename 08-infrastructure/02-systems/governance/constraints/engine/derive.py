"""
Deriver - 形式化推导器

执行形式化推导
支持 ⊢ 推导、⊕ 冲突检测、⟲ 闭环验证
"""

from collections import defaultdict
from dataclasses import dataclass


@dataclass
class DerivationResult:
    """推导结果"""
    result: bool
    operation: str
    input_expression: str
    path: list[str]
    details: dict
    error: str | None = None


class Deriver:
    """形式化推导器"""

    def __init__(self, graph_loader, parser):
        """
        初始化推导器

        Args:
            graph_loader: GraphLoader 实例
            parser: PrimitivesParser 实例
        """
        self.graph = graph_loader
        self.parser = parser

    def derive(self, expression: str) -> DerivationResult:
        """
        执行形式化推导

        Args:
            expression: 推导表达式，如 "Being ⊢ Dynamics"

        Returns:
            DerivationResult 对象
        """
        # 解析表达式
        ast = self.parser.parse(expression)

        if not ast.is_valid:
            return DerivationResult(
                result=False,
                operation="parse",
                input_expression=expression,
                path=[],
                details={},
                error=ast.error
            )

        # 根据操作类型执行推导
        operation = ast.operation

        if operation == "derives":
            return self._derive_entailment(ast)
        elif operation == "depends_on":
            return self._derive_dependency(ast)
        elif operation == "conflicts":
            return self._derive_conflict(ast)
        elif operation == "bootstrap":
            return self._derive_bootstrap(ast)
        elif operation == "validates":
            return self._derive_validation(ast)
        else:
            # 未知操作
            return DerivationResult(
                result=False,
                operation=operation,
                input_expression=expression,
                path=[],
                details={},
                error=f"Unknown operation: {operation}"
            )

    def _derive_entailment(self, ast) -> DerivationResult:
        """
        推导 entailment (⊢)

        检查是否存在从 left 到 right 的推导关系
        """
        left = ast.left
        right = ast.right

        if not left or not right:
            return DerivationResult(
                result=False,
                operation="derives",
                input_expression=ast.raw,
                path=[],
                details={},
                error="Both left and right operands required"
            )

        # 查找推导边
        try:
            edges = self.graph.get_edges()
        except Exception as e:
            return DerivationResult(
                result=False,
                operation="derives",
                input_expression=ast.raw,
                path=[],
                details={},
                error=f"Failed to load graph: {e}"
            )

        # 查找直接边
        for edge in edges:
            if (edge.source == left and edge.target == right and
                edge.relation in ["derives", "⊢", "flows_to", "→"]):
                return DerivationResult(
                    result=True,
                    operation="derives",
                    input_expression=ast.raw,
                    path=[left, right],
                    details={
                        "relation": "direct",
                        "edge": {
                            "source": edge.source,
                            "target": edge.target,
                            "relation": edge.relation
                        }
                    }
                )

        # 查找间接路径（BFS）
        path = self._find_path(left, right)
        if path:
            return DerivationResult(
                result=True,
                operation="derives",
                input_expression=ast.raw,
                path=path,
                details={
                    "relation": "indirect",
                    "path_length": len(path) - 1
                }
            )

        return DerivationResult(
            result=False,
            operation="derives",
            input_expression=ast.raw,
            path=[],
            details={"reason": "no derivation path found"}
        )

    def _derive_dependency(self, ast) -> DerivationResult:
        """
        推导 dependency (⊣)

        检查是否存在从 right 到 left 的依赖关系
        """
        left = ast.left
        right = ast.right

        # 依赖是推导的反向
        edges = self.graph.get_edges()

        for edge in edges:
            if (edge.target == left and edge.source == right and
                edge.relation in ["depends_on", "⊣", "requires"]):
                return DerivationResult(
                    result=True,
                    operation="depends_on",
                    input_expression=ast.raw,
                    path=[right, left],
                    details={"relation": "direct"}
                )

        return DerivationResult(
            result=False,
            operation="depends_on",
            input_expression=ast.raw,
            path=[],
            details={"reason": "no dependency found"}
        )

    def _derive_conflict(self, ast) -> DerivationResult:
        """
        推导 conflict (⊕)

        检查是否存在冲突关系
        """
        left = ast.left
        right = ast.right

        if not left or not right:
            return DerivationResult(
                result=False,
                operation="conflicts",
                input_expression=ast.raw,
                path=[],
                details={},
                error="Both operands required for conflict check"
            )

        edges = self.graph.get_edges()

        for edge in edges:
            # 直接冲突边
            if (edge.source == left and edge.target == right and
                edge.relation in ["conflicts", "⊕", "contradicts"]):
                return DerivationResult(
                    result=True,
                    operation="conflicts",
                    input_expression=ast.raw,
                    path=[left, right],
                    details={
                        "type": "explicit_conflict",
                        "suggestion": "resolve via Prime_Directive"
                    }
                )

            # 间接冲突检测（共享依赖）
            if edge.source == left or edge.source == right:
                # 查找共同的依赖节点
                pass

        return DerivationResult(
            result=False,
            operation="conflicts",
            input_expression=ast.raw,
            path=[],
            details={"type": "no_conflict"}
        )

    def _derive_bootstrap(self, ast) -> DerivationResult:
        """
        推导 bootstrap 闭环 (⟲)

        检查维度网络是否形成闭环
        """
        dimensions = ast.details.get("dimensions",
            ["Being", "Dynamics", "Cognition", "Constraint"])

        try:
            edges = self.graph.get_edges()
        except Exception as e:
            return DerivationResult(
                result=False,
                operation="bootstrap",
                input_expression=ast.raw,
                path=[],
                details={},
                error=f"Failed to load graph: {e}"
            )

        # 构建邻接表
        adjacency = defaultdict(list)
        for edge in edges:
            adjacency[edge.source].append(edge.target)

        # 检查每个维度是否有连接
        connected: set[str] = set()
        for node in adjacency:
            connected.add(node)
            connected.update(adjacency[node])

        missing = [d for d in dimensions if d not in connected]

        if missing:
            return DerivationResult(
                result=False,
                operation="bootstrap",
                input_expression=ast.raw,
                path=[],
                details={
                    "closure": "incomplete",
                    "missing_dimensions": missing,
                    "connected_count": len(connected)
                }
            )

        # 检查是否形成环（简化检查）
        has_cycle = self._check_cycle(dimensions, adjacency)

        return DerivationResult(
            result=has_cycle,
            operation="bootstrap",
            input_expression=ast.raw,
            path=dimensions if has_cycle else [],
            details={
                "closure": "complete" if has_cycle else "partial",
                "dimensions_checked": dimensions,
                "connected_count": len(connected)
            }
        )

    def _derive_validation(self, ast) -> DerivationResult:
        """
        推导 validation (⇸)

        检查验证关系
        """
        left = ast.left
        right = ast.right

        edges = self.graph.get_edges()

        for edge in edges:
            if (edge.source == left and edge.target == right and
                edge.relation in ["validates", "⇸", "verifies", "proves"]):
                return DerivationResult(
                    result=True,
                    operation="validates",
                    input_expression=ast.raw,
                    path=[left, right],
                    details={"relation": "explicit"}
                )

        return DerivationResult(
            result=False,
            operation="validates",
            input_expression=ast.raw,
            path=[],
            details={"reason": "no validation found"}
        )

    def _find_path(self, start: str, end: str, max_depth: int = 5) -> list[str]:
        """
        BFS 查找路径

        Args:
            start: 起点
            end: 终点
            max_depth: 最大深度

        Returns:
            路径列表，如 [start, mid, end]
        """
        try:
            edges = self.graph.get_edges()
        except Exception:
            return []

        # 构建邻接表
        adjacency = defaultdict(list)
        for edge in edges:
            adjacency[edge.source].append(edge.target)

        # BFS
        queue = [(start, [start])]
        visited = {start}

        while queue:
            node, path = queue.pop(0)

            if len(path) > max_depth:
                continue

            if node == end:
                return path

            for neighbor in adjacency.get(node, []):
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, path + [neighbor]))

        return []

    def _check_cycle(self, nodes: list[str], adjacency: dict) -> bool:
        """
        简化环检测

        检查节点之间是否形成环
        """
        # 简化：如果每个节点都有出边和入边，认为有环
        in_degree = defaultdict(int)
        out_degree = defaultdict(int)

        for src, targets in adjacency.items():
            out_degree[src] = len(targets)
            for tgt in targets:
                in_degree[tgt] += 1

        # 检查每个维度是否都有连接
        for node in nodes:
            if in_degree[node] == 0 or out_degree[node] == 0:
                return False

        return True


def main():
    """CLI 测试入口"""
    import argparse
    import sys
    from pathlib import Path

    # 添加父目录到路径
    sys.path.insert(0, str(Path(__file__).parent.parent))

    from engine.loader import GraphLoader
    from engine.parser import PrimitivesParser

    parser = argparse.ArgumentParser(description="Deriver CLI")
    parser.add_argument("expression", type=str, help="Derivation expression")
    parser.add_argument("--brain-dir", type=str, help=".brain directory")

    args = parser.parse_args()

    brain_dir = Path(args.brain_dir) if args.brain_dir else Path(".brain")

    try:
        loader = GraphLoader(brain_dir)
        parser_instance = PrimitivesParser()
        deriver = Deriver(loader, parser_instance)

        result = deriver.derive(args.expression)

        print("=== Derivation Result ===")
        print(f"  Input: {result.input_expression}")
        print(f"  Operation: {result.operation}")
        print(f"  Result: {'✓ True' if result.result else '✗ False'}")
        print(f"  Path: {' → '.join(result.path) if result.path else 'N/A'}")

        if result.error:
            print(f"  Error: {result.error}")

        if result.details:
            print(f"  Details: {result.details}")

    except FileNotFoundError as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
