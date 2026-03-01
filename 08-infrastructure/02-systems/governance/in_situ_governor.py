import json
import os
import re
import sqlite3

# 🎯 P0-1 Fix: Proper Pathing for Standards
import sys
import time
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any

import yaml
from governance_graph import has_graph_path, map_target_nodes
from governance_services_mixin import GovernanceServicesMixin

ROOT_DIR = Path(__file__).resolve().parents[3]
DEFAULT_SPRINT_CAP_MILLI_ECU = 100000
STANDARDS_PATH = ROOT_DIR / "04-governance" / "02-standards"
if str(STANDARDS_PATH) not in sys.path:
    sys.path.insert(0, str(STANDARDS_PATH))

# 🎯 P0-2 Fix: Import fallback managers from system_loader
try:
    core_path = Path(__file__).resolve().parent.parent / "core"
    if str(core_path) not in sys.path:
        sys.path.insert(0, str(core_path))
    from system_loader import _StubHealthManager, _StubInterruptManager
except ImportError:
    try:
        from governor_stubs import _StubHealthManager, _StubInterruptManager  # noqa: F401
    except ImportError:
        # Last-resort inline fallback (minimal, no I/O)
        class _StubHealthManager:
            """Minimal last-resort fallback — real impl in governor_stubs.py."""

            def __init__(self):
                self.db_path = None
                self.archive_dir = None
                self.root_dir = None

            def evaluate_system_health(self):
                return {"status": "unknown", "load": 0.5, "checks": {}, "fallback": True}

            def get_degradation_level(self, load: float) -> int:
                return 0

            def handle_emergency(self) -> None:
                pass

        class _StubInterruptManager:
            """Minimal last-resort fallback — real impl in governor_stubs.py."""

            def __init__(self, queue_path=None):
                self.queue_path = queue_path

            def check_for_preemption(self, level: int):
                return None

class ActionStatus(str, Enum):
    PERMITTED = "permitted"
    BLOCKED = "blocked"
    DEGRADED = "degraded"
    PREEMPTED = "preempted"


try:
    from unified_models import ActionIntent
except ImportError:

    @dataclass
    class ActionIntent:
        actor: str
        operation: str
        target_path: str
        target_layer: int
        actor_layer: int = 0
        reversible: bool = True
        priority: int = 5
        id: str = ""
        context: dict[str, Any] = field(default_factory=dict)


class GovernanceViolation(Exception):
    def __init__(self, reason: str, rule_id: str):
        self.reason = reason
        self.rule_id = rule_id
        super().__init__(f"[GovernanceViolation] {rule_id}: {reason}")

    def to_dict(self):
        return {"error": "GovernanceViolation", "rule": self.rule_id, "message": self.reason}


ROOT_DIR = Path(__file__).resolve().parents[3]


class InSituGovernor(GovernanceServicesMixin):
    def __init__(self, root_dir: str = None):
        self.root_dir = Path(root_dir) if root_dir else ROOT_DIR

        # RFC-012: Sourcing from CONFIGURATION.md
        import yaml

        config_path = self.root_dir / "CONFIGURATION.md"
        config = {}
        if config_path.exists():
            with open(config_path) as f:
                content = f.read()
                import re

                yaml_match = re.search(r"```yaml\s*(.*?)\s*```", content, re.DOTALL)
                if yaml_match:
                    config = yaml.safe_load(yaml_match.group(1))

        paths = config.get("paths", {})

        # Dynamic path resolution based on central config
        self.rules_path = self._resolve_path(
            paths.get("governance", "04-governance") + "/02-standards/rules/meta-rules.yaml"
        )
        self.matrix_path = self._resolve_path(
            paths.get("infrastructure", "08-infrastructure") + "/02-systems/matrix/matrix_data.json"
        )
        self.event_db_path = self._resolve_path(
            paths.get("event_log_db", "07-memory/02-state/event_log.db")
        )
        self.interrupt_queue_path = self._resolve_path("07-memory/02-state/interrupt_queue.json")
        self.audit_db_path = self._resolve_path(
            paths.get("audit_db", "07-memory/02-state/omniscient_chain.db")
        )
        self._event_log_manager = None

        self.health_manager = self._load_health_manager()
        self.interrupt_manager = self._load_interrupt_manager()

        try:
            from constraints.arch_rule import ArchitectureRuleEngine
            from constraints.file_rule import FileRuleEngine
            from constraints.model_rule import ModelRuleEngine

            self.file_rule = FileRuleEngine(str(self.root_dir))
            self.arch_rule = ArchitectureRuleEngine(str(self.root_dir))
            self.model_rule = ModelRuleEngine()
        except ImportError:
            self.file_rule = None
            self.arch_rule = None
            self.model_rule = None

    def pre_action_intercept(self, intent: ActionIntent, actor_layer: int) -> ActionStatus:

        # 1. Axiom Trace
        if not self._trace_axiom(intent):
            return ActionStatus.BLOCKED

        # 2. L0 Rule Engines (File & Architecture)
        if self.file_rule:
            if not self.file_rule.validate_access(intent.target_path, actor_layer):
                raise GovernanceViolation(
                    f"FileRule: Access denied for {intent.target_path}", "rule-file-access"
                )
            if not self.file_rule.validate_integrity(intent.target_path):
                raise GovernanceViolation(
                    f"FileRule: Integrity check failed for {intent.target_path}",
                    "rule-file-integrity",
                )

        if self.arch_rule and intent.target_layer is not None:
            actor_layer_str = f"L{actor_layer}"
            target_layer_str = f"L{intent.target_layer}"
            if not self.arch_rule.validate_dependency(actor_layer_str, target_layer_str):
                return ActionStatus.BLOCKED

        # 3. L0 Cryptographic Seal
        if intent.target_layer == 0:
            if not self._verify_l0_seal(intent):
                raise GovernanceViolation(
                    f"L0 Seal Integrity Check Failed for '{intent.target_path}'. Requires valid cryptographic signature in Omniscient Chain.",
                    "rule-l0-seal-broken",
                )

        rti_result = self._audit_rti(intent, actor_layer)
        rti_status = rti_result.get("status", ActionStatus.PERMITTED)
        if rti_status == ActionStatus.BLOCKED:
            raise GovernanceViolation(rti_result.get("reason", "R/T/I blocked"), "rule-rti-blocked")
        if rti_status == ActionStatus.PREEMPTED:
            return ActionStatus.PREEMPTED
        if rti_status == ActionStatus.DEGRADED:
            return ActionStatus.DEGRADED

        if not intent.reversible:
            self._validate_reversibility(intent)

        if not self._validate_layer_access(intent.target_layer, actor_layer):
            return ActionStatus.BLOCKED

        if intent.operation in ["write", "create"]:
            self._validate_hygiene(intent)

        precedent_status = self._check_precedent(intent)
        if precedent_status == ActionStatus.DEGRADED:
            return ActionStatus.DEGRADED

        return ActionStatus.PERMITTED

    def _verify_l0_seal(self, intent: ActionIntent) -> bool:
        """
        RFC-20260217-008: Verify cryptographic seal for L0 modifications.
        For now, this ensures that the previous state matches the last recorded hash in the audit chain.
        """
        # If audit DB doesn't exist, we assume seal is broken or not initialized
        if not os.path.exists(self.audit_db_path):
            # For initialization phase, we might allow if it's the first time,
            # but strictly speaking this should be false.
            # However, to avoid deadlock during bootstrap, we check if target exists.
            if not os.path.exists(intent.target_path):
                return True  # Initial creation allowed
            return False

        current_hash = self._compute_target_checksum(intent.target_path)

        # If file doesn't exist (creation), seal is valid (genesis)
        if current_hash == "none":
            return True

        try:
            with sqlite3.connect(self.audit_db_path) as conn:
                # Get last recorded hash for this target
                cursor = conn.execute(
                    """
                    SELECT after_hash
                    FROM audit_chain
                    WHERE target_path = ?
                    ORDER BY timestamp DESC
                    LIMIT 1
                    """,
                    (intent.target_path,),
                )
                row = cursor.fetchone()

                if not row:
                    print(f"[Governor] 🛑 L0 Unaudited File Detected: {intent.target_path}")
                    return False

                recorded_hash = row[0]
                if current_hash != recorded_hash:
                    print(
                        f"[Governor] 🛑 L0 Seal Mismatch! Disk: {current_hash[:8]}... != Chain: {recorded_hash[:8]}..."
                    )
                    return False

                return self._check_matrix_lineage(intent.target_path)
        except sqlite3.Error as e:
            print(f"[Governor] Audit DB Error during seal check: {e}")
            return False

    def _check_matrix_lineage(self, target_path: str) -> bool:
        """
        Verify that the target file is recognized by the Matrix SSOT.
        Files not in Matrix (but in L0) are considered ORPHANS and should not be sealed.
        """
        matrix_data = self._load_matrix_data()
        nodes = matrix_data.get("nodes", [])

        for node in nodes:
            if node.get("pillar") == 0:
                node_id = str(node.get("id", ""))
                if target_path.startswith(node_id):
                    return True

        if (
            target_path.startswith("02-heaven")
            or target_path.startswith("00-origin")
            or "neural-pulsar-daemon.py" in target_path
        ):
            return True

        print(f"[Governor] 🛑 L0 Lineage Check Failed: {target_path} not found in Matrix SSOT.")
        return False

    def _validate_reversibility(self, intent: ActionIntent):

        l0_rule = self._load_rule_map().get("l0-sealed", {})
        l0_pattern = l0_rule.get("path_pattern")
        if l0_pattern and re.match(str(l0_pattern), intent.target_path) and intent.priority > 0:
            raise GovernanceViolation(
                f"Irreversible action on sealed L0 path '{intent.target_path}' requires INT0.",
                "rule-l0-int0-required",
            )

        destructive_ops = {
            "delete",
            "remove",
            "drop",
            "overwrite",
            "rename",
            "move",
        }
        if intent.operation.lower() in destructive_ops and intent.priority > 1:
            raise GovernanceViolation(
                f"Irreversible action '{intent.operation}' on '{intent.target_path}' blocked for low priority (priority={intent.priority}, requires <=1).",
                "rule-reversibility-protection",
            )

        backup_id = self._create_backup(intent)

        if backup_id:
            print(f"[Governor] ✅ Backup created: {backup_id}")
            print(f"[Governor] Irreversible action PERMITTED for high priority: {intent.id}")
        else:
            raise GovernanceViolation(
                f"Failed to create backup for irreversible action '{intent.operation}' on '{intent.target_path}'.",
                "rule-backup-creation-failed",
            )

    def _validate_layer_access(self, target_layer: int, actor_layer: int) -> bool:
        # L0 actors have unrestricted access (superuser)
        if actor_layer == 0:
            return True
        # An actor can access target layers that are not more than 1 step below their own
        # (actor_layer - 1 <= target_layer ensures cross-layer protection)
        return target_layer >= actor_layer - 1

    def _validate_hygiene(self, intent: ActionIntent):
        # 2.1 Naming: kebab-case
        filename = os.path.basename(intent.target_path)
        if filename and not filename.startswith(".") and not filename.startswith("@"):
            # Allow UPPER_CASE for core system files at root
            is_root_system_file = (
                "/" not in intent.target_path
                and filename.endswith(".md")
                and filename.replace(".md", "").isupper()
            )
            if not is_root_system_file and not re.match(r"^[a-z0-9-]+(\.[a-z0-9]+)?$", filename):
                raise GovernanceViolation(
                    f"Naming violation: '{filename}' must be kebab-case (lowercase and hyphens).",
                    "rule-naming-convention",
                )

        # 2.2 Location: Pillar Alignment
        path_parts = intent.target_path.split("/")
        if len(path_parts) > 1:
            # Prohibit redundant index files
            if filename.lower() in ["agents.md", "index.md", "readme.md"]:
                if len(path_parts) > 2:
                    raise GovernanceViolation(
                        f"Redundant index file: '{intent.target_path}' is prohibited in deep directories.",
                        "rule-no-redundant-index",
                    )

    def _validate_frontmatter(self, content: str, path: str):
        if not path.endswith(".md"):
            return
        if not content.startswith("---"):
            raise GovernanceViolation(
                f"Metadata violation: '{path}' is missing YAML frontmatter.",
                "rule-metadata-required",
            )

        required_fields = ["Status:", "Version:", "Owner:", "Created:", "Layer:", "Type:"]
        for req_field in required_fields:
            if req_field not in content:
                raise GovernanceViolation(
                    f"Metadata violation: '{path}' is missing required field '{req_field}'.",
                    "rule-metadata-incomplete",
                )

    def _trace_axiom(self, intent: ActionIntent) -> bool:
        # 🎯 P0-Audit: Add bootstrap bypass for root config files to prevent deadlock
        bootstrap_targets = [
            "neural-pulsar-daemon.py",
            "CONFIGURATION.md",
            "meta-rules.yaml",
            "event_log.db",  # Explicitly allow event log sync during bootstrap/heavy load
        ]
        if any(t in intent.target_path for t in bootstrap_targets):
            return True

        matrix_data = self._load_matrix_data()
        target_nodes = map_target_nodes(intent.target_path, matrix_data)
        if not target_nodes:
            return True  # Unknown paths have no lineage restriction (open-world default)

        node_map = {
            str(node.get("id", "")): node for node in matrix_data.get("nodes", []) if node.get("id")
        }
        adjacency = {node_id: set() for node_id in node_map}
        for relation in matrix_data.get("relations", []):
            source = relation.get("source")
            target = relation.get("target")
            if source in adjacency and target in adjacency:
                adjacency[source].add(target)
                adjacency[target].add(source)

        origin_nodes = set()
        for node_id, node in node_map.items():
            pillar = node.get("pillar")
            name = str(node.get("name", "")).lower()
            if (
                pillar == 0
                or node_id.startswith("00-")
                or "origin" in node_id.lower()
                or "origin" in name
            ):
                origin_nodes.add(node_id)

        if origin_nodes:
            for target_id in target_nodes:
                if has_graph_path(target_id, origin_nodes, adjacency):
                    return True

        for target_id in target_nodes:
            node = node_map.get(target_id, {})
            status = str(node.get("status", "")).upper()
            degree = len(adjacency.get(target_id, set()))
            if status == "ACTIVE" and degree >= 1:
                return True
        return False

    def _audit_rti(self, intent: ActionIntent, actor_layer: int) -> dict[str, Any]:
        rules = self._load_rule_map()

        level_pattern = (
            rules.get("rule-i-priority", {}).get("condition", {}).get("pattern", r"^INT[0-3]$")
        )

        queue_levels = self._pending_interrupt_levels()
        for level in queue_levels:
            token = f"INT{level}"
            if not re.match(str(level_pattern), token):
                return {
                    "status": ActionStatus.BLOCKED,
                    "reason": f"Invalid interrupt level token '{token}' violates Rule-I.",
                }

        if self.interrupt_manager:
            # Ensure we call the method on an instance
            preemption = self.interrupt_manager.check_for_preemption(3)
            if preemption:
                level = int(preemption.get("level", 3))
                if level <= 1:
                    return {
                        "status": ActionStatus.PREEMPTED,
                        "reason": f"Rule-I preemption by INT{level} from {preemption.get('source', 'unknown')}",
                    }
                if level == 2:
                    return {
                        "status": ActionStatus.DEGRADED,
                        "reason": "Rule-I detected INT2, entering degraded mode",
                    }

        # --- Rule-S: ECU Spend Circuit Breaker ---
        rule_s = rules.get("Rule-S", {})
        raw_rule_s_threshold = rule_s.get("threshold", 0.90)
        try:
            spend_threshold = float(raw_rule_s_threshold)
        except (TypeError, ValueError):
            spend_threshold = 0.90

        sprint_id = os.environ.get("SHAREDBRAIN_SPRINT_ID", "sprint-0")
        spend_ratio = self._compute_spend_ratio(sprint_id)
        if spend_ratio >= spend_threshold:
            self._inject_circuit_breaker_int1()
            soft_mode = os.environ.get("SHAREDBRAIN_SOFT_MODE", "0") == "1"
            if soft_mode:
                return {
                    "status": ActionStatus.PERMITTED,
                    "reason": f"Rule-S: SOFT_MODE — ECU spend ratio {spend_ratio:.2%} >= {spend_threshold:.0%} threshold (logged, not blocked)",
                }
            return {
                "status": ActionStatus.BLOCKED,
                "reason": f"Rule-S: ECU spend ratio {spend_ratio:.2%} >= {spend_threshold:.0%} threshold",
            }

        threshold = rules.get("rule-r-context", {}).get("condition", {}).get("threshold", 0.90)
        try:
            threshold = float(threshold)
        except (TypeError, ValueError):
            threshold = 0.90

        current_load = self._estimate_context_load()
        if current_load >= 0.95:
            if self.health_manager:
                self.health_manager.handle_emergency()
            return {
                "status": ActionStatus.BLOCKED,
                "reason": f"Rule-R critical load ({current_load:.2f})",
            }
        if current_load >= threshold:
            return {
                "status": ActionStatus.DEGRADED,
                "reason": f"Rule-R threshold exceeded ({current_load:.2f} >= {threshold:.2f})",
            }

        delay_limit = float(getattr(intent, "timeout_seconds", 60.0) or 60.0)
        requested_at = getattr(intent, "requested_at", None)
        if isinstance(requested_at, (int, float)):
            delay = time.time() - float(requested_at)
            if delay > delay_limit:
                return {
                    "status": ActionStatus.DEGRADED,
                    "reason": f"Rule-T delay exceeded ({delay:.1f}s > {delay_limit:.1f}s)",
                }

        return {"status": ActionStatus.PERMITTED, "reason": "Rule-R/T/I passed"}

    def _check_precedent(self, intent: ActionIntent) -> ActionStatus:
        recent = self._read_recent_precedents(intent)
        if not recent:
            return ActionStatus.PERMITTED

        risky_statuses = {"blocked", "rejected", "error", "failed", "degraded"}
        risky = [item for item in recent if str(item.get("status", "")).lower() in risky_statuses]
        ratio = len(risky) / len(recent)

        if len(risky) >= 3 and ratio >= 0.5:
            print(
                f"[Governor] ⚠️ Precedent risk: {len(risky)}/{len(recent)} recent similar actions were unstable"
            )
            return ActionStatus.DEGRADED
        return ActionStatus.PERMITTED

    def _read_recent_precedents(self, intent: ActionIntent) -> list[dict[str, Any]]:
        records: list[dict[str, Any]] = []

        target_prefix = intent.target_path.split("/", 1)[0]
        op = intent.operation

        # Escape LIKE special characters to prevent wildcard injection
        escaped_prefix = target_prefix.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")

        if os.path.exists(self.audit_db_path):
            try:
                with sqlite3.connect(self.audit_db_path) as conn:
                    cursor = conn.execute(
                        """
                        SELECT timestamp, status, reason
                        FROM audit_chain
                        WHERE intent = ? AND target_path LIKE ? ESCAPE '\\'
                        ORDER BY timestamp DESC
                        LIMIT 30
                        """,
                        (op, f"{escaped_prefix}%"),
                    )
                    for ts, status, reason in cursor.fetchall():
                        records.append({"timestamp": ts, "status": status, "reason": reason})
            except sqlite3.Error:
                pass

        if os.path.exists(self.event_db_path):
            try:
                with sqlite3.connect(self.event_db_path) as conn:
                    cursor = conn.execute(
                        "SELECT timestamp, type, payload, status FROM events ORDER BY timestamp DESC LIMIT 80"
                    )
                    for ts, event_type, payload_raw, status in cursor.fetchall():
                        payload = {}
                        try:
                            payload = json.loads(payload_raw) if payload_raw else {}
                        except json.JSONDecodeError:
                            payload = {}

                        payload_path = str(payload.get("target_path", ""))
                        payload_op = str(payload.get("operation", event_type or ""))
                        if payload_op == op and payload_path.startswith(target_prefix):
                            records.append(
                                {
                                    "timestamp": ts,
                                    "status": status,
                                    "reason": payload.get("reason", ""),
                                }
                            )
            except sqlite3.Error:
                pass

        records.sort(key=lambda item: float(item.get("timestamp") or 0), reverse=True)
        return records[:30]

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

        mapping: dict[str, dict[str, Any]] = {}
        for rule in raw.get("rules", []):
            rule_id = str(rule.get("id", "")).strip()
            if rule_id:
                mapping[rule_id] = rule
        return mapping

