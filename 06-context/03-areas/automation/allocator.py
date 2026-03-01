import json
import os
import random
import re
import time
from collections import defaultdict
from typing import Any


class WorkerAllocator:
    """
    WorkerAllocator: Dynamic resource allocation for tasks.
    Enhanced with:
    - Heartbeat-based health checks
    - Hive-CCI integration
    - Current Workload analysis from GLOBAL_TODO.md
    """

    def __init__(self, hive_path: str):
        self.hive_path = hive_path
        self.inbox_path = os.path.join(hive_path, "Inbox")
        self.okr_path = os.path.join(
            os.path.dirname(hive_path), "../../04-governance/05-hive-org/role_okrs.json"
        )
        self.todo_path = os.path.join(
            os.path.dirname(hive_path), "../../06-context/20-projects/todos/GLOBAL_TODO.md"
        )
        # Heartbeat timeout: 10 minutes
        self.heartbeat_timeout = 600

    def get_worker_load(self) -> dict[str, int]:
        """
        Analyze GLOBAL_TODO.md to count active tasks per worker.
        """
        load = defaultdict(int)
        if not os.path.exists(self.todo_path):
            return load

        try:
            with open(self.todo_path, encoding="utf-8") as f:
                content = f.read()
                # Find unfinished tasks: - [ ] ... @Worker-Name
                # Or just search for @worker-name in [ ] lines
                lines = content.split("\n")
                for line in lines:
                    if "- [ ]" in line:
                        # Extract worker name like @Worker-Claude
                        match = re.search(r"@Worker-([\w-]+)", line, re.IGNORECASE)
                        if match:
                            name = match.group(1).lower()
                            load[name] += 1
        except Exception:
            pass
        return load

    def get_available_workers(self) -> list[dict[str, Any]]:
        """
        List healthy workers from the Hive Inbox with their CCI scores and current load.
        """
        if not os.path.exists(self.inbox_path):
            return [{"id": "keeper", "cci": 0.5, "load": 0}]

        # 1. Load CCI scores
        cci_data = {}
        if os.path.exists(self.okr_path):
            try:
                with open(self.okr_path) as f:
                    cci_data = json.load(f).get("roles", {})
            except Exception:
                pass

        # 2. Load current workload
        workloads = self.get_worker_load()

        workers = []
        now = time.time()

        for f in os.listdir(self.inbox_path):
            file_path = os.path.join(self.inbox_path, f)
            if (now - os.path.getmtime(file_path)) > self.heartbeat_timeout:
                continue

            name = None
            if f.startswith("worker-") and f.endswith(".md"):
                name = f.replace("worker-", "").replace(".md", "")
            elif f.startswith("@-") and f.endswith(".md"):
                name = f.replace(".md", "")

            if name:
                # Add CCI score for weighting
                score = cci_data.get(name, cci_data.get(f"@{name}", {})).get("cci_score", 0.5)
                # Get current load
                load = workloads.get(name, 0)
                workers.append({"id": name, "cci": score, "load": load})

        return workers if workers else [{"id": "keeper", "cci": 0.5, "load": 0}]

    def allocate(self, task_type: str, context: dict[str, Any] = None) -> str:
        """
        Allocate a worker for a task using CCI-weighted and Load-balanced bidding.
        """
        workers = self.get_available_workers()

        # Domain mapping
        specialists = {
            "rfc": ["claude", "open-code", "trae", "gemini-cli"],
            "code": ["antigravity", "codex", "copilot", "qwen", "gemini-cli"],
            "infra": ["builder", "kiro", "droid", "gemini-cli"],
            "security": ["devil", "sage"],
            "task": ["keeper", "trae-cn"],
        }

        # Match task type to specialists
        eligible = []
        for domain, list_of_workers in specialists.items():
            if domain in task_type.lower():
                eligible.extend([w for w in workers if w["id"] in list_of_workers])

        pool = eligible if eligible else workers

        # Weighted selection based on CCI / (1 + Load)
        # This penalizes workers with high load
        if pool:
            weights = []
            for w in pool:
                # Formula: Final_Score = CCI / (1.0 + Load * 0.5)
                # Load 0 -> Score = CCI
                # Load 2 -> Score = CCI / 2.0
                adjusted_score = float(w["cci"]) / (1.0 + int(w["load"]) * 0.5)
                weights.append(adjusted_score)

            total_weight = sum(weights)
            if total_weight > 0:
                r = random.uniform(0, total_weight)
                upto = 0
                for i, w in enumerate(pool):
                    if upto + weights[i] >= r:
                        return f"@Worker-{w['id'].capitalize()}"
                    upto += weights[i]

            return f"@Worker-{pool[0]['id'].capitalize()}"

        return "@Worker-Keeper"
