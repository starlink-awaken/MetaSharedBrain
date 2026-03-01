"""
Promotion Engine (Great Council)
Location: 08-infrastructure/02-systems/governance/promotion_engine.py
Description: Automates Worker level promotion based on historical success in Memory.
"""

import re
import sqlite3
from pathlib import Path

import yaml


class PromotionEngine:
    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.db_path = self.root_dir / "07-memory/04-sqlite/memory.db"
        self.workers_dir = self.root_dir / "05-actors/03-workers"

    def evaluate_worker(self, worker_id: str) -> bool:
        """Analyzes experience records and promotes if threshold met."""
        print(f"[Promotion] Evaluating performance for: {worker_id}")

        # 1. Count successes in memory
        with sqlite3.connect(str(self.db_path)) as conn:
            cursor = conn.execute(
                "SELECT COUNT(*) FROM experiences WHERE outcome LIKE '%Coherence%' AND metadata LIKE '%\"intent\": \"remediate\"%'"
            )
            success_count = cursor.fetchone()[0]

        print(f"  [Metrics] Success Cycles: {success_count}")

        # 2. Threshold check (e.g., 5 successes for level up)
        if success_count >= 5:
            return self._promote_worker(worker_id, "SENIOR")
        return False

    def _promote_worker(self, worker_id: str, new_level: str) -> bool:
        wid = worker_id if worker_id.startswith("@") else f"@{worker_id}"
        profile_path = self.workers_dir / f"{wid.lower()}.md"

        if not profile_path.exists():
            return False

        content = profile_path.read_text(encoding='utf-8')
        match = re.match(r"^---\n(.*?)\n---", content, re.DOTALL)

        if match:
            data = yaml.safe_load(match.group(1)) or {}
            old_level = data.get("level", "JUNIOR")
            if old_level == new_level:
                return False

            data["level"] = new_level
            data["updated"] = time.strftime("%Y-%m-%d")

            new_yaml = yaml.dump(data, default_flow_style=False, sort_keys=False).strip()
            new_content = re.sub(r"^---\n(.*?)\n---", f"---\n{new_yaml}\n---", content, count=1, flags=re.DOTALL)
            profile_path.write_text(new_content, encoding='utf-8')
            print(f"  [PROMOTION] {wid} elevated to {new_level}!")
            return True
        return False

import time  # noqa: E402
