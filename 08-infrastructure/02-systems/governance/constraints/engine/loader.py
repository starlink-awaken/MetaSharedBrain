"""
GraphLoader - 图谱加载器

加载并解析 .brain/graph.json 图谱数据
支持节点查询、边查询、孤岛检测等核心功能
"""

import json
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Node:
    """图谱节点"""
    id: str
    path: str
    layer: str
    node_type: str
    title: str
    in_degree: int = 0
    out_degree: int = 0
    metadata: dict = field(default_factory=dict)


@dataclass
class Edge:
    """图谱边"""
    source: str
    target: str
    relation: str
    layer_flow: str
    link_text: str

    @property
    def type(self):
        return self.relation


class GraphLoader:
    """图谱加载器"""

    def __init__(self, brain_dir: Path = None):
        """
        初始化图谱加载器

        Args:
            brain_dir: .brain 目录路径，默认为当前目录的 .brain
        """
        self.brain_dir = brain_dir or Path(".brain")
        self.graph_path = self.brain_dir / "graph.json"
        self._graph_cache = None

    def load(self) -> dict:
        """
        加载图谱数据

        Returns:
            图谱字典 (nodes + edges)
        """
        if self._graph_cache is not None:
            return self._graph_cache

        if not self.graph_path.exists():
            raise FileNotFoundError(f"Graph file not found: {self.graph_path}")

        with open(self.graph_path, encoding='utf-8') as f:
            data = json.load(f)
            self._graph_cache = data
            return data

    def reload(self) -> dict:
        """强制重新加载图谱"""
        self._graph_cache = None
        return self.load()

    def get_nodes(self, layer_filter: list[str] = None, node_type_filter: str = None) -> dict[str, Node]:
        """
        获取节点，支持过滤

        Args:
            layer_filter: 层级过滤列表，如 ['L0', 'L1']
            node_type_filter: 节点类型过滤

        Returns:
            节点字典 {node_id: Node}
        """
        graph = self.load()
        nodes = {}

        for node_id, node_data in graph.get("nodes", {}).items():
            # 层级过滤
            if layer_filter and node_data.get("layer") not in layer_filter:
                continue

            # 类型过滤
            if node_type_filter and node_data.get("node_type") != node_type_filter:
                continue

            nodes[node_id] = Node(
                id=node_id,
                path=node_data.get("path", ""),
                layer=node_data.get("layer", "L4"),
                node_type=node_data.get("node_type", "document"),
                title=node_data.get("title", node_id),
                in_degree=node_data.get("in_degree", 0),
                out_degree=node_data.get("out_degree", 0),
                metadata=node_data.get("metadata", {})
            )

        return nodes

    def get_edges(self, node: str = None, relation_filter: str = None) -> list[Edge]:
        """
        获取边

        Args:
            node: 节点过滤（返回与该节点相关的所有边）
            relation_filter: 关系类型过滤

        Returns:
            边列表
        """
        graph = self.load()
        edges = []

        for edge_data in graph.get("edges", []):
            # 节点过滤
            if node and edge_data.get("source") != node and edge_data.get("target") != node:
                continue

            # 关系过滤
            if relation_filter and edge_data.get("relation") != relation_filter:
                continue

            edges.append(Edge(
                source=edge_data["source"],
                target=edge_data["target"],
                relation=edge_data.get("relation", "links"),
                layer_flow=edge_data.get("layer_flow", ""),
                link_text=edge_data.get("link_text", "")
            ))

        return edges

    def find_islands(self) -> list[str]:
        """
        识别孤岛文件（无入度也无出度的节点）

        Returns:
            孤岛节点 ID 列表
        """
        nodes = self.get_nodes()
        edges = self.get_edges()

        # 收集所有有连接的节点
        connected: set[str] = set()
        for edge in edges:
            connected.add(edge.source)
            connected.add(edge.target)

        # 找出孤岛
        islands = [node_id for node_id in nodes.keys() if node_id not in connected]

        return islands

    def find_hotspots(self, top_n: int = 10) -> list[tuple]:
        """
        识别热点文件（连接数最多的节点）

        Args:
            top_n: 返回前 N 个热点

        Returns:
            [(node_id, total_degree), ...] 列表
        """
        nodes = self.get_nodes()

        # 计算总度数
        degrees = []
        for node_id, node in nodes.items():
            total = node.in_degree + node.out_degree
            degrees.append((node_id, total))

        # 排序并返回 top N
        degrees.sort(key=lambda x: x[1], reverse=True)
        return degrees[:top_n]

    def get_layer_distribution(self) -> dict[str, int]:
        """
        获取层级分布统计

        Returns:
            {layer: count} 字典
        """
        nodes = self.get_nodes()
        distribution = {}

        for node in nodes.values():
            layer = node.layer
            distribution[layer] = distribution.get(layer, 0) + 1

        return distribution

    def find_layer_violations(self) -> list[dict]:
        """
        查找层级流向违规

        Returns:
            违规边列表
        """
        layer_order = {'L-2': 0, 'L-1': 1, 'L0': 2, 'L1': 3, 'L2': 4, 'L3': 5, 'L4': 6}
        edges = self.get_edges()
        violations = []

        for edge in edges:
            flow = edge.layer_flow
            if '→' not in flow:
                continue

            parts = flow.split('→')
            if len(parts) != 2:
                continue

            src_layer, tgt_layer = parts
            src_rank = layer_order.get(src_layer, 6)
            tgt_rank = layer_order.get(tgt_layer, 6)

            # L0 或以上指向 L3 或以下 → 违规
            if src_rank <= 2 and tgt_rank >= 5:
                violations.append({
                    'source': edge.source,
                    'target': edge.target,
                    'flow': flow,
                    'type': 'axiom_to_operational'
                })

        return violations

    def get_node_by_path(self, path: str) -> Node | None:
        """根据路径获取节点"""
        nodes = self.get_nodes()
        for node in nodes.values():
            if node.path == path or path.endswith(node.path):
                return node
        return None

    def get_statistics(self) -> dict:
        """获取图谱统计信息"""
        nodes = self.get_nodes()
        edges = self.get_edges()
        islands = self.find_islands()

        return {
            'total_nodes': len(nodes),
            'total_edges': len(edges),
            'islands': len(islands),
            'island_rate': len(islands) / len(nodes) if nodes else 0,
            'layer_distribution': self.get_layer_distribution(),
            'avg_in_degree': sum(n.in_degree for n in nodes.values()) / len(nodes) if nodes else 0,
            'avg_out_degree': sum(n.out_degree for n in nodes.values()) / len(nodes) if nodes else 0,
        }


def main():
    """CLI 测试入口"""
    import argparse

    parser = argparse.ArgumentParser(description="GraphLoader CLI")
    parser.add_argument("--brain-dir", type=str, help=".brain directory path")
    parser.add_argument("--stats", action="store_true", help="Show statistics")
    parser.add_argument("--islands", action="store_true", help="Show islands")
    parser.add_argument("--hotspots", type=int, help="Show top N hotspots")

    args = parser.parse_args()

    brain = Path(args.brain_dir) if args.brain_dir else Path(".brain")
    loader = GraphLoader(brain)

    if args.stats:
        stats = loader.get_statistics()
        print("=== Graph Statistics ===")
        for k, v in stats.items():
            print(f"  {k}: {v}")

    if args.islands:
        islands = loader.find_islands()
        print(f"\n=== Islands ({len(islands)}) ===")
        for island in islands[:20]:
            print(f"  - {island}")
        if len(islands) > 20:
            print(f"  ... and {len(islands) - 20} more")

    if args.hotspots:
        hotspots = loader.find_hotspots(args.hotspots)
        print(f"\n=== Top {args.hotspots} Hotspots ===")
        for node_id, degree in hotspots:
            print(f"  - {node_id}: {degree} connections")


if __name__ == "__main__":
    main()
