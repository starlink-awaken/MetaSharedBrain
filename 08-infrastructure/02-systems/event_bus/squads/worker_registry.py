#!/usr/bin/env python3
"""
🤖 Worker Registry — SharedBrain Phase 3.2
Parses worker profiles and maps their capabilities for the Matcher.
"""

import json
import re
from pathlib import Path
from typing import Any

# Paths
ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent.parent
WORKERS_DIR = ROOT_DIR / "05-actors/03-workers"

class WorkerRegistry:
    def __init__(self):
        self.workers = {}

    def discover_workers(self) -> dict[str, Any]:
        """Scans the workers directory and parses Markdown profiles."""
        for f in WORKERS_DIR.glob("@worker-*.md"):
            worker_id = f.name.replace(".md", "").lower()
            try:
                with open(f, encoding='utf-8') as file:
                    content = file.read()
                    self.workers[worker_id] = self._parse_worker_profile(worker_id, content)
            except Exception as e:
                print(f"Warning: Failed to parse {f.name}: {e}")
        return self.workers

    def _parse_worker_profile(self, worker_id: str, content: str) -> dict[str, Any]:
        """Extracts capabilities and scores from worker profile."""
        profile = {
            "id": worker_id,
            "capabilities": {},
            "role": "worker",
            "trust_score": 0.5
        }

        # 1. Parse Role Type/Archetype
        role_match = re.search(r"archetype \| `?(.*?)`?", content, re.IGNORECASE)
        if role_match:
            profile["role"] = role_match.group(1).strip("`").lower()

        # 2. Parse Trust Score
        trust_match = re.search(r"trust_score \| `?(\d+)`?", content)
        if trust_match:
            profile["trust_score"] = int(trust_match.group(1)) / 100.0

        # 3. Parse Capabilities Section (Stars to Float)
        cap_section = re.search(r"### \[8\] 能力 \(Capabilities\)(.*?)###", content, re.DOTALL)
        if not cap_section:
            cap_section = re.search(r"## \[8\] 能力 \(Capabilities\)(.*?)##", content, re.DOTALL)
        if not cap_section:
            cap_section = re.search(r"### \[8\] 能力 \(Capabilities\)(.*)", content, re.DOTALL)

        if cap_section:
            cap_text = cap_section.group(1)
            # Find all starred capabilities (supports - **Name** and simple Name)
            cap_matches = re.finditer(r"[- ]*(\*\*)?(.*?)\1?\s*[:：]?\s*([★☆]{1,5})", cap_text)
            for m in cap_matches:
                name = m.group(2).strip()
                stars = m.group(3)
                score = stars.count("★") / 5.0
                profile["capabilities"][name] = score

        return profile

if __name__ == "__main__":
    registry = WorkerRegistry()
    workers = registry.discover_workers()
    print(json.dumps(workers, indent=2, ensure_ascii=False))
