import importlib
import json
import os
import re
import sqlite3

# Add system paths
import sys
import time
from pathlib import Path
from typing import Any

sys.path.append(str(Path("08-infrastructure/02-systems/governance").resolve()))

InterruptManager = None
InterruptLevel = None
SystemHealthManager = None

for module_name in ["interrupt_manager", "interrupt-manager"]:
    try:
        module = importlib.import_module(module_name)
        InterruptManager = module.InterruptManager
        InterruptLevel = module.InterruptLevel
        break
    except Exception:
        continue

for module_name in ["health_manager", "health-manager"]:
    try:
        module = importlib.import_module(module_name)
        SystemHealthManager = module.SystemHealthManager
        break
    except Exception:
        continue


class ActiveSuggestionSystem:
    def __init__(
        self,
        bulletin_path: str = "08-infrastructure/01-hive/Bulletin.md",
        matrix_path: str = "08-infrastructure/02-systems/matrix/matrix_data.json",
        event_log_db_path: str = "07-memory/02-state/event_log.db",
        threshold_seconds: int = 1800,
    ):
        self.root_dir = Path(__file__).resolve().parents[3]
        self.bulletin_path = self._resolve_path(bulletin_path)
        self.matrix_path = self._resolve_path(matrix_path)
        self.event_log_db_path = self._resolve_path(event_log_db_path)
        self.threshold = threshold_seconds
        self.interrupt_mgr = (
            InterruptManager(
                queue_path=self._resolve_path("07-memory/02-state/interrupt_queue.json")
            )
            if InterruptManager
            else None
        )
        self.health_mgr = SystemHealthManager() if SystemHealthManager else None
        if self.health_mgr:
            self.health_mgr.db_path = self.event_log_db_path
            self.health_mgr.archive_dir = self._resolve_path("07-memory/12-archive")
            os.makedirs(self.health_mgr.archive_dir, exist_ok=True)

    def check_for_stagnation(self):
        """Checks if the human operator has been inactive for too long."""
        last_timestamp = self._get_last_activity_time()
        if not last_timestamp:
            return

        idle_time = time.time() - last_timestamp
        if idle_time > self.threshold:
            print(f"[ActiveSuggestion] Human idle for {idle_time:.0f}s. Triggering INT2.")
            self._trigger_suggestion()

    def _get_last_activity_time(self) -> float:
        if not os.path.exists(self.bulletin_path):
            return 0.0

        with open(self.bulletin_path, encoding="utf-8") as f:
            lines = f.readlines()

        for line in reversed(lines):
            match = re.search(r"\[(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\]", line)
            if match:
                ts_str = match.group(1)
                return time.mktime(time.strptime(ts_str, "%Y-%m-%d %H:%M:%S"))

        return 0.0

    def _load_matrix(self) -> dict[str, Any]:
        try:
            if not os.path.exists(self.matrix_path):
                return {"nodes": [], "relations": []}

            with open(self.matrix_path, encoding="utf-8") as f:
                matrix = json.load(f)
            if isinstance(matrix, dict):
                return matrix
            return {"nodes": [], "relations": []}
        except Exception as e:
            print(f"[ActiveSuggestionSystem] Failed to read Matrix: {e}")
            return {"nodes": [], "relations": []}

    def _node_maturity(self, node: dict[str, Any], relations: list[dict[str, Any]]) -> int:
        raw = node.get("maturity")
        if isinstance(raw, (int, float)):
            return int(max(0, min(100, raw)))

        status = str(node.get("status", "ACTIVE")).upper()
        base = 70 if status == "ACTIVE" else 45

        node_id = str(node.get("id", ""))
        degree = 0
        for relation in relations:
            if relation.get("source") == node_id or relation.get("target") == node_id:
                degree += 1

        return int(max(0, min(100, base + min(20, degree * 5))))

    def _estimate_context_load(self) -> float:
        if not self.health_mgr:
            return 0.0

        db_path = getattr(self.health_mgr, "db_path", self.event_log_db_path)
        size_ratio = 0.0
        pending_ratio = 0.0

        if os.path.exists(db_path):
            try:
                size_ratio = min(1.0, os.path.getsize(db_path) / (100 * 1024 * 1024))
            except OSError:
                size_ratio = 0.0

            try:
                with sqlite3.connect(db_path) as conn:
                    cursor = conn.execute("SELECT COUNT(*) FROM events")
                    total = int(cursor.fetchone()[0] or 0)
                    if total > 0:
                        cursor = conn.execute(
                            "SELECT COUNT(*) FROM events WHERE status IN ('pending', 'frozen')"
                        )
                        pending = int(cursor.fetchone()[0] or 0)
                        pending_ratio = pending / total
            except sqlite3.Error:
                pending_ratio = 0.0

        return min(1.0, size_ratio * 0.55 + pending_ratio * 0.45)

    def _low_maturity_nodes(
        self, matrix: dict[str, Any], threshold: int = 75
    ) -> list[dict[str, Any]]:
        nodes = matrix.get("nodes", []) if isinstance(matrix, dict) else []
        relations = matrix.get("relations", []) if isinstance(matrix, dict) else []

        result: list[dict[str, Any]] = []
        for node in nodes:
            maturity = self._node_maturity(node, relations)
            if maturity < threshold:
                node_id = str(node.get("id", ""))
                degree = 0
                for relation in relations:
                    if relation.get("source") == node_id or relation.get("target") == node_id:
                        degree += 1
                result.append(
                    {
                        "id": node_id,
                        "name": str(node.get("name", "")),
                        "pillar": node.get("pillar"),
                        "maturity": maturity,
                        "degree": degree,
                    }
                )

        result.sort(key=lambda item: (item["maturity"], item["degree"]))
        return result

    def _suggestion_for_node(self, node: dict[str, Any]) -> str:
        node_id = node.get("id", "unknown")
        node_name = node.get("name", node_id)
        maturity = node.get("maturity", 0)
        degree = node.get("degree", 0)
        pillar = node.get("pillar", "?")

        if degree == 0:
            action = "补充至少一条关系边并建立上下游依赖映射"
        elif degree == 1:
            action = "增强跨柱连接，避免单点上下文"
        else:
            action = "执行针对性修复并更新节点成熟度证据"

        return (
            f"P{pillar} 节点 {node_name} ({node_id}) 成熟度 {maturity}/100，"
            f"连接度 {degree}，建议：{action}"
        )

    def _generate_suggestions(self) -> list[str]:
        matrix = self._load_matrix()
        low_nodes = self._low_maturity_nodes(matrix, threshold=75)

        suggestions: list[str] = []
        context_load = self._estimate_context_load()
        if self.health_mgr:
            level = self.health_mgr.get_degradation_level(context_load)
            if level >= 2:
                suggestions.append(
                    f"Rule-R 负载偏高 ({context_load * 100:.0f}%)，建议先执行 memory compact 再推进矩阵修复"
                )

        if low_nodes:
            for node in low_nodes[:5]:
                suggestions.append(self._suggestion_for_node(node))
        else:
            suggestions.append("Ten-Pillar Matrix 当前无低成熟度节点，建议执行一次全链路一致性审计")

        return suggestions[:5]

    def _trigger_suggestion(self):
        suggestions = self._generate_suggestions()
        payload = {
            "msg": "Human operator seems stagnant. Suggestions generated from low-maturity matrix nodes.",
            "suggestions": suggestions,
        }

        if self.interrupt_mgr:
            self.interrupt_mgr.raise_interrupt(
                InterruptLevel.INT2, "ActiveSuggestionSystem", payload, caller="ActiveSuggestionSystem"
            )
            print("  ✅ INT2 Suggestion raised with dynamic suggestions.")
        else:
            print("[ActiveSuggestionSystem] Generated suggestions (no interrupt mgr):")
            for i, s in enumerate(suggestions, 1):
                print(f"  {i}. {s}")

    def _resolve_path(self, path_value: str) -> str:
        path = Path(path_value)
        if path.is_absolute():
            return str(path)
        return str((self.root_dir / path).resolve())


if __name__ == "__main__":
    suggester = ActiveSuggestionSystem(threshold_seconds=10)
    suggester._trigger_suggestion()  # Manually trigger to see dynamic suggestions
