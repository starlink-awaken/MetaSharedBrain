"""
Memory Consolidator (Epoch 3)
Transforms raw Argus trends into structured knowledge summaries.
"""

import json
from datetime import datetime
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent
TRENDS_DIR = ROOT_DIR / "07-memory/05-knowledge/world/trends"
SUMMARIES_DIR = ROOT_DIR / "07-memory/05-knowledge/world/summaries"


class MemoryConsolidator:
    def __init__(self):
        SUMMARIES_DIR.mkdir(parents=True, exist_ok=True)

    def consolidate_daily(self):
        """Aggregate all trends from today into a single summary file."""
        today_str = datetime.now().strftime("%Y-%m-%d")
        summary_file = SUMMARIES_DIR / f"{today_str}-daily-brief.md"

        trends = []
        if not TRENDS_DIR.exists():
            print("[Consolidator] No trends directory found.")
            return

        for f in TRENDS_DIR.glob("*.json"):
            # Check if file modification time is today
            mtime = datetime.fromtimestamp(f.stat().st_mtime)
            if mtime.strftime("%Y-%m-%d") == today_str:
                try:
                    with open(f, encoding="utf-8") as jf:
                        trends.append(json.load(jf))
                except Exception:
                    pass

        if not trends:
            print("[Consolidator] No trends found for today.")
            return

        # Generate Markdown
        content = f"# 🌍 Daily Knowledge Brief: {today_str}\n\n"
        content += f"**Total Items**: {len(trends)}\n\n"

        # Group by Source
        by_source = {}
        for t in trends:
            src = t.get("source", "Unknown")
            if src not in by_source:
                by_source[src] = []
            by_source[src].append(t)

        for src, items in by_source.items():
            content += f"## {src}\n"
            for item in items:
                title = item.get("title", "No Title")
                url = item.get("url", "#")
                summary = item.get("summary", "")
                content += f"- [{title}]({url})\n"
                if summary:
                    content += f"  > {summary}\n"
            content += "\n"

        with open(summary_file, "w", encoding="utf-8") as f:
            f.write(content)

        print(f"[Consolidator] Generated summary: {summary_file}")


if __name__ == "__main__":
    mc = MemoryConsolidator()
    mc.consolidate_daily()
