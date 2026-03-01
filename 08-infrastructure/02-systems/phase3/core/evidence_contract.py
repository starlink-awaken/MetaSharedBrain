from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from event_bus.core.constants import (
    EVIDENCE_TYPES,
    GATE_DEFINITIONS,
    EvidenceTypeDefinition,
    GateDefinition,
    GateLevel,
)

_REQUIRED_FIELDS: tuple[str, ...] = (
    "source",
    "owner",
    "ttl_seconds",
    "quality_threshold",
    "collection_method",
    "refresh_policy",
)
_VALID_SOURCES: frozenset[str] = frozenset({"auto", "agent", "manual"})
_VALID_REFRESH_POLICIES: frozenset[str] = frozenset({"on_demand", "periodic", "event_triggered"})


@dataclass(frozen=True)
class Evidence:
    source: str
    owner: str
    ttl_seconds: int
    quality_threshold: float
    collection_method: str
    refresh_policy: str
    collected_at: datetime
    value: float


@dataclass(frozen=True)
class EvidenceValidationResult:
    valid: bool
    errors: tuple[str, ...]
    evidence: Evidence | None


class EvidenceContract:
    @classmethod
    def validate(cls, evidence_dict: dict) -> EvidenceValidationResult:
        errors: list[str] = []
        if not isinstance(evidence_dict, dict):
            return EvidenceValidationResult(
                valid=False,
                errors=("Evidence must be a dict.",),
                evidence=None,
            )

        for field_name in _REQUIRED_FIELDS:
            if field_name not in evidence_dict:
                errors.append(f"Missing required field '{field_name}'.")

        if "collected_at" not in evidence_dict:
            errors.append("Missing required runtime field 'collected_at'.")
        if "value" not in evidence_dict:
            errors.append("Missing required runtime field 'value'.")

        if errors:
            return EvidenceValidationResult(valid=False, errors=tuple(errors), evidence=None)

        source = evidence_dict["source"]
        owner = evidence_dict["owner"]
        ttl_seconds = evidence_dict["ttl_seconds"]
        quality_threshold = evidence_dict["quality_threshold"]
        collection_method = evidence_dict["collection_method"]
        refresh_policy = evidence_dict["refresh_policy"]
        collected_at = evidence_dict["collected_at"]
        value = evidence_dict["value"]

        if not isinstance(source, str) or source not in _VALID_SOURCES:
            errors.append(f"Invalid source '{source}'. Expected one of: {sorted(_VALID_SOURCES)}.")
        if not isinstance(owner, str) or owner.strip() == "":
            errors.append("Invalid owner. Expected non-empty string.")
        if not isinstance(ttl_seconds, int) or ttl_seconds < 1:
            errors.append(f"Invalid ttl_seconds '{ttl_seconds}'. Expected integer >= 1.")
        if not isinstance(quality_threshold, (int, float)):
            errors.append("Invalid quality_threshold. Expected number in [0.0, 1.0].")
        else:
            quality_threshold = float(quality_threshold)
            if quality_threshold < 0.0 or quality_threshold > 1.0:
                errors.append(
                    "Invalid quality_threshold "
                    f"'{quality_threshold}'. Expected number in [0.0, 1.0]."
                )
        if not isinstance(collection_method, str) or collection_method.strip() == "":
            errors.append("Invalid collection_method. Expected non-empty string.")
        if not isinstance(refresh_policy, str) or refresh_policy not in _VALID_REFRESH_POLICIES:
            errors.append(
                "Invalid refresh_policy "
                f"'{refresh_policy}'. Expected one of: {sorted(_VALID_REFRESH_POLICIES)}."
            )
        if not isinstance(collected_at, datetime):
            errors.append("Invalid collected_at. Expected datetime instance.")
        if not isinstance(value, (int, float)):
            errors.append("Invalid value. Expected number in [0.0, 1.0].")
        else:
            value = float(value)
            if value < 0.0 or value > 1.0:
                errors.append(f"Invalid value '{value}'. Expected number in [0.0, 1.0].")

        if not cls._matches_known_evidence_type(
            ttl_seconds=ttl_seconds, threshold=quality_threshold
        ):
            errors.append(
                "Evidence ttl_seconds/quality_threshold does not match any known "
                "EVIDENCE_TYPES contract."
            )

        if errors:
            return EvidenceValidationResult(valid=False, errors=tuple(errors), evidence=None)

        evidence = Evidence(
            source=source,
            owner=owner,
            ttl_seconds=ttl_seconds,
            quality_threshold=quality_threshold,
            collection_method=collection_method,
            refresh_policy=refresh_policy,
            collected_at=collected_at,
            value=value,
        )
        return EvidenceValidationResult(valid=True, errors=(), evidence=evidence)

    @staticmethod
    def is_stale(evidence: Evidence, now: datetime | None = None) -> bool:
        current_time = now or datetime.now(tz=evidence.collected_at.tzinfo)
        age_seconds = (current_time - evidence.collected_at).total_seconds()
        return age_seconds > evidence.ttl_seconds

    @staticmethod
    def meets_threshold(evidence: Evidence) -> bool:
        return evidence.value >= evidence.quality_threshold

    @classmethod
    def evaluate(cls, evidence: Evidence, now: datetime | None = None) -> EvidenceValidationResult:
        errors: list[str] = []
        try:
            if cls.is_stale(evidence=evidence, now=now):
                errors.append(
                    "Evidence is stale (fail_gate): age exceeded ttl_seconds "
                    f"{evidence.ttl_seconds}."
                )
            if not cls.meets_threshold(evidence=evidence):
                errors.append(
                    "Evidence quality below threshold (fail_gate): "
                    f"value={evidence.value} < threshold={evidence.quality_threshold}."
                )
        except Exception as exc:
            errors.append(f"Evidence evaluation failed closed: {exc}")

        if errors:
            return EvidenceValidationResult(valid=False, errors=tuple(errors), evidence=evidence)
        return EvidenceValidationResult(valid=True, errors=(), evidence=evidence)

    @classmethod
    def validate_for_gate(
        cls, evidences: list[Evidence], gate_level: str
    ) -> tuple[bool, list[str]]:
        errors: list[str] = []
        try:
            gate_definition = cls._resolve_gate_definition(gate_level=gate_level)
            if not evidences:
                return False, [f"No evidences provided for gate {gate_level} (fail_gate)."]

            expected = list(gate_definition.evidence_required)
            seen_signatures: set[tuple[str, str, str, int, float, str]] = set()
            if len(evidences) != len(expected):
                errors.append(
                    f"Gate {gate_level} expects {len(expected)} evidences, got {len(evidences)}."
                )

            for index, evidence in enumerate(evidences):
                signature = (
                    evidence.source,
                    evidence.owner,
                    evidence.collection_method,
                    evidence.ttl_seconds,
                    evidence.quality_threshold,
                    evidence.refresh_policy,
                )
                if signature in seen_signatures:
                    errors.append(
                        "Duplicate evidence contract detected (fail_gate): "
                        f"source={evidence.source}, owner={evidence.owner}, "
                        f"ttl={evidence.ttl_seconds}, threshold={evidence.quality_threshold}."
                    )
                else:
                    seen_signatures.add(signature)

                result = cls.evaluate(evidence=evidence)
                if not result.valid:
                    errors.extend([f"Evidence[{index}]: {msg}" for msg in result.errors])

                matched_index = cls._match_required_evidence(expected=expected, evidence=evidence)
                if matched_index is None:
                    errors.append(
                        "Evidence does not match any required contract for gate "
                        f"{gate_level}: ttl={evidence.ttl_seconds}, "
                        f"threshold={evidence.quality_threshold}."
                    )
                else:
                    expected.pop(matched_index)

            for missing in expected:
                errors.append(
                    "Missing required evidence contract for gate "
                    f"{gate_level}: ttl={missing.ttl_seconds}, "
                    f"threshold={missing.quality_threshold}."
                )
        except Exception as exc:
            return False, [f"Gate validation failed closed for {gate_level}: {exc}"]

        return len(errors) == 0, errors

    @staticmethod
    def _matches_known_evidence_type(ttl_seconds: int, threshold: float) -> bool:
        for evidence_type in EVIDENCE_TYPES.values():
            if (
                evidence_type.ttl_seconds == ttl_seconds
                and evidence_type.quality_threshold == threshold
            ):
                return True
        return False

    @staticmethod
    def _match_required_evidence(
        expected: list[EvidenceTypeDefinition], evidence: Evidence
    ) -> int | None:
        for index, required in enumerate(expected):
            if (
                required.ttl_seconds == evidence.ttl_seconds
                and required.quality_threshold == evidence.quality_threshold
            ):
                return index
        return None

    @staticmethod
    def _resolve_gate_definition(gate_level: str) -> GateDefinition:
        if not isinstance(gate_level, str) or gate_level.strip() == "":
            raise ValueError("gate_level must be a non-empty string.")

        normalized = gate_level.strip()
        try:
            gate_enum = GateLevel(normalized)
        except ValueError as exc:
            valid_levels = ", ".join(level.value for level in GateLevel)
            raise ValueError(
                f"Unknown gate_level '{gate_level}'. Expected one of: {valid_levels}."
            ) from exc

        gate_definition = GATE_DEFINITIONS.get(gate_enum)
        if gate_definition is None:
            raise ValueError(f"No gate definition found for gate_level '{gate_level}'.")
        return gate_definition


__all__ = ["Evidence", "EvidenceContract", "EvidenceValidationResult"]
