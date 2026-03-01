"""
Semantic Indexer (Phase 13: Knowledge Management)
Location: 08-infrastructure/02-systems/memory/semantic_indexer.py
Description: Generates high-dimensional knowledge heatmaps from Markdown repositories.
"""

import json
import os
import re
import time
from pathlib import Path
from typing import Any


class SemanticIndexer:
    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.knowledge_dir = self.root_dir / "07-memory/05-knowledge"
        self.output_path = self.root_dir / "09-output/01-reports/knowledge_heatmap.json"

    def scan_and_cluster(self) -> dict[str, Any]:
        """Scans Markdown files and extracts a weighted topic map."""
        print(f"[Indexer] Starting semantic scan of {self.knowledge_dir}...")

        heatmap = {
            "timestamp": time.time(),
            "topics": {},
            "link_density": 0.0
        }

        total_files = 0
        total_links = 0

        if not self.knowledge_dir.exists():
            return heatmap

        for root, _, files in os.walk(self.knowledge_dir):
            for file in files:
                if not file.endswith(".md"):
                    continue
                total_files += 1
                path = Path(root) / file

                try:
                    content = path.read_text(encoding='utf-8')
                    # Extract H1/H2 as core topics
                    headers = re.findall(r"^#+\s+(.*)", content, re.MULTILINE)
                    for h in headers:
                        h_clean = h.strip().lower()
                        heatmap["topics"][h_clean] = heatmap["topics"].get(h_clean, 0) + 1

                    # Extract WikiLinks density
                    links = re.findall(r"\[\[(.*?)\]\]", content)
                    total_links += len(links)
                except Exception:
                    continue

        if total_files > 0:
            heatmap["link_density"] = round(total_links / total_files, 2)

        # Sort topics by importance
        sorted_topics = dict(sorted(heatmap["topics"].items(), key=lambda item: item[1], reverse=True))
        heatmap["topics"] = sorted_topics

        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        self.output_path.write_text(json.dumps(heatmap, indent=2, ensure_ascii=False))
        print(f"[Indexer] Heatmap generated: {self.output_path}")
        return heatmap

if __name__ == "__main__":
    current_path = Path(__file__).resolve()
    root = current_path.parents[3]
    indexer = SemanticIndexer(root)
    indexer.scan_and_cluster()
