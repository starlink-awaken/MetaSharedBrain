from __future__ import annotations

from dataclasses import dataclass

from event_bus.core.constants import ID_PATTERNS, REVIEW_REQUEST, MessageType


class InvalidIdError(ValueError):
    pass


@dataclass(frozen=True)
class ValidationResult:
    id_string: str
    id_type: str
    is_valid: bool
    error_message: str | None = None


class IdValidator:
    _ALIASES: dict[str, str] = {
        "REVIEW_REQUEST": REVIEW_REQUEST.value,
    }
    _CANONICAL_MESSAGE_TYPES: frozenset[str] = frozenset(member.value for member in MessageType)

    @classmethod
    def validate(cls, id_string: str, id_type: str) -> bool:
        try:
            cls.validate_strict(id_string=id_string, id_type=id_type)
        except InvalidIdError:
            return False
        return True

    @classmethod
    def validate_strict(cls, id_string: str, id_type: str) -> str:
        normalized_id_type = cls._normalize_id_type(id_type)
        pattern = ID_PATTERNS.get(normalized_id_type)
        if pattern is None:
            raise InvalidIdError(
                f"Unknown id_type '{id_type}'. Expected one of: {', '.join(sorted(ID_PATTERNS))}."
            )

        if not isinstance(id_string, str) or id_string == "":
            raise InvalidIdError(
                f"Invalid {normalized_id_type} '{id_string}'. Expected pattern: {pattern.pattern}."
            )

        if pattern.fullmatch(id_string) is None:
            raise InvalidIdError(
                f"Invalid {normalized_id_type} '{id_string}'. Expected pattern: {pattern.pattern}."
            )
        return id_string

    @classmethod
    def detect_type(cls, id_string: str) -> str | None:
        if not isinstance(id_string, str) or id_string == "":
            return None

        for id_type, pattern in ID_PATTERNS.items():
            if pattern.fullmatch(id_string) is not None:
                return id_type
        return None

    @classmethod
    def validate_batch(cls, ids: list[tuple[str, str]]) -> list[ValidationResult]:
        results: list[ValidationResult] = []
        for id_string, id_type in ids:
            try:
                cls.validate_strict(id_string=id_string, id_type=id_type)
            except InvalidIdError as exc:
                results.append(
                    ValidationResult(
                        id_string=str(id_string),
                        id_type=str(id_type),
                        is_valid=False,
                        error_message=str(exc),
                    )
                )
                continue

            results.append(
                ValidationResult(
                    id_string=id_string,
                    id_type=id_type,
                    is_valid=True,
                    error_message=None,
                )
            )
        return results

    @classmethod
    def resolve_alias(cls, message_type: str) -> str:
        if not isinstance(message_type, str) or message_type == "":
            return message_type

        canonical = cls._ALIASES.get(message_type, message_type)
        if canonical in cls._CANONICAL_MESSAGE_TYPES:
            return canonical
        return message_type

    @staticmethod
    def _normalize_id_type(id_type: str) -> str:
        if not isinstance(id_type, str):
            return ""
        return id_type.strip()


__all__ = [
    "IdValidator",
    "InvalidIdError",
    "ValidationResult",
]
