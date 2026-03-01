"""
Triple Layer Bot 2.0 (Antibody)
Location: 08-infrastructure/02-systems/antibody/bots/triple_layer_bot.py
Description: Enforces R2 (Triple-Layer Loading) by inserting Formal Summary sections.
"""

import os
import re
from pathlib import Path

# Add project root to path
# This file is in 08-infrastructure/02-systems/antibody/bots/
current_path = Path(__file__).resolve()
for parent in current_path.parents:
    if parent.name == "SharedBrain":
        ROOT_DIR = parent
        break
else:
    ROOT_DIR = current_path.parents[3]

IGNORE_DIRS = {
    ".git", ".obsidian", ".trash", "node_modules", "__pycache__", ".DS_Store",
    "06-context/30-areas/rfc/active/reviews", "09-output", ".spec-workflow",
    ".ruff_cache", ".claude", ".github", ".vscode", ".idea", ".venv", "99-backup"
}

class TripleLayerBot:
    def __init__(self, root_dir: str = str(ROOT_DIR)):
        self.root_dir = Path(root_dir)

    def scan_and_fix(self, dry_run: bool = True):
        print(f"[TripleLayerBot 2.0] Fixing R2 violations (Dry Run: {dry_run})...")
        count = 0

        for root, _dirs, files in os.walk(self.root_dir):
            # Pruning
            if any(p in root for p in IGNORE_DIRS):
                continue

            for file in files:
                if not file.endswith(".md"):
                    continue

                path = Path(root) / file
                if file in ["README.md", "LICENSE", "CLAUDE.md", "AGENTS.md", "SOUL.md", "METAX.md"]:
                    continue

                if self._process_file(path, dry_run):
                    count += 1

        print(f"[TripleLayerBot 2.0] Fixed {count} files.")

    def _process_file(self, path: Path, dry_run: bool) -> bool:
        try:
            content = path.read_text(encoding="utf-8")
        except Exception:
            return False

        if "## 0. 形式化摘要 ≝" in content:
            return False

        # Construct template
        name = path.stem.replace("-", " ").capitalize()
        template = f"\n## 0. 形式化摘要 ≝\n\n```\n{name} ≝ {{ ... }}\n```\n\n"

        if content.startswith("---"):
            # Insert after frontmatter
            match = re.search(r"---\n.*?\n---", content, re.DOTALL)
            if match:
                pos = match.end()
                new_content = content[:pos] + template + content[pos:]
            else:
                new_content = template + content
        else:
            new_content = template + content

        if not dry_run:
            try:
                path.write_text(new_content, encoding="utf-8")
                return True
            except Exception:
                return False
        return True

if __name__ == "__main__":
    bot = TripleLayerBot()
    bot.scan_and_fix(dry_run=False)
