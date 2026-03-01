"""
Mnemosyne 2.0: Refinery Agent Implementation.
Location: 08-infrastructure/02-systems/mnemosyne/refinery.py
Description: Distills raw feedback into structured knowledge shards.
"""

import datetime
import os
import shutil
from pathlib import Path

try:
    from shards import ShardManager
except ImportError:
    # Handle relative import for testing
    import sys

    sys.path.append(os.path.dirname(__file__))
    from shards import ShardManager


class Refinery:
    def __init__(self, root_dir: str):
        self.root_dir = Path(root_dir)
        self.feedback_dir = self.root_dir / "07-memory/06-feedback"
        self.archive_dir = self.root_dir / "09-output/02-archive/feedback"
        self.shards = ShardManager(root_dir)
        self._ensure_dirs()

    def _ensure_dirs(self):
        if not self.archive_dir.exists():
            self.archive_dir.mkdir(parents=True, exist_ok=True)

    def refine(self):
        """Main refinery loop: Process feedback files."""
        print("[Refinery] Scanning for raw feedback...")
        if not self.feedback_dir.exists():
            print("[Refinery] Feedback directory not found.")
            return

        processed_count = 0
        for file in self.feedback_dir.glob("*.md"):
            if file.name.startswith("README"):
                continue

            print(f"[Refinery] Processing: {file.name}")
            self._process_file(file)
            processed_count += 1

        print(f"[Refinery] Refined {processed_count} items.")

    def _process_file(self, filepath: Path):
        """Distill a single file and store in shards."""
        try:
            with open(filepath) as f:
                content = f.read()

            # 1. Analyze Content (Simulated Intelligence)
            # In a real system, this would use an LLM to extract insights.
            # Here we use heuristics based on filename or content tags.

            shard_name = "World"  # Default
            tags = []

            if "code" in content.lower() or "python" in content.lower():
                shard_name = "Coding"
                tags.append("code")
            elif "rfc" in content.lower() or "protocol" in content.lower():
                shard_name = "Governance"
                tags.append("governance")

            # 2. Synthesize Knowledge
            title = f"Knowledge from {filepath.stem}"
            summary = f"Distilled from {filepath.name} on {datetime.datetime.now()}\n\n"

            # Simple extraction: take the first 500 chars as a summary
            summary += content[:500] + "...\n\n(See archive for full details)"

            # 3. Store in Shard
            self.shards.store(shard_name, title, summary, tags)

            # 4. Archive Original
            shutil.move(str(filepath), str(self.archive_dir / filepath.name))
            print(f"[Refinery] Archived original to {self.archive_dir}")

        except Exception as e:
            print(f"[Refinery] Error processing {filepath.name}: {e}")


if __name__ == "__main__":
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
    refinery = Refinery(root)
    refinery.refine()
