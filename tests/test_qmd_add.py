#!/usr/bin/env python3
"""Add test nodes to qmd store for verification."""
import sys

sys.path.append("08-infrastructure/02-systems/matrix")
from qmd_store import QMDNode, QMDStore

store = QMDStore("07-memory/06-qmd")

# Create 5 test nodes with realistic content
test_nodes = [
    {
        "id": "ep-track1-001",
        "type": "episodic",
        "content": """# Track 1 认知记忆设计

## 背景
qmd 存储系统旨在实现 90% token reduction。

## 技术方案
采用 mnemon 风格：
- YAML frontmatter
- Markdown 内容
- Section 级别检索

## 实现
Segment-level retrieval 减少加载内容。

## 验证
测试 token reduction 效果。""",
        "tags": ["track1", "memory", "design"],
        "links": [],
        "score": 0.9
    },
    {
        "id": "ep-track1-002",
        "type": "episodic",
        "content": """# Track 2 精度交互

## GBNF
扩展 grammar 支持复杂 JSON。

## Symbol API
支持多语言符号检索。""",
        "tags": ["track2", "precision", "gbnf"],
        "links": ["ep-track1-001"],
        "score": 0.85
    },
    {
        "id": "ep-feature-001",
        "type": "episodic",
        "content": """# 新功能：qmd 存储

## 优势
1. 减少 token 消耗
2. 按需加载
3. 结构化索引""",
        "tags": ["feature", "qmd", "storage"],
        "links": ["ep-track1-001"],
        "score": 0.8
    }
]

for node_data in test_nodes:
    node = QMDNode(
        node_id=node_data["id"],
        node_type=node_data["type"],
        content=node_data["content"],
        tags=node_data["tags"],
        links=node_data["links"],
        utility_score=node_data["score"]
    )
    store.add_node(node)
    print(f"Added: {node.id}")

print("\nDone!")
