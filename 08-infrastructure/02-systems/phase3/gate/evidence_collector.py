from __future__ import annotations

import threading
import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime
from types import MappingProxyType

from event_bus.core.constants import EVIDENCE_TYPES, GateLevel
from event_bus.core.evidence_contract import Evidence, EvidenceContract, EvidenceValidationResult
from event_bus.core.id_validator import IdValidator
from event_bus.gate.models import GateDefinition, load_gate_definitions

__all__ = [
    "CollectionResult",
    "EvidenceBundle",
    "EvidenceCollector",
    "get_evidence_collector",
]


@dataclass(frozen=True, slots=True)
class EvidenceBundle:
    gate_id: str
    gate_level: GateLevel
    intent_id: str
    evidence_items: tuple[Evidence, ...]
    collected_at: float
    collector: str
    metadata: Mapping[str, object]

    def __post_init__(self) -> None:
        if not IdValidator.validate(self.gate_id, "gate_id"):
            raise ValueError(f"Invalid gate_id '{self.gate_id}'.")
        if not IdValidator.validate(self.intent_id, "intent_id"):
            raise ValueError(f"Invalid intent_id '{self.intent_id}'.")
        if not self.evidence_items:
            raise ValueError("evidence_items must not be empty.")
        if not isinstance(self.collector, str) or self.collector.strip() == "":
            raise ValueError("collector must be a non-empty string.")
        if float(self.collected_at) <= 0:
            raise ValueError("collected_at must be a positive timestamp.")
        if not isinstance(self.metadata, Mapping):
            raise ValueError("metadata must be a mapping.")

        if not isinstance(self.metadata, MappingProxyType):
            object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))
        object.__setattr__(self, "collected_at", float(self.collected_at))


@dataclass(frozen=True, slots=True)
class CollectionResult:
    bundle: EvidenceBundle | None
    success: bool
    errors: tuple[str, ...]
    missing_types: frozenset[str]
    collection_duration_seconds: float

    def __post_init__(self) -> None:
        if self.success and self.bundle is None:
            raise ValueError("bundle must be provided when success=True.")
        if not self.success and self.bundle is not None:
            raise ValueError("bundle must be None when success=False.")
        if float(self.collection_duration_seconds) < 0:
            raise ValueError("collection_duration_seconds must be >= 0.")

        object.__setattr__(self, "errors", tuple(self.errors))
        object.__setattr__(self, "missing_types", frozenset(self.missing_types))
        object.__setattr__(
            self,
            "collection_duration_seconds",
            float(self.collection_duration_seconds),
        )


class EvidenceCollector:
    def __init__(self, contract: EvidenceContract | None = None) -> None:
        self._contract = contract or EvidenceContract()
        self._definitions = load_gate_definitions()
        self._lock = threading.Lock()

    def collect_for_gate(
        self,
        gate_id: str,
        gate_level: GateLevel,
        intent_id: str,
        raw_evidence: Sequence[dict[str, object]],
        collector: str = "auto",
        metadata: dict[str, object] | None = None,
    ) -> CollectionResult:
        started_at = time.time()
        errors: list[str] = []

        if not IdValidator.validate(gate_id, "gate_id"):
            errors.append(f"Invalid gate_id '{gate_id}'.")
        if not IdValidator.validate(intent_id, "intent_id"):
            errors.append(f"Invalid intent_id '{intent_id}'.")
        if not isinstance(collector, str) or collector.strip() == "":
            errors.append("collector must be a non-empty string.")
        if not isinstance(raw_evidence, Sequence) or len(raw_evidence) == 0:
            errors.append("raw_evidence must contain at least one item.")

        definition = self._definitions.get(gate_level)
        if definition is None:
            errors.append(f"Unsupported gate level '{gate_level.value}'.")

        if errors:
            return self._failed_result(
                errors=errors,
                missing_types=frozenset(
                    definition.required_evidence_types if definition else frozenset()
                ),
                started_at=started_at,
            )

        assert definition is not None

        required_remaining = set(definition.required_evidence_types)
        validated_items: list[Evidence] = []

        with self._lock:
            for index, raw_item in enumerate(raw_evidence):
                evidence_result = self._validate_raw_item(
                    raw_item=raw_item,
                    gate_definition=definition,
                    required_remaining=required_remaining,
                )
                if evidence_result.valid is False:
                    errors.extend([f"evidence[{index}]: {msg}" for msg in evidence_result.errors])
                    continue
                if evidence_result.evidence is None:
                    errors.append(f"evidence[{index}]: validation returned no evidence.")
                    continue

                validated_items.append(evidence_result.evidence)

                if self._contract.is_stale(evidence_result.evidence):
                    errors.append(f"evidence[{index}]: stale evidence.")
                if not self._contract.meets_threshold(evidence_result.evidence):
                    errors.append(f"evidence[{index}]: below quality threshold.")

        missing_types = frozenset(required_remaining)
        if missing_types:
            errors.append(
                "Missing required evidence types: " + ", ".join(sorted(missing_types)) + "."
            )

        if errors:
            return self._failed_result(
                errors=errors,
                missing_types=missing_types,
                started_at=started_at,
            )

        bundle = EvidenceBundle(
            gate_id=gate_id,
            gate_level=gate_level,
            intent_id=intent_id,
            evidence_items=tuple(validated_items),
            collected_at=time.time(),
            collector=collector,
            metadata=MappingProxyType(dict(metadata or {})),
        )
        return CollectionResult(
            bundle=bundle,
            success=True,
            errors=(),
            missing_types=frozenset(),
            collection_duration_seconds=time.time() - started_at,
        )

    def collect_g0(
        self,
        gate_id: str,
        intent_id: str,
        raw_evidence: Sequence[dict[str, object]],
        collector: str = "auto",
        metadata: dict[str, object] | None = None,
    ) -> CollectionResult:
        return self.collect_for_gate(
            gate_id=gate_id,
            gate_level=GateLevel.G0,
            intent_id=intent_id,
            raw_evidence=raw_evidence,
            collector=collector,
            metadata=metadata,
        )

    def collect_g1(
        self,
        gate_id: str,
        intent_id: str,
        raw_evidence: Sequence[dict[str, object]],
        collector: str = "auto",
        metadata: dict[str, object] | None = None,
    ) -> CollectionResult:
        return self.collect_for_gate(
            gate_id=gate_id,
            gate_level=GateLevel.G1,
            intent_id=intent_id,
            raw_evidence=raw_evidence,
            collector=collector,
            metadata=metadata,
        )

    def collect_g2(
        self,
        gate_id: str,
        intent_id: str,
        raw_evidence: Sequence[dict[str, object]],
        collector: str = "auto",
        metadata: dict[str, object] | None = None,
    ) -> CollectionResult:
        return self.collect_for_gate(
            gate_id=gate_id,
            gate_level=GateLevel.G2,
            intent_id=intent_id,
            raw_evidence=raw_evidence,
            collector=collector,
            metadata=metadata,
        )

    def collect_g3(
        self,
        gate_id: str,
        intent_id: str,
        raw_evidence: Sequence[dict[str, object]],
        collector: str = "auto",
        metadata: dict[str, object] | None = None,
    ) -> CollectionResult:
        return self.collect_for_gate(
            gate_id=gate_id,
            gate_level=GateLevel.G3,
            intent_id=intent_id,
            raw_evidence=raw_evidence,
            collector=collector,
            metadata=metadata,
        )

    def validate_bundle(self, bundle: EvidenceBundle) -> tuple[bool, list[str]]:
        try:
            return self._contract.validate_for_gate(
                evidences=list(bundle.evidence_items),
                gate_level=bundle.gate_level.value,
            )
        except Exception as exc:
            return False, [f"Bundle validation failed closed: {exc}"]

    def _validate_raw_item(
        self,
        raw_item: dict[str, object],
        gate_definition: GateDefinition,
        required_remaining: set[str],
    ) -> EvidenceValidationResult:
        if not isinstance(raw_item, dict):
            return self._contract.validate(raw_item)

        normalized = dict(raw_item)
        provided_type = normalized.pop("evidence_type", None)
        self._normalize_collected_at(normalized)
        validation = self._contract.validate(normalized)
        if not validation.valid or validation.evidence is None:
            return validation

        resolved_type, resolve_error = self._resolve_evidence_type(
            provided_type=provided_type,
            evidence=validation.evidence,
            gate_definition=gate_definition,
            required_remaining=required_remaining,
        )
        if resolve_error is not None:
            return EvidenceValidationResult(valid=False, errors=(resolve_error,), evidence=None)

        if resolved_type in required_remaining:
            required_remaining.remove(resolved_type)
        return validation

    @staticmethod
    def _normalize_collected_at(payload: dict[str, object]) -> None:
        if "collected_at" not in payload and "collected_at_iso" in payload:
            payload["collected_at"] = payload["collected_at_iso"]

        collected_at = payload.get("collected_at")
        if isinstance(collected_at, str):
            try:
                payload["collected_at"] = datetime.fromisoformat(collected_at)
            except ValueError:
                return

    @staticmethod
    def _failed_result(
        *,
        errors: list[str],
        missing_types: frozenset[str],
        started_at: float,
    ) -> CollectionResult:
        return CollectionResult(
            bundle=None,
            success=False,
            errors=tuple(errors),
            missing_types=missing_types,
            collection_duration_seconds=time.time() - started_at,
        )

    @staticmethod
    def _resolve_evidence_type(
        *,
        provided_type: object,
        evidence: Evidence,
        gate_definition: GateDefinition,
        required_remaining: set[str],
    ) -> tuple[str, str | None]:
        if isinstance(provided_type, str) and provided_type.strip() != "":
            if provided_type not in EVIDENCE_TYPES:
                return "", f"Unknown evidence_type '{provided_type}'."
            evidence_definition = EVIDENCE_TYPES[provided_type]
            if (
                evidence_definition.ttl_seconds != evidence.ttl_seconds
                or evidence_definition.quality_threshold != evidence.quality_threshold
            ):
                return (
                    "",
                    "Evidence contract does not match evidence_type "
                    f"'{provided_type}': ttl={evidence.ttl_seconds}, "
                    f"threshold={evidence.quality_threshold}.",
                )
            return provided_type, None

        contract_match = [
            item.name
            for item in EVIDENCE_TYPES.values()
            if item.ttl_seconds == evidence.ttl_seconds
            and item.quality_threshold == evidence.quality_threshold
        ]
        if not contract_match:
            return "", "Cannot resolve evidence type from evidence contract."

        required_matches = sorted(
            set(contract_match).intersection(gate_definition.required_evidence_types)
        )
        if not required_matches:
            return contract_match[0], None

        unresolved_required_matches = [
            item for item in required_matches if item in required_remaining
        ]
        if len(unresolved_required_matches) == 1:
            return unresolved_required_matches[0], None
        if len(unresolved_required_matches) > 1:
            return unresolved_required_matches[0], None

        return required_matches[0], None


_collector: EvidenceCollector | None = None
_collector_lock = threading.Lock()


def get_evidence_collector() -> EvidenceCollector:
    global _collector
    if _collector is not None:
        return _collector
    with _collector_lock:
        if _collector is None:
            _collector = EvidenceCollector()
    return _collector
