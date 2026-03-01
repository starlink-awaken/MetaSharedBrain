"""G0/G1 evidence quality enforcement layer.

Fail-closed: ANY quality failure -> gate fails.
Checks: freshness (TTL), threshold compliance, completeness.
"""

from __future__ import annotations

__all__ = (
    "QualityCheckResult",
    "QualityReport",
    "QualityGuard",
    "get_quality_guard",
)

import threading
import time
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime, timezone

from event_bus.core.constants import EVIDENCE_TYPES, GateLevel
from event_bus.core.evidence_contract import Evidence, EvidenceContract
from event_bus.gate.evidence_collector import EvidenceBundle
from event_bus.gate.models import GateDefinition, load_gate_definitions


@dataclass(frozen=True, slots=True)
class QualityCheckResult:
    evidence_type: str
    passed: bool
    reason: str
    value: float
    threshold: float
    is_stale: bool
    ttl_remaining_seconds: float
    pass_score: float = 0.0


@dataclass(frozen=True, slots=True)
class QualityReport:
    gate_id: str
    gate_level: GateLevel
    passed: bool
    checks: tuple[QualityCheckResult, ...]
    failed_checks: tuple[QualityCheckResult, ...]
    missing_types: frozenset[str]
    total_evidence: int
    checked_at: float
    summary: str
    overall_pass_score: float = 0.0
    pass_score_threshold: float | None = None


class QualityGuard:
    def __init__(self, contract: EvidenceContract | None = None) -> None:
        self._contract = contract or EvidenceContract()
        self._definitions: dict[GateLevel, GateDefinition] = load_gate_definitions()

    def check_bundle(self, bundle: EvidenceBundle, now: float | None = None) -> QualityReport:
        now_ts = now if now is not None else time.time()
        now_dt = datetime.fromtimestamp(now_ts, tz=timezone.utc)

        definition = self._definitions.get(bundle.gate_level)
        if definition is None:
            return QualityReport(
                gate_id=bundle.gate_id,
                gate_level=bundle.gate_level,
                passed=False,
                checks=(),
                failed_checks=(),
                missing_types=frozenset(),
                total_evidence=len(bundle.evidence_items),
                checked_at=now_ts,
                summary=f"Unsupported gate level: {bundle.gate_level}",
            )

        checks: list[QualityCheckResult] = []
        covered_types: set[str] = set()
        assigned_types = self._assign_bundle_evidence_types(
            evidence_items=bundle.evidence_items,
            definition=definition,
        )

        for evidence, ev_type in zip(bundle.evidence_items, assigned_types, strict=False):
            is_stale = self._contract.is_stale(evidence, now_dt)
            ttl_remaining = evidence.ttl_seconds - (now_ts - evidence.collected_at.timestamp())
            meets = self._contract.meets_threshold(evidence)

            if is_stale:
                passed = False
                reason = f"Evidence stale (TTL expired {-ttl_remaining:.0f}s ago)"
            elif not meets:
                passed = False
                reason = (
                    f"Quality {evidence.value:.3f} below threshold {evidence.quality_threshold:.3f}"
                )
            else:
                passed = True
                reason = "OK"

            checks.append(
                QualityCheckResult(
                    evidence_type=ev_type,
                    passed=passed,
                    pass_score=self._compute_check_pass_score(
                        gate_level=bundle.gate_level,
                        evidence=evidence,
                        passed=passed,
                    ),
                    reason=reason,
                    value=evidence.value,
                    threshold=evidence.quality_threshold,
                    is_stale=is_stale,
                    ttl_remaining_seconds=ttl_remaining,
                )
            )
            if passed:
                covered_types.add(ev_type)

        missing_types = definition.required_evidence_types - covered_types
        failed = tuple(check for check in checks if not check.passed)
        overall_pass_score = self._compute_overall_pass_score(
            checks=checks,
            gate_level=bundle.gate_level,
        )
        pass_score_threshold = definition.pass_score
        score_gate_passed = (
            pass_score_threshold is None or overall_pass_score >= pass_score_threshold
        )
        overall_passed = len(failed) == 0 and len(missing_types) == 0 and score_gate_passed

        return QualityReport(
            gate_id=bundle.gate_id,
            gate_level=bundle.gate_level,
            passed=overall_passed,
            checks=tuple(checks),
            failed_checks=failed,
            missing_types=missing_types,
            total_evidence=len(bundle.evidence_items),
            overall_pass_score=overall_pass_score,
            pass_score_threshold=pass_score_threshold,
            checked_at=now_ts,
            summary=self._build_summary(
                bundle.gate_level,
                checks,
                missing_types,
                overall_passed,
                overall_pass_score,
                pass_score_threshold,
            ),
        )

    def check_freshness(self, evidence: Evidence, now: float | None = None) -> QualityCheckResult:
        now_ts = now if now is not None else time.time()
        now_dt = datetime.fromtimestamp(now_ts, tz=timezone.utc)
        is_stale = self._contract.is_stale(evidence, now_dt)
        ttl_remaining = evidence.ttl_seconds - (now_ts - evidence.collected_at.timestamp())
        ev_type = self._resolve_evidence_type(evidence)
        return QualityCheckResult(
            evidence_type=ev_type,
            passed=not is_stale,
            pass_score=evidence.value,
            reason="OK" if not is_stale else f"Stale by {-ttl_remaining:.0f}s",
            value=evidence.value,
            threshold=evidence.quality_threshold,
            is_stale=is_stale,
            ttl_remaining_seconds=ttl_remaining,
        )

    def check_threshold(self, evidence: Evidence) -> QualityCheckResult:
        meets = self._contract.meets_threshold(evidence)
        ev_type = self._resolve_evidence_type(evidence)
        return QualityCheckResult(
            evidence_type=ev_type,
            passed=meets,
            pass_score=evidence.value,
            reason=(
                "OK"
                if meets
                else (f"Value {evidence.value:.3f} < threshold {evidence.quality_threshold:.3f}")
            ),
            value=evidence.value,
            threshold=evidence.quality_threshold,
            is_stale=False,
            ttl_remaining_seconds=float(evidence.ttl_seconds),
        )

    def check_completeness(
        self,
        bundle: EvidenceBundle,
        definition: GateDefinition,
    ) -> tuple[bool, frozenset[str]]:
        covered = set(
            self._assign_bundle_evidence_types(
                evidence_items=bundle.evidence_items,
                definition=definition,
            )
        )
        missing = definition.required_evidence_types - covered
        return len(missing) == 0, missing

    def _resolve_evidence_type(
        self,
        evidence: Evidence,
        required_types: frozenset[str] | None = None,
    ) -> str:
        candidates = self._candidate_types(evidence)
        if not candidates:
            return "unknown"
        if required_types:
            preferred = [item for item in candidates if item in required_types]
            if preferred:
                return preferred[0]
        return candidates[0]

    @staticmethod
    def _compute_check_pass_score(
        gate_level: GateLevel,
        evidence: Evidence,
        passed: bool,
    ) -> float:
        if gate_level in {GateLevel.G2, GateLevel.G3}:
            return evidence.value
        return 1.0 if passed else 0.0

    @staticmethod
    def _compute_overall_pass_score(
        checks: Sequence[QualityCheckResult],
        gate_level: GateLevel,
    ) -> float:
        if not checks:
            return 0.0
        if gate_level in {GateLevel.G2, GateLevel.G3}:
            return sum(check.pass_score for check in checks) / len(checks)
        passed_count = sum(1 for check in checks if check.passed)
        return passed_count / len(checks)

    @staticmethod
    def _candidate_types(evidence: Evidence) -> list[str]:
        candidates: list[str] = []
        for name, definition in EVIDENCE_TYPES.items():
            if (
                definition.ttl_seconds == evidence.ttl_seconds
                and abs(definition.quality_threshold - evidence.quality_threshold) < 1e-9
            ):
                candidates.append(name)
        return candidates

    def _assign_bundle_evidence_types(
        self,
        evidence_items: Sequence[Evidence],
        definition: GateDefinition,
    ) -> tuple[str, ...]:
        assigned: list[str] = []
        used_required: set[str] = set()

        for evidence in evidence_items:
            candidates = self._candidate_types(evidence)
            if not candidates:
                assigned.append("unknown")
                continue

            required_candidates = [
                item for item in candidates if item in definition.required_evidence_types
            ]
            if required_candidates:
                unresolved = [item for item in required_candidates if item not in used_required]
                chosen = unresolved[0] if unresolved else required_candidates[0]
                used_required.add(chosen)
                assigned.append(chosen)
                continue

            assigned.append(candidates[0])

        return tuple(assigned)

    @staticmethod
    def _build_summary(
        level: GateLevel,
        checks: Sequence[QualityCheckResult],
        missing: frozenset[str],
        passed: bool,
        overall_pass_score: float,
        pass_score_threshold: float | None,
    ) -> str:
        stale_count = sum(1 for check in checks if check.is_stale)
        below_count = sum(1 for check in checks if not check.passed and not check.is_stale)
        status = "PASSED" if passed else "FAILED"
        message = (
            f"{level.name} quality check {status}: "
            f"{sum(1 for check in checks if check.passed)}/{len(checks)} passed, "
            f"{stale_count} stale, {below_count} below threshold, "
            f"{len(missing)} missing types"
        )
        if pass_score_threshold is not None:
            message += (
                f", pass_score={overall_pass_score:.3f} (required>={pass_score_threshold:.3f})"
            )
        return message


_guard: QualityGuard | None = None
_guard_lock = threading.Lock()


def get_quality_guard() -> QualityGuard:
    global _guard
    if _guard is None:
        with _guard_lock:
            if _guard is None:
                _guard = QualityGuard()
    return _guard
