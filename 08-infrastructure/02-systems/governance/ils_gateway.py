import hashlib
import json
import os
import re
import sqlite3
import sys
import time
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any

import yaml


class action_status(Enum):
    PERMITTED = "permitted"
    DEGRADED = "degraded"
    BLOCKED = "blocked"
    REJECTED = "rejected"


@dataclass
class verification_result:
    status: action_status
    reason: str
    risk_score: float
    audit_id: str
    encryption_required: bool = False


try:
    from in_situ_governor import ActionStatus, InSituGovernor
except ImportError:
    from system_loader import SystemLoader

    InSituGovernor = SystemLoader.load(
        candidates=["in_situ_governor", "in-situ-governor"], symbol="InSituGovernor", required=True
    )
    ActionStatus = SystemLoader.load(
        candidates=["in_situ_governor", "in-situ-governor"], symbol="ActionStatus", required=True
    )


class ils_gateway:
    def __init__(self, db_path: str = "07-memory/02-state/omniscient_chain.db"):
        self.root_dir = Path(__file__).resolve().parents[3]
        self.db_path = self._resolve_path(db_path)
        self._init_omniscient_chain()
        self.matrix_path = self._resolve_path(
            "08-infrastructure/02-systems/matrix/matrix_data.json"
        )
        self.rules_path = self._resolve_path(
            "08-infrastructure/02-systems/governance/constraints/rules/meta-rules.yaml"
        )

        current_dir = str(Path(__file__).parent.resolve())
        if current_dir not in sys.path:
            sys.path.insert(0, current_dir)

        # Add core for system_loader
        core_path = str(self.root_dir / "08-infrastructure/02-systems/core")
        if core_path not in sys.path:
            sys.path.append(core_path)

        from autonomy_manager import AutonomyManager
        from health_manager import SystemHealthManager

        self.governor = InSituGovernor()
        self.health = SystemHealthManager()
        self.autonomy = AutonomyManager()
        self.health.db_path = self._resolve_path("07-memory/02-state/event_log.db")

    def _init_omniscient_chain(self):
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS audit_chain (
                    id TEXT PRIMARY KEY,
                    timestamp REAL,
                    actor TEXT,
                    intent TEXT,
                    target_path TEXT,
                    risk_score REAL,
                    status TEXT,
                    reason TEXT,
                    checksum TEXT
                )
            """)
            conn.commit()

    def verify(self, intent: Any) -> verification_result:
        risk_score = self._calculate_risk(intent)
        context_load = self._estimate_context_load()

        try:
            gov_status = self.governor.pre_action_intercept(intent, actor_layer=3)

            if gov_status == ActionStatus.BLOCKED:
                return self._finalize_verification(
                    intent, action_status.BLOCKED, "In-situ Governor Block", risk_score
                )
            if hasattr(ActionStatus, "PREEMPTED") and gov_status == ActionStatus.PREEMPTED:
                return self._finalize_verification(
                    intent,
                    action_status.DEGRADED,
                    "Rule-I preempted by higher-priority interrupt",
                    max(risk_score, 0.75),
                )
            if gov_status == ActionStatus.DEGRADED:
                return self._finalize_verification(
                    intent,
                    action_status.DEGRADED,
                    "In-situ Governor degraded mode",
                    max(risk_score, 0.65),
                )
        except Exception as e:
            return self._finalize_verification(
                intent, action_status.REJECTED, f"Governance Error: {str(e)}", risk_score
            )

        if self.health.get_degradation_level(context_load) >= 2:
            if context_load >= 0.95:
                self.health.handle_emergency()
                return self._finalize_verification(
                    intent,
                    action_status.BLOCKED,
                    "Rule-R critical load, emergency compact triggered",
                    max(risk_score, 0.9),
                )
            return self._finalize_verification(
                intent,
                action_status.DEGRADED,
                "Rule-R degradation due to high context load",
                max(risk_score, 0.6),
            )

        return self._finalize_verification(
            intent, action_status.PERMITTED, "All checks passed", risk_score
        )

    def _calculate_risk(self, intent: Any) -> float:
        score = 0.05
        matrix_data = self._load_matrix_data()
        rule_map = self._load_rule_map()

        if not getattr(intent, "reversible", True):
            score += 0.25

        target_layer = max(0, min(4, int(getattr(intent, "target_layer", 4))))
        score += (4 - target_layer) * 0.08

        l0_rule = rule_map.get("l0-sealed", {})
        l0_pattern = l0_rule.get("path_pattern")
        target_path = str(getattr(intent, "target_path", ""))
        if l0_pattern and re.match(l0_pattern, target_path):
            score += 0.45
            if int(getattr(intent, "priority", 3)) > 0:
                score += 0.15

        target_nodes = self._match_nodes_by_target(matrix_data, target_path)
        if not target_nodes:
            score += 0.2
        else:
            inactive = [n for n in target_nodes if str(n.get("status", "")).upper() != "ACTIVE"]
            if inactive:
                score += 0.15

            max_degree = max(
                self._relation_degree(matrix_data, n.get("id", "")) for n in target_nodes
            )
            if max_degree == 0:
                score += 0.15
            elif max_degree < 2:
                score += 0.08

        context_threshold = self._extract_context_threshold(rule_map)
        context_load = self._estimate_context_load()
        if context_load >= context_threshold:
            score += 0.25

        interrupt_level = self._highest_pending_interrupt_level()
        if interrupt_level is not None:
            if interrupt_level <= 1:
                score += 0.25
            elif interrupt_level == 2:
                score += 0.1

        return min(max(score, 0.0), 1.0)

    def _load_matrix_data(self) -> dict[str, Any]:
        if not os.path.exists(self.matrix_path):
            return {"nodes": [], "relations": []}
        try:
            with open(self.matrix_path, encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    return data
        except Exception:
            return {"nodes": [], "relations": []}
        return {"nodes": [], "relations": []}

    def _load_rule_map(self) -> dict[str, dict[str, Any]]:
        if not os.path.exists(self.rules_path):
            return {}
        try:
            with open(self.rules_path, encoding="utf-8") as f:
                raw = yaml.safe_load(f) or {}
        except Exception:
            return {}

        result: dict[str, dict[str, Any]] = {}
        for rule in raw.get("rules", []):
            rule_id = str(rule.get("id", "")).strip()
            if rule_id:
                result[rule_id] = rule
        return result

    def _extract_context_threshold(self, rule_map: dict[str, dict[str, Any]]) -> float:
        threshold = 0.9
        rule = rule_map.get("rule-r-context", {})
        condition = rule.get("condition", {}) if isinstance(rule, dict) else {}
        value = condition.get("threshold")
        if isinstance(value, (int, float)):
            threshold = float(value)
        return max(0.0, min(1.0, threshold))

    def _match_nodes_by_target(
        self, matrix_data: dict[str, Any], target_path: str
    ) -> list[dict[str, Any]]:
        nodes = matrix_data.get("nodes", []) if isinstance(matrix_data, dict) else []
        if not target_path:
            return []

        first_segment = target_path.split("/", 1)[0]
        pillar_prefix = None
        if len(first_segment) >= 2 and first_segment[:2].isdigit():
            pillar_prefix = int(first_segment[:2])

        matches: list[dict[str, Any]] = []
        low_path = target_path.lower()
        low_first = first_segment.lower()

        for node in nodes:
            node_id = str(node.get("id", ""))
            node_name = str(node.get("name", ""))
            node_pillar = node.get("pillar")

            if (
                pillar_prefix is not None
                and isinstance(node_pillar, int)
                and node_pillar == pillar_prefix
            ):
                matches.append(node)
                continue
            if low_first and low_first in node_id.lower():
                matches.append(node)
                continue
            if low_path in node_name.lower():
                matches.append(node)

        dedup: dict[str, dict[str, Any]] = {}
        for node in matches:
            node_id = str(node.get("id", ""))
            if node_id:
                dedup[node_id] = node
        return list(dedup.values())

    def _relation_degree(self, matrix_data: dict[str, Any], node_id: str) -> int:
        if not node_id:
            return 0
        degree = 0
        for relation in matrix_data.get("relations", []):
            source = relation.get("source")
            target = relation.get("target")
            if source == node_id or target == node_id:
                degree += 1
        return degree

    def _estimate_context_load(self) -> float:
        db_path = getattr(self.health, "db_path", "07-memory/02-state/event_log.db")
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

    def _highest_pending_interrupt_level(self) -> int | None:
        queue_path = self._resolve_path("07-memory/02-state/interrupt_queue.json")
        if not os.path.exists(queue_path):
            return None
        try:
            with open(queue_path, encoding="utf-8") as f:
                queue = json.load(f)
            pending = [item for item in queue if item.get("status") == "pending"]
            if not pending:
                return None
            levels = []
            for item in pending:
                level = item.get("level")
                if isinstance(level, int):
                    levels.append(level)
            if not levels:
                return None
            return min(levels)
        except Exception:
            return None

    def _resolve_path(self, path_value: str) -> str:
        path = Path(path_value)
        if path.is_absolute():
            return str(path)
        return str((self.root_dir / path).resolve())

    def _finalize_verification(
        self, intent: Any, status: action_status, reason: str, risk: float
    ) -> verification_result:
        audit_id = hashlib.sha256(f"{intent.id}-{time.time()}".encode()).hexdigest()[:12]

        audit_entry = {
            "id": audit_id,
            "timestamp": time.time(),
            "actor": intent.actor,
            "intent": intent.operation,
            "target_path": intent.target_path,
            "risk_score": risk,
            "status": status.value,
            "reason": reason,
        }

        audit_entry["checksum"] = hashlib.md5(json.dumps(audit_entry).encode()).hexdigest()

        self._record_audit(audit_entry)

        return verification_result(
            status=status,
            reason=reason,
            risk_score=risk,
            audit_id=audit_id,
            encryption_required=(risk > 0.5),
        )

    def _record_audit(self, entry: dict[str, Any]):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT INTO audit_chain VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    entry["id"],
                    entry["timestamp"],
                    entry["actor"],
                    entry["intent"],
                    entry["target_path"],
                    entry["risk_score"],
                    entry["status"],
                    entry["reason"],
                    entry["checksum"],
                ),
            )
            conn.commit()


if __name__ == "__main__":
    gateway = ils_gateway()

    class ExampleIntent:
        def __init__(self):
            self.id = "test-ils-001"
            self.actor = "Antigravity"
            self.target_path = "06-context/test.md"
            self.operation = "write"
            self.target_layer = 3
            self.reversible = True
            self.priority = 3

    test_intent = ExampleIntent()
    result = gateway.verify(test_intent)
    print(f"ILS Verification Result: {result}")
