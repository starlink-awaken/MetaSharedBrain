#!/usr/bin/env python3
"""
synapse_analysis.py — Graph analysis algorithms and output generators.

Part of the Synapse v2 modular split (RFC-014 Phase 3-C).
Responsibilities:
  - Graph analysis: islands, hotspots, layer violations
  - Output generators: graph.json, health.md, graph.md, map.mermaid, meta.json
"""

import re
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Analysis functions
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


def find_islands(nodes: dict) -> list:
    """Find orphan files (in_degree=0 AND out_degree=0), excluding entry points."""
    islands = []
    for path, node in nodes.items():
        if node["type"] == "entry_point":
            continue
        if node["in_degree"] == 0 and node["out_degree"] == 0:
            islands.append(path)
    return sorted(islands)


def find_hotspots(nodes: dict, top_n: int = 10) -> list:
    """Find most-referenced files."""
    ranked = sorted(nodes.items(), key=lambda x: x[1]["in_degree"], reverse=True)
    return [(path, node["in_degree"], node["title"]) for path, node in ranked[:top_n]]


def find_layer_violations(edges: list) -> list:
    """Find edges that violate the derivation chain (lower layer depending on higher)."""
    layer_order = {"L-2": 0, "L-1": 1, "L0": 2, "L1": 3, "L2": 4, "L3": 5, "L4": 6}
    violations = []

    for edge in edges:
        flow = edge["layer_flow"]
        parts = flow.split("→")
        if len(parts) == 2:
            src_layer, tgt_layer = parts
            src_rank = layer_order.get(src_layer, 6)
            tgt_rank = layer_order.get(tgt_layer, 6)
            # Higher layer depends on lower layer → violation
            # (e.g., L0 file has an outgoing link to L3 file = derivation direction, OK)
            # (e.g., L0 file has an outgoing link that DEPENDS on L3 = unusual but not violation)
            # Actual violation: content in higher layer (L-2/L-1/L0) referencing
            # implementation in lower layer (L3/L4) in a dependency manner
            # For now, flag L-2/L-1/L0 → L3/L4 as warnings only
            if src_rank <= 2 and tgt_rank >= 5:  # L0 or above pointing to L3 or below
                violations.append(
                    {
                        "source": edge["source"],
                        "target": edge["target"],
                        "flow": flow,
                        "type": "axiom_to_operational",
                    }
                )

    return violations


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Output generators
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


def generate_graph_json(data: dict, source_hash: str) -> dict:
    """Generate the graph.json output."""
    tz = timezone(timedelta(hours=8))
    now = datetime.now(tz).isoformat()

    nodes = data["nodes"]
    edges = data["edges"]

    # Layer distribution
    layer_dist = defaultdict(int)
    for node in nodes.values():
        layer_dist[node["layer"]] += 1

    graph = {
        "version": "2.0",
        "compiled_at": now,
        "source_hash": source_hash,
        "stats": {
            "total_files": len(nodes),
            "total_links": len(edges),
            "total_anchors": len(data["anchors"]),
            "broken_links": len(data["broken_links"]),
            "islands": len(find_islands(nodes)),
            "warnings": len(data["warnings"]),
            "layer_distribution": dict(sorted(layer_dist.items())),
        },
        "nodes": {},
        "edges": [],
    }

    # Add nodes (sorted by layer then path)
    for path in sorted(nodes.keys(), key=lambda p: (nodes[p]["layer"], p)):
        node = nodes[path]
        graph["nodes"][path] = {
            "layer": node["layer"],
            "type": node["type"],
            "title": node["title"],
            "size_bytes": node["size_bytes"],
            "in_degree": node["in_degree"],
            "out_degree": node["out_degree"],
            "anchors": node["anchors"],
        }

    # Add edges
    for edge in edges:
        graph["edges"].append(
            {
                "source": edge["source"],
                "target": edge["target"],
                "type": edge["type"],
                "weight": edge["weight"],
                "layer_flow": edge["layer_flow"],
                "anchor": edge.get("anchor"),
                "link_text": edge.get("link_text", ""),
            }
        )

    return graph


def generate_health_md(data: dict) -> str:
    """Generate the health.md report."""
    nodes = data["nodes"]
    edges = data["edges"]
    broken = data["broken_links"]
    warnings = data["warnings"]
    islands = find_islands(nodes)
    hotspots = find_hotspots(nodes, 15)
    violations = find_layer_violations(edges)

    # Layer distribution
    layer_dist = defaultdict(int)
    for node in nodes.values():
        layer_dist[node["layer"]] += 1

    tz = timezone(timedelta(hours=8))
    now = datetime.now(tz).strftime("%Y-%m-%d %H:%M:%S")

    lines = []
    lines.append("# 🧠 SharedBrain 健康报告")
    lines.append(f"> 编译时间: {now} | 文件数: {len(nodes)}")
    lines.append("")

    # --- Stats ---
    lines.append("## 📊 统计概览")
    lines.append("")
    lines.append("| 指标 | 值 |")
    lines.append("| :--- | :--- |")
    lines.append(f"| 文件总数 | {len(nodes)} |")
    lines.append(f"| 内部链接 | {len(edges)} |")
    lines.append(f"| 语义锚点 | {len(data['anchors'])} |")

    broken_status = f"{len(broken)} ✅" if len(broken) == 0 else f"**{len(broken)}** ❌"
    lines.append(f"| 断链 | {broken_status} |")

    island_status = f"{len(islands)} ✅" if len(islands) == 0 else f"{len(islands)} ⚠️"
    lines.append(f"| 孤岛文件 | {island_status} |")

    violation_status = (
        f"{len(violations)} ✅" if len(violations) == 0 else f"{len(violations)} ⚠️"
    )
    lines.append(f"| 层级违规 | {violation_status} |")

    naming_violations = data.get("naming_violations", [])
    naming_status = (
        f"{len(naming_violations)} ✅"
        if len(naming_violations) == 0
        else f"**{len(naming_violations)}** ❌"
    )
    lines.append(f"| 命名违规 | {naming_status} |")

    lines.append(f"| 警告 | {len(warnings)} |")

    # Coverage: (files with at least 1 in or out link) / total
    connected = sum(1 for n in nodes.values() if n["in_degree"] > 0 or n["out_degree"] > 0)
    coverage = (connected / len(nodes) * 100) if nodes else 0
    lines.append(f"| 连通覆盖率 | {coverage:.1f}% |")
    lines.append("")

    # --- Layer Distribution ---
    lines.append("## 🏗️ 层级分布")
    lines.append("")
    lines.append("| 层级 | 文件数 | 占比 |")
    lines.append("| :--- | :--- | :--- |")
    layer_order = ["L-2", "L-1", "L0", "L1", "L2", "L3", "L4"]
    layer_labels = {
        "L-2": "L-2 起源",
        "L-1": "L-1 哲学",
        "L0": "L0 天道",
        "L1": "L1 愿景",
        "L2": "L2 治理",
        "L3": "L3 执行",
        "L4": "L4 运营",
    }
    for layer in layer_order:
        count = layer_dist.get(layer, 0)
        pct = (count / len(nodes) * 100) if nodes else 0
        label = layer_labels.get(layer, layer)
        bar = "█" * int(pct / 3)
        lines.append(f"| {label} | {count} | {bar} {pct:.1f}% |")
    lines.append("")

    # --- Broken Links ---
    if broken:
        lines.append("## ❌ 断链列表")
        lines.append("")
        lines.append("| 源文件 | 断链目标 | 链接文本 |")
        lines.append("| :--- | :--- | :--- |")
        for bl in broken[:30]:  # Cap at 30
            lines.append(f"| `{bl['source']}` | `{bl['raw']}` | {bl['link_text'][:40]} |")
        if len(broken) > 30:
            lines.append(f"| ... | *共 {len(broken)} 条* | |")
        lines.append("")

    # --- Islands ---
    if islands:
        lines.append("## 🏝️ 孤岛文件 (In=0, Out=0)")
        lines.append("")
        for island in islands[:20]:
            layer = nodes[island]["layer"]
            lines.append(f"- `{island}` ({layer})")
        if len(islands) > 20:
            lines.append(f"- ... 共 {len(islands)} 个")
        lines.append("")

    # --- Hotspots ---
    lines.append("## 🔥 热点文件 (被引用最多)")
    lines.append("")
    lines.append("| 排名 | 文件 | 层级 | 被引用 | 标题 |")
    lines.append("| :--- | :--- | :--- | :--- | :--- |")
    for i, (path, in_deg, title) in enumerate(hotspots, 1):
        layer = nodes[path]["layer"]
        lines.append(f"| {i} | `{path}` | {layer} | {in_deg} | {title[:40]} |")
    lines.append("")

    # --- Layer Violations ---
    if violations:
        lines.append("## ⚠️ 层级违规 (公理层引用运营层)")
        lines.append("")
        lines.append("| 源文件 | 目标文件 | 层级流向 |")
        lines.append("| :--- | :--- | :--- |")
        for v in violations[:20]:
            lines.append(f"| `{v['source']}` | `{v['target']}` | {v['flow']} |")
        lines.append("")

    # --- Warnings ---
    if warnings:
        lines.append("## 💡 警告")
        lines.append("")
        for w in warnings[:20]:
            lines.append(f"- {w}")
        lines.append("")

    # --- Naming Violations ---
    if naming_violations:
        lines.append("## 📁 命名违规列表")
        lines.append("")
        lines.append("| 文件 | 错误原因 |")
        lines.append("| :--- | :--- |")
        for nv in naming_violations[:30]:  # Cap at 30
            lines.append(f"| `{nv[0]}` | {nv[1]} |")
        if len(naming_violations) > 30:
            lines.append(f"| ... | *共 {len(naming_violations)} 条* |")
        lines.append("")

    lines.append("---")
    lines.append("*此报告由 `synapse.py build` 自动生成，请勿手动编辑。*")
    lines.append("")

    return "\n".join(lines)


def generate_graph_md(data: dict) -> str:
    """Generate a human-readable graph summary."""
    nodes = data["nodes"]

    lines = []
    lines.append("# 🗺️ SharedBrain 知识图谱")
    lines.append("> 此文件由 `synapse.py build` 自动生成")
    lines.append("")

    # Group nodes by layer
    by_layer: dict = defaultdict(list)
    for path, node in nodes.items():
        by_layer[node["layer"]].append((path, node))

    layer_order = ["L-2", "L-1", "L0", "L1", "L2", "L3", "L4"]
    layer_names = {
        "L-2": "起源层 (Origin)",
        "L-1": "哲学层 (Philosophy)",
        "L0": "天道层 (Heaven)",
        "L1": "愿景层 (Vision)",
        "L2": "治理层 (Governance)",
        "L3": "执行层 (Actors & Context)",
        "L4": "运营层 (Operations)",
    }

    for layer in layer_order:
        items = by_layer.get(layer, [])
        if not items:
            continue

        name = layer_names.get(layer, layer)
        lines.append(f"## {layer}: {name} ({len(items)} files)")
        lines.append("")
        lines.append("| 文件 | 类型 | In | Out | 标题 |")
        lines.append("| :--- | :--- | :---: | :---: | :--- |")

        for path, node in sorted(items, key=lambda x: x[0]):
            lines.append(
                f"| `{path}` | {node['type']} "
                f"| {node['in_degree']} | {node['out_degree']} "
                f"| {node['title'][:50]} |"
            )
        lines.append("")

    lines.append("---")
    lines.append("*此文件由 `synapse.py build` 自动生成，请勿手动编辑。*")
    lines.append("")

    return "\n".join(lines)


def generate_mermaid(data: dict) -> str:
    """Generate a Mermaid graph visualization."""
    nodes = data["nodes"]
    edges = data["edges"]

    lines = []
    lines.append("graph TD")

    # Style classes by layer
    lines.append("    classDef origin fill:#ff6b6b,stroke:#c92a2a,stroke-width:2px,color:#fff;")
    lines.append(
        "    classDef philosophy fill:#cc5de8,stroke:#9c36b5,stroke-width:2px,color:#fff;"
    )
    lines.append("    classDef heaven fill:#ff922b,stroke:#e8590c,stroke-width:2px,color:#fff;")
    lines.append("    classDef vision fill:#fcc419,stroke:#f08c00,stroke-width:1px;")
    lines.append("    classDef govern fill:#51cf66,stroke:#2b8a3e,stroke-width:1px;")
    lines.append(
        "    classDef execute fill:#339af0,stroke:#1864ab,stroke-width:1px,color:#fff;"
    )
    lines.append("    classDef operate fill:#868e96,stroke:#495057,stroke-width:1px;")
    lines.append("    classDef entry fill:#20c997,stroke:#099268,stroke-width:3px,color:#fff;")

    layer_class = {
        "L-2": "origin",
        "L-1": "philosophy",
        "L0": "heaven",
        "L1": "vision",
        "L2": "govern",
        "L3": "execute",
        "L4": "operate",
    }

    def sanitize_id(path: str) -> str:
        return re.sub(r"[^a-zA-Z0-9]", "_", path)

    # Filter: only show files with connections, limit for readability
    connected_nodes: set = set()
    for edge in edges:
        connected_nodes.add(edge["source"])
        connected_nodes.add(edge["target"])

    # Limit to top connected nodes for readability
    node_importance: dict = {}
    for path in connected_nodes:
        if path in nodes:
            n = nodes[path]
            node_importance[path] = n["in_degree"] + n["out_degree"]

    # Take top 50 nodes
    top_nodes = sorted(
        node_importance.keys(), key=lambda p: node_importance[p], reverse=True
    )[:50]
    top_set = set(top_nodes)

    # Add nodes
    for path in top_nodes:
        node = nodes.get(path, {})
        node_id = sanitize_id(path)
        label = Path(path).name
        layer = node.get("layer", "L4")
        cls = layer_class.get(layer, "operate")

        if node.get("type") == "entry_point":
            cls = "entry"

        lines.append(f'    {node_id}["{label}"]:::{cls}')

    # Add edges (only between top nodes)
    for edge in edges:
        if edge["source"] in top_set and edge["target"] in top_set:
            src_id = sanitize_id(edge["source"])
            tgt_id = sanitize_id(edge["target"])
            if edge["weight"] == "high":
                lines.append(f"    {src_id} ==> {tgt_id}")
            else:
                lines.append(f"    {src_id} --> {tgt_id}")

    lines.append("")
    return "\n".join(lines)


def generate_meta_json(data: dict, source_hash: str) -> dict:
    """Generate meta.json for staleness detection."""
    tz = timezone(timedelta(hours=8))
    now = datetime.now(tz).isoformat()

    return {
        "version": "2.0",
        "compiled_at": now,
        "source_hash": source_hash,
        "file_count": len(data["nodes"]),
        "edge_count": len(data["edges"]),
        "broken_count": len(data["broken_links"]),
        "island_count": len(find_islands(data["nodes"])),
    }



