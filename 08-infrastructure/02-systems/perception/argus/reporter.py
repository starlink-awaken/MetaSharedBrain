"""
Argus: Reporter Agent Implementation.
Location: 08-infrastructure/02-systems/argus/reporter.py
Description: Generates Daily Briefings from analyzed data.
"""

import datetime
from pathlib import Path


class Reporter:
    def __init__(self, root_dir: str):
        self.root_dir = Path(root_dir)
        self.output_dir = self.root_dir / "07-memory/06-feedback/argus"
        self._ensure_dir()

    def _ensure_dir(self):
        if not self.output_dir.exists():
            self.output_dir.mkdir(parents=True, exist_ok=True)

    def report(self, items: list[dict]):
        """Generate and save the briefing."""
        if not items:
            print("[Reporter] No items to report.")
            return

        date_str = datetime.datetime.now().strftime("%Y-%m-%d")
        filename = f"Argus-Briefing-{date_str}.md"
        filepath = self.output_dir / filename

        content = self._generate_markdown(items, date_str)

        with open(filepath, "w") as f:
            f.write(content)

        print(f"[Reporter] Briefing saved to: {filepath}")

    def _generate_markdown(self, items: list[dict], date_str: str) -> str:
        md = f"""---
Type: Feedback
Status: FINAL
Version: 1.0
Owner: @Worker-Antigravity
Authority: 04-governance/03-standards/soul-interface.md
Created: {date_str}
Source: Argus
---

# Argus Daily Briefing ({date_str})

## 1. Executive Summary
Argus has scanned external sources and identified {len(items)} relevant items for SharedBrain.

## 2. Intelligence Feed
"""

        # Group by Source
        sources = {}
        for item in items:
            src = item.get("source", "Unknown")
            if src not in sources:
                sources[src] = []
            sources[src].append(item)

        for src, src_items in sources.items():
            md += f"\n### {src}\n"
            for item in src_items:
                md += f"- **[{item['title']}]({item['link']})**\n"
                md += f"  - *Analysis*: {item.get('analysis')}\n"
                # md += f"  - *Summary*: {item.get('summary')[:200]}...\n"

        md += "\n## 3. Recommended Actions\n"
        md += "- Review high-relevance items.\n"
        md += "- Mnemosyne Refinery will automatically ingest this briefing.\n"

        return md
