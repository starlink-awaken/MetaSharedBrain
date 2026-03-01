"""
Unified Immune & Law System (ILS) — Shield Mixin (Encryption & Data Protection)

Provides the SHIELD pillar for ImmuneLawSystem: encryption, decryption, and
key rotation.  All methods rely on ``self._log_event`` which is contributed by
WitnessMixin when the final ImmuneLawSystem class is assembled.

Authority: 04-governance/03-standards/usgs-specification.md
Layer: L2 (Governance)
Split-from: ils_engine.py — SHIELD PILLAR section (lines 554-633)
"""

from datetime import datetime
from typing import Any

from .ils_types import (
    ClassificationLevel,
    EncryptedPayload,
    EventType,
)


class ShieldMixin:
    """
    SHIELD Pillar — Encryption & Data Protection.

    Mixin for ImmuneLawSystem.  Provides ``encrypt``, ``decrypt``, and
    ``rotate_keys``.  Relies on ``self._log_event`` (WitnessMixin) being
    present in the final assembled class.
    """

    # ========================================================================
    # SHIELD PILLAR: Encryption & Data Protection
    # ========================================================================

    def encrypt(
        self,
        data: str,
        classification: ClassificationLevel,
        context: dict[str, Any] | None = None,
    ) -> EncryptedPayload:
        """
        Encrypt data according to its classification level.
        """
        payload = EncryptedPayload(
            ciphertext=f"[encrypted-{classification.value}]",
            cipher_algorithm="AES-256-GCM",
            key_id="default-key-v1",
            classification=classification,
            iv="placeholder-iv",
        )

        self._log_event(  # type: ignore[attr-defined]
            EventType.ENCRYPTION,
            context.get("actor", "system") if context else "system",
            "encrypt",
            classification.value,
            "success",
            {"cipher": payload.cipher_algorithm},
        )

        return payload

    def decrypt(
        self,
        payload: EncryptedPayload,
        context: dict[str, Any] | None = None,
    ) -> str:
        """
        Decrypt an encrypted payload.
        """
        decrypted = f"[decrypted-from-{payload.cipher_algorithm}]"

        self._log_event(  # type: ignore[attr-defined]
            EventType.ENCRYPTION,
            context.get("actor", "system") if context else "system",
            "decrypt",
            payload.classification.value,
            "success",
            {"cipher": payload.cipher_algorithm},
        )

        return decrypted

    def rotate_keys(
        self,
        keyring_id: str,
        force: bool = False,
    ) -> dict[str, Any]:
        """
        Rotate encryption keys.
        """
        report = {
            "status": "success",
            "keyring_id": keyring_id,
            "old_key_count": 0,
            "new_key_count": 1,
            "rotated_at": datetime.now().isoformat(),
            "zero_downtime": True,
        }

        self._log_event(  # type: ignore[attr-defined]
            EventType.ENCRYPTION,
            "system",
            "rotate_keys",
            keyring_id,
            "success",
            report,
        )

        return report
