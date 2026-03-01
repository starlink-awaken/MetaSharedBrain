"""
Unified Immune & Law System (ILS) — Engine (ImmuneLawSystem class)

Single entry point for all security, governance, and protection operations.
Enforces the three pillars: LAW (Control), SHIELD (Encryption), WITNESS (Audit).

Authority: 04-governance/03-standards/usgs-specification.md
Layer: L2 (Governance)
Split-from: ils_core.py lines 288-1344
"""

import fnmatch
import json
import logging
import os
import time
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any

import yaml

from ._shield_mixin import ShieldMixin
from ._witness_mixin import WitnessMixin
from .ils_defaults import DefaultAuthorizer, DefaultEventLogger, DefaultHealthChecker
from .ils_plugins import AuthorizerPlugin, EventLoggerPlugin, HealthCheckerPlugin
from .ils_types import (
    ActionIntent,
    AuthorizationError,
    AuthorizationResult,
    DecisionEnum,
    Event,
    EventType,
    GovernanceDecision,
    RiskAssessment,
    RiskLevel,
    ValidationError,
    ValidationResult,
)

logger = logging.getLogger(__name__)

# ============================================================================
# MAIN ILS CLASS
# ============================================================================


class ImmuneLawSystem(ShieldMixin, WitnessMixin):
    """
    Unified Immune & Law System (ILS)

    Single entry point for all security, governance, and protection operations.
    Enforces the three pillars: LAW (Control), SHIELD (Encryption), WITNESS (Audit).

    Initialization parameters allow injection of custom plugins for existing components.
    """

    def __init__(
        self,
        authorizer: AuthorizerPlugin | None = None,
        health_checker: HealthCheckerPlugin | None = None,
        event_logger: EventLoggerPlugin | None = None,
    ):
        """
        Initialize ILS with optional custom plugins.

        If plugins are not provided, ILS will initialize with default implementations
        (wrapping existing components from 08-infrastructure/02-systems/governance/).
        """
        self.authorizer = authorizer or DefaultAuthorizer()
        self.health_checker = health_checker or DefaultHealthChecker()
        self.event_logger = event_logger or DefaultEventLogger()

        # ILS state
        self._root_dir = Path(__file__).resolve().parent.parent.parent.parent
        self.name = "ILS"
        self.version = "1.1"
        self.initialized_at = datetime.now()
        self._policy_store: dict[str, Any] = {}
        self._key_ring: dict[str, Any] = {}
        self._event_cache: list[Event] = []

        # Load S5 Risk Engine
        try:
            from cedar import CedarEngine  # type: ignore[import]

            self.cedar = CedarEngine(
                db_path=str(self._root_dir / "07-memory/02-state/event_log.db")
            )
        except ImportError:
            self.cedar = None

        # Load Layermap (S4 caching)
        self._layermap_path = self._root_dir / ".layermap.yaml"
        self._layermap = self._load_layermap()

        # S3 Snapshot Path
        self._snapshot_dir = self._root_dir / "07-memory/02-state/snapshots"
        self._snapshot_dir.mkdir(parents=True, exist_ok=True)

        # S2 Evidence Path
        self._evidence_dir = self._root_dir / "07-memory/10-evidence"
        self._evidence_dir.mkdir(parents=True, exist_ok=True)

        # Temporary Elevation (Circle Adrenaline)
        self._elevation_path = self._root_dir / "07-memory/02-state/elevations.json"

        # RFC-005: Activate Kernel-level IO Trap
        try:
            from proxy_trap import trap_controller  # type: ignore[import]

            trap_controller.governor = self
            trap_controller.activate()
        except ImportError:
            pass
        except Exception as e:
            print(f"WARNING: ProxyTrap activation failed in ILS: {e}")

        # RFC-011: Initialize Aesthetic Economy components
        self.ledger = None
        self.taste_scanner = None
        try:
            from energy_ledger import EnergyLedger  # type: ignore[import]
            from taste_scanner import TasteScanner  # type: ignore[import]

            self.ledger = EnergyLedger(
                db_path=str(self._root_dir / "07-memory/02-state/energy_ledger.db")
            )
            self.taste_scanner = TasteScanner()
        except ImportError:
            try:
                import sys

                sys.path.append(str(self._root_dir / "08-infrastructure/03-core/Cost"))
                sys.path.append(
                    str(self._root_dir / "08-infrastructure/02-systems/matrix")
                )
                from energy_ledger import EnergyLedger  # type: ignore[import]
                from taste_scanner import TasteScanner  # type: ignore[import]

                self.ledger = EnergyLedger(
                    db_path=str(
                        self._root_dir / "07-memory/02-state/energy_ledger.db"
                    )
                )
                self.taste_scanner = TasteScanner()
            except ImportError as e:
                print(f"WARNING: Aesthetic Economy components not loaded: {e}")

    def _load_elevations(self) -> dict[str, Any]:
        if not self._elevation_path.exists():
            return {}
        try:
            with open(self._elevation_path) as f:
                return json.load(f)
        except Exception:
            return {}

    def _save_elevations(self, data: dict[str, Any]):
        try:
            with open(self._elevation_path, "w") as f:
                json.dump(data, f, indent=2)
        except Exception:
            pass

    def _load_layermap(self) -> dict[str, Any]:
        """Load and parse the layermap configuration."""
        try:
            if self._layermap_path.exists():
                with open(self._layermap_path, encoding="utf-8") as f:
                    return yaml.safe_load(f)
        except Exception as e:
            print(f"ERROR: Failed to load layermap: {e}")
        return {"layer_mapping": {}, "exceptions": {}}

    # ========================================================================
    # LAW PILLAR: Authorization & Governance
    # ========================================================================

    def authorize(
        self,
        actor: str,
        action: str,
        target: str,
        target_layer: int,
        actor_layer: int,
        reversible: bool = True,
        priority: int = 2,
        context: dict[str, Any] | None = None,
    ) -> AuthorizationResult:
        """
        Authorize an action through unified LAW pillar.
        """
        intent = ActionIntent(
            id=str(uuid.uuid4()),
            actor=actor,
            target_path=target,
            operation=action,
            target_layer=target_layer,
            actor_layer=actor_layer,
            reversible=reversible,
            priority=priority,
            context=context or {},
        )

        try:
            # Delegate to authorizer plugin
            permitted, reason, rule_id = self.authorizer.authorize(intent, actor_layer)

            decision = DecisionEnum.PERMIT if permitted else DecisionEnum.DENY
            result = AuthorizationResult(
                decision=decision,
                reason=reason,
                rule_id=rule_id,
                metadata={
                    "actor": actor,
                    "action": action,
                    "target": target,
                    "actor_layer": actor_layer,
                    "target_layer": target_layer,
                },
            )

            # Log authorization event
            self._log_event(
                EventType.AUTHORIZATION,
                actor,
                action,
                target,
                "success" if permitted else "blocked",
                {"decision": decision.value, "rule_id": rule_id},
            )

            if not permitted:
                raise AuthorizationError(f"{reason} (Rule: {rule_id})")

            return result

        except Exception as e:
            self._log_event(
                EventType.AUTHORIZATION,
                actor,
                action,
                target,
                "error",
                {"error": str(e)},
            )
            raise

    def finalize_action(
        self, actor: str, target: str, result: str, content: str | None = None
    ):
        """
        RFC-011: Post-action hook to apply Aesthetic Economy rebates.
        """
        if result == "success" and self.ledger and self.taste_scanner and content:
            # 1. Scan for Taste
            try:
                taste = self.taste_scanner.evaluate_taste(content)
                score = taste.get("taste_score", 0.5)

                # 2. Calculate Rebate (Scale: 0.5 is baseline)
                # Max rebate: 50 EU, Max penalty: 50 EU
                rebate = (score - 0.5) * 100.0

                if rebate > 0:
                    self.ledger.apply_rebate(
                        actor, rebate, f"High Taste Score: {score} on {target}"
                    )
                elif rebate < -5:  # Only charge for significant low taste
                    self.ledger.charge(
                        actor, abs(rebate), f"Low Taste Penalty: {score} on {target}"
                    )

                # 3. Log the aesthetic event
                self._log_event(
                    EventType.GOVERNANCE,
                    actor,
                    "finalize_aesthetic",
                    target,
                    "success",
                    {"taste_score": score, "rebate": rebate},
                )
            except Exception as e:
                print(f"WARNING: Aesthetic Hook failed for {target}: {e}")

    def verify_action(
        self,
        intent: ActionIntent,
        actor_layer: int,
    ) -> GovernanceDecision:
        """
        Verify an action against all applicable governance policies.
        """
        policies_applied = []
        constraints_violated = []

        # Apply all policies from policy store
        for policy_id, policy in self._policy_store.items():
            if self._policy_matches(policy, intent, actor_layer):
                policies_applied.append(policy_id)
                if not self._policy_evaluates_true(policy, intent):
                    constraints_violated.append(policy_id)

        permitted = len(constraints_violated) == 0

        decision = GovernanceDecision(
            permitted=permitted,
            policies_applied=policies_applied,
            constraints_violated=constraints_violated,
            metadata={
                "intent_id": intent.id,
                "actor": intent.actor,
                "action": intent.operation,
            },
        )

        # Log governance check
        self._log_event(
            EventType.GOVERNANCE,
            intent.actor,
            intent.operation,
            intent.target_path,
            "success" if permitted else "failed",
            {
                "policies_applied": policies_applied,
                "constraints_violated": constraints_violated,
            },
        )

        return decision

    def validate(
        self,
        data: Any,
        schema: dict[str, Any],
        direction: str = "inbound",
    ) -> ValidationResult:
        """
        Validate data against a schema before processing.
        """
        errors = []
        warnings = []
        sanitized = data

        if isinstance(data, dict):
            for field_name, field_spec in schema.items():
                if field_name not in data:
                    if field_spec.get("required", False):
                        errors.append(f"Required field missing: {field_name}")
                else:
                    field_value = data[field_name]
                    expected_type = field_spec.get("type")

                    if expected_type and not isinstance(field_value, expected_type):
                        errors.append(
                            f"Type mismatch in field '{field_name}': "
                            f"expected {expected_type.__name__}, "
                            f"got {type(field_value).__name__}"
                        )

                    if "min" in field_spec and field_value < field_spec["min"]:
                        errors.append(
                            f"Field '{field_name}' below minimum: {field_spec['min']}"
                        )
                    if "max" in field_spec and field_value > field_spec["max"]:
                        errors.append(
                            f"Field '{field_name}' above maximum: {field_spec['max']}"
                        )

        valid = len(errors) == 0
        result = ValidationResult(
            valid=valid,
            errors=errors,
            warnings=warnings,
            sanitized_data=sanitized if valid else None,
        )

        self._log_event(
            EventType.VALIDATION,
            "system",
            "validate",
            str(type(data).__name__),
            "success" if valid else "failed",
            {"errors": errors, "direction": direction},
        )

        if not valid:
            raise ValidationError(f"Validation failed: {'; '.join(errors)}")

        return result

    def assess_risk(
        self,
        intent: ActionIntent,
        actor_layer: int,
    ) -> RiskAssessment:
        """
        Assess the risk level of a proposed action using static factors
        plus S5 Precedent Intelligence.
        """
        factors = []
        risk_score = 0.0

        # 1. Static Factor: Layer Traversal
        if intent.target_layer < actor_layer:
            factors.append("unauthorized_layer_traversal")
            risk_score += 0.4

        # 2. Static Factor: Reversibility
        if not intent.reversible:
            factors.append("irreversible_operation")
            risk_score += 0.2

        # 3. Dynamic Factor: S5 Precedent (Cedar)
        cedar_report = None
        if self.cedar:
            cedar_report = self.cedar.assess(
                intent.actor, intent.operation, intent.target_path
            )
            risk_score += cedar_report.get("precedent_score", 0.0)
            if cedar_report.get("precedent_score", 0) > 0:
                factors.append("historical_violations_detected")

            # Inherit warnings
            for w in cedar_report.get("warnings", []):
                factors.append(f"cedar:{w}")

        # 4. System Health Context
        system_health, _health_status = self.health_checker.get_system_health()
        if system_health > 0.8:
            factors.append("degraded_system_health")
            risk_score += 0.2

        risk_score = min(max(risk_score, 0.0), 1.0)

        # Level determination
        if risk_score < 0.3:
            risk_level = RiskLevel.SAFE
        elif risk_score < 0.75:
            risk_level = RiskLevel.RISKY
        else:
            risk_level = RiskLevel.CRITICAL

        remediation = self._get_remediation_for_risk(risk_level, factors)

        assessment = RiskAssessment(
            risk_level=risk_level,
            score=risk_score,
            factors=factors,
            remediation=remediation,
        )

        self._log_event(
            EventType.RISK_ASSESSMENT,
            intent.actor,
            intent.operation,
            intent.target_path,
            risk_level.value,
            {
                "score": risk_score,
                "factors": factors,
                "cedar_raw": cedar_report,
                "remediation": remediation,
            },
        )

        return assessment

    def pre_action_intercept(self, intent: Any, actor_layer: int) -> bool:
        """
        Governor Compatibility Interface.
        Converts generic intent to ILS governance call.
        """
        # Convert intent object to context dict if needed
        context = {
            "actor": getattr(intent, "actor", "unknown"),
            "target_path": getattr(intent, "target_path", ""),
            "target_layer": getattr(intent, "target_layer", 4),
            "actor_layer": actor_layer,
            "priority": getattr(intent, "priority", 2),
            "rfc_id": getattr(intent, "rfc_id", None),
            "task_id": getattr(intent, "task_id", None),
        }

        decision = self.apply_governance(getattr(intent, "operation", "read"), context)
        return decision.permitted

    def apply_governance(
        self,
        action: str,
        context: dict[str, Any],
    ) -> GovernanceDecision:
        """
        Apply all governance rules to an action.
        """
        # S0: Privilege Check
        if context.get("actor") == "@Prime":
            return GovernanceDecision(
                permitted=True,
                policies_applied=["S0_god_mode"],
                constraints_violated=[],
            )

        constraints_violated = []
        context["operation"] = action

        # S1: Axiom Trace
        if not self._trace_axioms(context):
            constraints_violated.append("S1_axiom_violation")

        # S2: R/T/I Audit
        if not self._audit_rti(context):
            constraints_violated.append("S2_rti_violation")

        # S3: Reversibility
        if not self._check_reversibility(context):
            constraints_violated.append("S3_reversibility_violation")

        # S4: Layer Alignment
        if not self._check_layer_alignment(context):
            constraints_violated.append("S4_layer_violation")

        # S5: Precedent (warn only in Phase 1)
        self._check_precedent(context)

        permitted = len(constraints_violated) == 0

        # Log-First Principle
        self._log_event(
            EventType.GOVERNANCE,
            context.get("actor", "unknown"),
            action,
            context.get("target_path", "unknown"),
            "success" if permitted else "failed",
            {"constraints_violated": constraints_violated, "context": context},
        )

        return GovernanceDecision(
            permitted=permitted,
            policies_applied=[
                "S1_axiom_trace",
                "S2_rti_audit",
                "S3_reversibility",
                "S4_layer_alignment",
                "S5_precedent",
            ],
            constraints_violated=constraints_violated,
            metadata=context,
        )

    # ========================================================================
    # HELPER METHODS & INTERNAL LOGIC
    # ========================================================================

    def _policy_matches(
        self,
        policy: dict[str, Any],
        intent: ActionIntent,
        actor_layer: int,
    ) -> bool:
        """Check if a policy applies to this intent."""
        return True

    def _policy_evaluates_true(
        self,
        policy: dict[str, Any],
        intent: ActionIntent,
    ) -> bool:
        """Evaluate if a policy constraint is satisfied."""
        return True

    def _trace_axioms(self, context: dict[str, Any]) -> bool:
        """S1: Axiom Trace validation."""
        has_rfc = "rfc_id" in context or "rfc" in context
        has_task = "task_id" in context or "task" in context

        if not (has_rfc or has_task):
            if context.get("operation") == "read":
                return True
            return False
        return True

    def _audit_rti(self, context: dict[str, Any]) -> bool:
        """S2: R/T/I Audit validation."""
        load, _status = self.health_checker.get_system_health()
        if load > 0.95 and context.get("priority", 2) > 0:
            return False

        if os.environ.get("SHAREDBRAIN_INTERRUPT_INT0") == "1":
            return context.get("priority", 2) == 0

        return True

    def _check_reversibility(self, context: dict[str, Any]) -> bool:
        """S3: Reversibility validation."""
        operation = context.get("operation", "unknown")
        if operation in ["delete", "format", "purge"]:
            # Relax check for Layer 4 (Operational data)
            target_path = context.get("target_path", "")
            if self.get_layer_numeric(target_path) >= 4:
                return True
            return (
                context.get("priority", 2) <= 1 or context.get("actor") == "@Prime"
            )
        return True

    def grant_elevation(
        self, actor: str, layer: str, duration_sec: int = 300
    ) -> tuple[bool, str]:
        """Grant temporary privilege elevation if CCI > 0.95."""
        if self.cedar:
            cci = self.cedar.get_success_rate(actor)
            if cci < 0.95:
                return (
                    False,
                    f"CCI {cci:.2f} insufficient for adrenaline elevation (min 0.95).",
                )

        elevations = self._load_elevations()
        expires_at = time.time() + duration_sec
        elevations[actor] = {"target_layer": layer, "expires_at": expires_at}
        self._save_elevations(elevations)

        self.log_event(
            EventType.GOVERNANCE,
            actor,
            "sudo",
            layer,
            "success",
            {"duration": duration_sec, "expires_at": expires_at},
        )
        return True, f"Elevation to {layer} GRANTED for {duration_sec}s."

    def get_actor_level(self, actor: str) -> int:
        """Resolves numeric level, checking for persistent adrenaline leases."""
        # 1. Base identity checks
        if actor in ["@Prime", "@System-S3", "@ILS-Core"]:
            return -2

        # 2. Check Adrenaline Leases
        elevations = self._load_elevations()
        if actor in elevations:
            lease = elevations[actor]
            if time.time() < lease["expires_at"]:
                target_layer = lease["target_layer"]
                layer_map = {
                    "L-2": -2,
                    "L-1": -1,
                    "L0": 0,
                    "L1": 1,
                    "L2": 2,
                    "L3": 3,
                    "L4": 4,
                }
                return layer_map.get(target_layer, 4)
            else:
                del elevations[actor]
                self._save_elevations(elevations)

        # 3. Environment Fallback
        env_circle = os.environ.get("SHAREDBRAIN_USER_CIRCLE")
        if env_circle:
            try:
                return int(env_circle)
            except ValueError:
                pass

        return 4

    def get_layer_numeric(self, target_path: str) -> int:
        """
        Public SSOT: Resolves a path to its numeric layer level (-2 to 4).
        Priority: Ignored/Readonly -> Layer Mapping -> Default L4.
        """
        layer_str = self._get_path_layer(target_path)
        layer_map = {
            "L-2": -2,
            "L-1": -1,
            "L0": 0,
            "L1": 1,
            "L2": 2,
            "L3": 3,
            "L4": 4,
        }
        return layer_map.get(layer_str, 4)

    def _get_path_layer(self, target_path: str) -> str:
        """Helper to determine the layer of a given path.
        RFC-029: Now implements Suffix Contract with Whitelist Protection.
        """
        try:
            rel_path = str(Path(target_path).relative_to(self._root_dir))
        except ValueError:
            rel_path = target_path

        # 1. Check Exceptions (Hard Ignored)
        ignored = self._layermap.get("exceptions", {}).get("ignored", [])
        for pattern in ignored:
            if fnmatch.fnmatch(rel_path, pattern):
                return "L4"

        # 2. Resolve Base Layer
        mapping = self._layermap.get("layer_mapping", {})
        layers = ["L-2", "L-1", "L0", "L1", "L2", "L3", "L4"]

        resolved_layer = "L4"
        for layer in layers:
            patterns = mapping.get(layer, [])
            for pattern in patterns:
                if fnmatch.fnmatch(rel_path, pattern):
                    resolved_layer = layer
                    break
            if resolved_layer != "L4":
                break

        # 3. RFC-029: Suffix Contract (AMP Physical Ring)
        contracts = self._layermap.get("contract_extensions", [])
        whitelist = self._layermap.get("white_list_layers", [])

        if resolved_layer not in whitelist:
            for ext in contracts:
                if rel_path.endswith(ext):
                    # Auto-ignore by treating as L4
                    return "L4"

        readonly = self._layermap.get("exceptions", {}).get("readonly", [])
        for pattern in readonly:
            if fnmatch.fnmatch(rel_path, pattern):
                return "L4"

        return resolved_layer

    def _check_layer_alignment(self, context: dict[str, Any]) -> bool:
        """S4: Layer Alignment validation.
        Strictly enforces that lower layers cannot write to higher layers.
        Reading is generally permitted for cross-layer observability.
        """
        actor = context.get("actor", "unknown")
        operation = context.get("operation", "read")
        target_path = context.get("target_path", "")

        if actor == "@Prime":
            return True

        # If it's just a read, we allow it for system-wide observability
        if operation == "read":
            return True

        target_layer_str = self._get_path_layer(target_path)
        layer_map = {
            "L-2": -2,
            "L-1": -1,
            "L0": 0,
            "L1": 1,
            "L2": 2,
            "L3": 3,
            "L4": 4,
        }
        target_lv = layer_map.get(target_layer_str, 4)
        actor_lv = context.get("actor_layer", 4)

        if actor_lv > target_lv:
            return False

        return True

    def _get_remediation_for_risk(
        self,
        risk_level: RiskLevel,
        factors: list[str],
    ) -> str:
        """Generate remediation advice based on risk level."""
        if risk_level == RiskLevel.CRITICAL:
            return "Action blocked. Escalate to INT0 for manual review."
        elif risk_level == RiskLevel.RISKY:
            return "Degraded mode: operate with restricted permissions."
        else:
            return "Proceed with standard safeguards."
