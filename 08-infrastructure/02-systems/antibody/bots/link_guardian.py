"""
Link Guardian (The Gardener's Tool)
Location: 08-infrastructure/02-systems/antibody/bots/link_guardian.py
Description: Audits and repairs WikiLinks integrity within 07-memory.

@semantic-binding-layer: BoundaryCognition
@binding-type: validator
@binding-confidence: 1.0
"""

import os
import re
from pathlib import Path


class LinkGuardian:
    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.knowledge_dir = self.root_dir / "07-memory/05-knowledge"

    def scan_broken_links(self) -> list[dict[str, str]]:
        """Finds WikiLinks [[Target]] where Target.md does not exist."""
        print("[LinkGuardian] Auditing WikiLink integrity...")
        broken = []

        # 1. Map all valid markdown stems in knowledge base
        valid_stems = set()
        for root, _, files in os.walk(self.root_dir):  # noqa: B007
            for file in files:
                if file.endswith(".md"):
                    valid_stems.add(Path(file).stem.lower())

        # 2. Scan for links
        for root, _, files in os.walk(self.knowledge_dir):
            for file in files:
                if not file.endswith(".md"): continue  # noqa: E701
                path = Path(root) / file
                try:
                    content = path.read_text(encoding='utf-8')
                    links = re.findall(r"\[\[(.*?)(?:\|.*?)?\]\]", content)
                    for link in links:
                        link_clean = link.strip().lower()
                        if link_clean not in valid_stems and not link_clean.startswith(("http", "mailto")):
                             broken.append({"file": str(path.relative_to(self.root_dir)), "target": link})
                except Exception: continue  # noqa: E701

        print(f"[LinkGuardian] Found {len(broken)} broken links.")
        return broken

    def repair_links(self, broken_links: list[dict[str, str]], dry_run: bool = True):
        """Placeholder for fuzzy-matching repair logic."""
        if not broken_links: return  # noqa: E701
        print(f"[LinkGuardian] Repairing {len(broken_links)} links (Dry Run: {dry_run})...")
        # Logic for fuzzy repair will be added in P13.3.2

if __name__ == "__main__":
    current_path = Path(__file__).resolve()
    root = current_path.parents[4]
    guardian = LinkGuardian(root)
    guardian.scan_broken_links()
