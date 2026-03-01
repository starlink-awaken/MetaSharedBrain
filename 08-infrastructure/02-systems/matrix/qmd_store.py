#!/usr/bin/env python3
"""
qmd Storage - Mnemon-style local graph storage for 90% token reduction.
Implements segment-level retrieval instead of full-file loading.
"""
import json
from datetime import datetime
from pathlib import Path

import yaml


class QMDNode:
    """qmd format node structure."""
    def __init__(self, node_id: str = None, node_type: str = "episodic",
                 content: str = "", tags: list[str] = None,
                 links: list[str] = None, utility_score: float = 0.5):
        self.id = node_id or f"ep-{datetime.now().strftime('%Y%m%d')}-{datetime.now().strftime('%H%M%S')}"
        self.type = node_type
        self.created = datetime.now().isoformat() + "Z"
        self.tags = tags or []
        self.links = links or []
        self.utility_score = utility_score
        self.content = content
        self.title = ""
        self.sections: dict[str, str] = {}

    def set_content(self, content: str):
        self.content = content
        lines = content.split('\n')
        for line in lines:
            if line.strip().startswith('#'):
                self.title = line.strip().lstrip('#').strip()
                break
        if not self.title:
            self.title = lines[0] if lines else "Untitled"
        current_section = "main"
        section_content = []
        for line in lines:
            if line.strip().startswith('##'):
                if section_content:
                    self.sections[current_section] = '\n'.join(section_content).strip()
                current_section = line.strip().lstrip('#').strip()
                section_content = []
            else:
                section_content.append(line)
        if section_content:
            self.sections[current_section] = '\n'.join(section_content).strip()

    def to_qmd(self) -> str:
        frontmatter = {'id': self.id, 'type': self.type, 'created': self.created, 'tags': self.tags, 'links': self.links, 'utility_score': self.utility_score}
        lines = ["---"]
        for key, value in frontmatter.items():
            if value:
                lines.append(f"{key}: {value}")
        lines.append("---\n")
        if self.title:
            lines.append(f"# {self.title}\n")
        if self.sections:
            for section, content in self.sections.items():
                if section != "main":
                    lines.append(f"## {section}\n")
                lines.append(content)
                lines.append("\n")
        elif self.content:
            lines.append(self.content)
        return '\n'.join(lines)

    @staticmethod
    def from_qmd(qmd_content: str) -> 'QMDNode':
        node = QMDNode()
        parts = qmd_content.split('---')
        if len(parts) >= 3:
            frontmatter = yaml.safe_load(parts[1])
            if frontmatter:
                node.id = frontmatter.get('id', node.id)
                node.type = frontmatter.get('type', node.type)
                node.created = frontmatter.get('created', node.created)
                node.tags = frontmatter.get('tags', [])
                node.links = frontmatter.get('links', [])
                node.utility_score = frontmatter.get('utility_score', 0.5)
            node.set_content(parts[2] if len(parts) > 2 else "")
        else:
            node.set_content(qmd_content)
        return node


class QMDStore:
    """qmd storage with segment-level retrieval."""
    def __init__(self, root_dir: str = None):
        self.root_dir = Path(root_dir or "07-memory/11-qmd")
        self.index_file = self.root_dir / "index.json"
        (self.root_dir / "episodic").mkdir(parents=True, exist_ok=True)
        (self.root_dir / "thematic").mkdir(parents=True, exist_ok=True)
        self._load_index()

    def _load_index(self):
        if self.index_file.exists():
            try:
                with open(self.index_file) as f:
                    self.index = json.load(f)
                if "nodes" not in self.index:
                    self.index["nodes"] = {}
                if "tags" not in self.index:
                    self.index["tags"] = {}
                if "links" not in self.index:
                    self.index["links"] = {}
            except Exception:
                self.index = {"nodes": {}, "tags": {}, "links": {}}
        else:
            self.index = {"nodes": {}, "tags": {}, "links": {}}

    def _save_index(self):
        with open(self.index_file, 'w') as f:
            json.dump(self.index, f, indent=2)

    def add_node(self, node: QMDNode) -> str:
        dir_type = "episodic" if node.type == "episodic" else "thematic"
        file_path = self.root_dir / dir_type / f"{node.id}.qmd"
        with open(file_path, 'w') as f:
            f.write(node.to_qmd())
        self.index["nodes"][node.id] = {"path": str(file_path), "type": node.type, "title": node.title, "tags": node.tags, "links": node.links, "utility_score": node.utility_score}
        for tag in node.tags:
            if tag not in self.index["tags"]:
                self.index["tags"][tag] = []
            self.index["tags"][tag].append(node.id)
        for link in node.links:
            if link not in self.index["links"]:
                self.index["links"][link] = []
            self.index["links"][link].append(node.id)
        self._save_index()
        return node.id

    def get_node(self, node_id: str, full_content: bool = False) -> dict | None:
        if node_id not in self.index["nodes"]:
            return None
        meta = self.index["nodes"][node_id]
        if full_content:
            with open(meta["path"]) as f:
                content = f.read()
            return {**meta, "content": content}
        return meta

    def get_segment(self, node_id: str, section: str = "main") -> str | None:
        if node_id not in self.index["nodes"]:
            return None
        meta = self.index["nodes"][node_id]
        with open(meta["path"]) as f:
            content = f.read()
        node = QMDNode.from_qmd(content)
        return node.sections.get(section, node.sections.get("main", ""))

    def search_by_tags(self, tags: list[str]) -> list[dict]:
        results = set()
        for tag in tags:
            if tag in self.index["tags"]:
                results.update(self.index["tags"][tag])
        return [n for n in [self.get_node(nid) for nid in results] if n is not None]

    def get_index_size(self) -> dict:
        """Return basic stats about the index."""
        index_str = json.dumps(self.index)
        return {
            "node_count": len(self.index.get("nodes", {})),
            "tag_count": len(self.index.get("tags", {})),
            "link_count": len(self.index.get("links", {})),
            "index_chars": len(index_str),
            "index_tokens_approx": len(index_str) // 4,
        }
