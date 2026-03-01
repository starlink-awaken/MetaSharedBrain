"""Phase 3 control-plane canonical constants (SSOT runtime mirror).

This module mirrors `.sisyphus/plans/phase3-control-plane.yaml` as immutable,
import-ready runtime constants. It is foundational for Phase 3 and intentionally
contains only pure data definitions (no I/O, no side effects).
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass
from enum import Enum
from re import Pattern
from types import MappingProxyType
from typing import Final


@dataclass(frozen=True)
class EvidenceTypeDefinition:
    name: str
    quality_threshold: float
    ttl_seconds: int


@dataclass(frozen=True)
class GateCheck:
    evidence_type: str
    operator: str
    threshold: float


@dataclass(frozen=True)
class GateDefinition:
    level: GateLevel
    gate_id: str
    name: str
    timeout_seconds: int
    fail_mode: str
    checks: tuple[GateCheck, ...]
    evidence_required: tuple[EvidenceTypeDefinition, ...]


@dataclass(frozen=True)
class RaciRoleDefinition:
    role_key: str
    title: str
    layer: str
    responsibility: str


@dataclass(frozen=True)
class MetricThreshold:
    metric: str
    operator: str
    threshold: float


@dataclass(frozen=True)
class KPIDefinition:
    kpi_id: str
    name: str
    metrics: tuple[MetricThreshold, ...]


@dataclass(frozen=True)
class WaiverPolicy:
    requires_board_approval: bool
    requires_override_justification: bool
    audit_trail_required: bool
    violation_action: str


class MessageType(Enum):
    TASK_COMPLETED = "TASK_COMPLETED"
    TASK_ASSIGNED = "TASK_ASSIGNED"
    TASK_BLOCKED = "TASK_BLOCKED"
    RFC_SUBMITTED = "RFC_SUBMITTED"
    RFC_REVIEW_REQUEST = "RFC_REVIEW_REQUEST"
    RFC_STATUS = "RFC_STATUS"
    STANDARD_PUBLISHED = "STANDARD_PUBLISHED"
    STATUS_UPDATE = "STATUS_UPDATE"
    HELP_NEEDED = "HELP_NEEDED"
    CHANGE_PROPAGATION = "CHANGE_PROPAGATION"
    SYSTEM_RELOAD = "SYSTEM_RELOAD"
    SESSION_END = "SESSION_END"
    RETRO_COMPLETE = "RETRO_COMPLETE"
    SESSION_START = "SESSION_START"
    INTERRUPT = "INTERRUPT"


class GateLevel(Enum):
    G0 = "G0"
    G1 = "G1"
    G2 = "G2"
    G3 = "G3"
    G4 = "G4"


class EscalationStep(Enum):
    RESPONSIBLE_ROLE_RESOLUTION = "responsible_role_resolution"
    ACCOUNTABLE_ROLE_DECISION = "accountable_role_decision"
    BOARD_VOTE = "board_vote"


REVIEW_REQUEST: Final[MessageType] = MessageType.RFC_REVIEW_REQUEST


ID_PATTERNS: Final[Mapping[str, Pattern[str]]] = MappingProxyType(
    {
        "intent_id": re.compile(r"^INT-[0-9]{8}-[0-9]{3,}$"),
        "task_id": re.compile(r"^TASK-[0-9]{8}-[0-9]{3,}$"),
        "squad_id": re.compile(r"^SQD-[a-f0-9]{6,16}-[0-9]{3,}$"),
        "gate_id": re.compile(r"^G[0-4]-[a-z0-9_]+-[0-9]{3,}$"),
        "event_id": re.compile(r"^EVT-[0-9]{8}-[0-9]{3,}$"),
        "capability_id": re.compile(r"^CAP-(L-2|L-1|L0|L1|L2|L3|L4)-[a-z0-9_]+-[0-9]{3,}$"),
        "kpi_id": re.compile(r"^KPI-(primary|secondary|tertiary)-[a-z0-9_]+$"),
    }
)


CANONICAL_MESSAGE_TYPES: Final[frozenset[MessageType]] = frozenset(MessageType)


EVIDENCE_TYPES: Final[Mapping[str, EvidenceTypeDefinition]] = MappingProxyType(
    {
        "constitutional_alignment": EvidenceTypeDefinition(
            name="constitutional_alignment", quality_threshold=0.80, ttl_seconds=3600
        ),
        "schema_validation": EvidenceTypeDefinition(
            name="schema_validation", quality_threshold=1.00, ttl_seconds=1800
        ),
        "cross_ref_check": EvidenceTypeDefinition(
            name="cross_ref_check", quality_threshold=1.00, ttl_seconds=1800
        ),
        "test_coverage": EvidenceTypeDefinition(
            name="test_coverage", quality_threshold=0.80, ttl_seconds=3600
        ),
        "dependency_check": EvidenceTypeDefinition(
            name="dependency_check", quality_threshold=0.95, ttl_seconds=3600
        ),
        "layer_matrix_coverage": EvidenceTypeDefinition(
            name="layer_matrix_coverage", quality_threshold=1.00, ttl_seconds=3600
        ),
        "integration_check": EvidenceTypeDefinition(
            name="integration_check", quality_threshold=0.95, ttl_seconds=3600
        ),
        "kpi_baseline": EvidenceTypeDefinition(
            name="kpi_baseline", quality_threshold=0.95, ttl_seconds=86400
        ),
        "trend_stability": EvidenceTypeDefinition(
            name="trend_stability", quality_threshold=0.90, ttl_seconds=86400
        ),
    }
)


GATE_DEFINITIONS: Final[Mapping[GateLevel, GateDefinition]] = MappingProxyType(
    {
        GateLevel.G0: GateDefinition(
            level=GateLevel.G0,
            gate_id="G0",
            name="Constitutional Fit",
            timeout_seconds=300,
            fail_mode="closed",
            checks=(
                GateCheck(
                    evidence_type="constitutional_alignment",
                    operator=">=",
                    threshold=0.80,
                ),
            ),
            evidence_required=(EVIDENCE_TYPES["constitutional_alignment"],),
        ),
        GateLevel.G1: GateDefinition(
            level=GateLevel.G1,
            gate_id="G1",
            name="Contract Ready",
            timeout_seconds=300,
            fail_mode="closed",
            checks=(
                GateCheck(evidence_type="schema_validation", operator="==", threshold=1.00),
                GateCheck(evidence_type="cross_ref_check", operator="==", threshold=1.00),
            ),
            evidence_required=(
                EVIDENCE_TYPES["schema_validation"],
                EVIDENCE_TYPES["cross_ref_check"],
            ),
        ),
        GateLevel.G2: GateDefinition(
            level=GateLevel.G2,
            gate_id="G2",
            name="Runtime Ready",
            timeout_seconds=600,
            fail_mode="closed",
            checks=(
                GateCheck(evidence_type="test_coverage", operator=">=", threshold=0.80),
                GateCheck(evidence_type="dependency_check", operator=">=", threshold=0.95),
            ),
            evidence_required=(
                EVIDENCE_TYPES["test_coverage"],
                EVIDENCE_TYPES["dependency_check"],
            ),
        ),
        GateLevel.G3: GateDefinition(
            level=GateLevel.G3,
            gate_id="G3",
            name="Cross-Layer Ready",
            timeout_seconds=600,
            fail_mode="closed",
            checks=(
                GateCheck(evidence_type="layer_matrix_coverage", operator="==", threshold=1.00),
                GateCheck(evidence_type="integration_check", operator=">=", threshold=0.95),
            ),
            evidence_required=(
                EVIDENCE_TYPES["layer_matrix_coverage"],
                EVIDENCE_TYPES["integration_check"],
            ),
        ),
        GateLevel.G4: GateDefinition(
            level=GateLevel.G4,
            gate_id="G4",
            name="KPI Stable",
            timeout_seconds=600,
            fail_mode="closed",
            checks=(
                GateCheck(evidence_type="kpi_baseline", operator=">=", threshold=0.95),
                GateCheck(evidence_type="trend_stability", operator=">=", threshold=0.90),
            ),
            evidence_required=(
                EVIDENCE_TYPES["kpi_baseline"],
                EVIDENCE_TYPES["trend_stability"],
            ),
        ),
    }
)


ESCALATION_MATRIX: Final[tuple[EscalationStep, ...]] = (
    EscalationStep.RESPONSIBLE_ROLE_RESOLUTION,
    EscalationStep.ACCOUNTABLE_ROLE_DECISION,
    EscalationStep.BOARD_VOTE,
)


RACI_ROLES: Final[Mapping[str, RaciRoleDefinition]] = MappingProxyType(
    {
        "prime": RaciRoleDefinition(
            role_key="prime",
            title="@Prime",
            layer="L-2",
            responsibility="constitutional_authority",
        ),
        "governor": RaciRoleDefinition(
            role_key="governor",
            title="In-situ Governor",
            layer="L0",
            responsibility="heaven_enforcement",
        ),
        "board": RaciRoleDefinition(
            role_key="board",
            title="Board of Directors",
            layer="L2",
            responsibility="final_governance_decision",
        ),
        "architect": RaciRoleDefinition(
            role_key="architect",
            title="System Architect",
            layer="L2",
            responsibility="cross_layer_design_integrity",
        ),
        "squad_lead": RaciRoleDefinition(
            role_key="squad_lead",
            title="Dynamic Squad Lead",
            layer="L3",
            responsibility="execution_coordination",
        ),
        "worker": RaciRoleDefinition(
            role_key="worker",
            title="Assigned Worker Agent",
            layer="L3",
            responsibility="evidence_delivery_and_implementation",
        ),
    }
)


KPI_MAPPING: Final[Mapping[str, KPIDefinition]] = MappingProxyType(
    {
        "primary": KPIDefinition(
            kpi_id="KPI-primary-prime_satisfaction",
            name="Prime_Satisfaction",
            metrics=(
                MetricThreshold(metric="task_completion_rate", operator=">=", threshold=0.90),
                MetricThreshold(metric="response_quality_score", operator=">=", threshold=8.0),
            ),
        ),
        "secondary": KPIDefinition(
            kpi_id="KPI-secondary-capability_growth",
            name="Capability_Growth",
            metrics=(
                MetricThreshold(metric="feature_coverage", operator=">=", threshold=0.60),
                MetricThreshold(metric="learning_efficiency", operator=">=", threshold=0.20),
            ),
        ),
        "tertiary": KPIDefinition(
            kpi_id="KPI-tertiary-system_health",
            name="System_Health",
            metrics=(
                MetricThreshold(metric="availability", operator=">=", threshold=0.995),
                MetricThreshold(
                    metric="response_latency_seconds",
                    operator="<=",
                    threshold=2.0,
                ),
                MetricThreshold(metric="error_rate", operator="<=", threshold=0.01),
            ),
        ),
    }
)


WAIVER_POLICY: Final[WaiverPolicy] = WaiverPolicy(
    requires_board_approval=True,
    requires_override_justification=True,
    audit_trail_required=True,
    violation_action="reject_waiver_and_fail_gate",
)


__all__ = [
    "CANONICAL_MESSAGE_TYPES",
    "ESCALATION_MATRIX",
    "EVIDENCE_TYPES",
    "EscalationStep",
    "EvidenceTypeDefinition",
    "GateCheck",
    "GateDefinition",
    "GATE_DEFINITIONS",
    "GateLevel",
    "ID_PATTERNS",
    "KPIDefinition",
    "KPI_MAPPING",
    "MessageType",
    "MetricThreshold",
    "RaciRoleDefinition",
    "RACI_ROLES",
    "REVIEW_REQUEST",
    "WaiverPolicy",
    "WAIVER_POLICY",
]
