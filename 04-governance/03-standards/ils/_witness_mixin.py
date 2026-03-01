"""
Unified Immune & Law System (ILS) — Witness Mixin (Audit & Event Sourcing)

Provides the WITNESS pillar for ImmuneLawSystem: event logging, audit trail
retrieval, event replay, snapshot capture, and physical rollback (S3).

Authority: 04-governance/03-standards/usgs-specification.md
Layer: L2 (Governance)
Split-from: ils_engine.py — WITNESS PILLAR section (lines 635-780) and
            helper methods capture_snapshot / rollback / get_capability_evidence
            (lines 914-1043)
"""

import json
import logging
import os
import time
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any

from .ils_types import (
    AuditEntry,
    ClassificationLevel,
    Event,
    EventType,
)

logger = logging.getLogger(__name__)


class WitnessMixin:
    """
    WITNESS Pillar — Event Sourcing & Audit.

    Mixin for ImmuneLawSystem.  Provides ``log_event``, ``audit_trail``,
    ``source_event``, ``replay_events``, ``_log_event``, ``capture_snapshot``,
    ``rollback``, and ``get_capability_evidence``.

    Relies on the following instance attributes being initialised by
    ImmuneLawSystem.__init__:
      - ``self._event_cache``      (list[Event])
      - ``self.event_logger``      (EventLoggerPlugin)
      - ``self._root_dir``         (Path)
      - ``self._snapshot_dir``     (Path)
      - ``self._evidence_dir``     (Path)
    """

    # ========================================================================
    # WITNESS PILLAR: Event Sourcing & Audit
    # ========================================================================

    def log_event(
        self,
        event_type: EventType,
        actor: str,
        action: str,
        target: str,
        result: str,
        payload: dict[str, Any] | None = None,
        classification: ClassificationLevel = ClassificationLevel.INTERNAL,
    ) -> str:
        """
        Log an event to the unified event log and broadcast to Context Bus.
        """
        event = Event(
            id=str(uuid.uuid4()),
            type=event_type,
            timestamp=time.time(),
            actor=actor,
            action=action,
            target=target,
            result=result,
            payload=payload or {},
            classification=classification,
        )

        event_id = self.event_logger.append_event(event)  # type: ignore[attr-defined]
        self._event_cache.append(event)  # type: ignore[attr-defined]

        # S3 Real-time Broadcast: Emit to Context Bus
        self._emit_to_bus(event)

        return event_id

    def _emit_to_bus(self, event: Event) -> None:
        """
        Non-blocking emission to Context Bus (Port 8001).
        """
        import socket

        try:
            msg = {
                "event_id": event.id,
                "type": (
                    event.type.value
                    if hasattr(event.type, "value")
                    else str(event.type)
                ),
                "source": event.actor,
                "target": event.target,
                "payload": event.payload,
            }
            # Use short timeout to avoid blocking main execution
            with socket.create_connection(("localhost", 8001), timeout=0.05) as sock:
                sock.sendall(json.dumps(msg).encode() + b"\n")
        except Exception:
            # Silent fail if bus is offline to preserve system stability
            pass

    def audit_trail(
        self,
        actor: str | None = None,
        action: str | None = None,
        start_time: float | None = None,
        end_time: float | None = None,
        limit: int = 100,
    ) -> list[AuditEntry]:
        """
        Retrieve audit trail entries.
        """
        entries = []

        for event in self._event_cache:  # type: ignore[attr-defined]
            if actor and event.actor != actor:
                continue
            if action and event.action != action:
                continue
            if start_time and event.timestamp < start_time:
                continue
            if end_time and event.timestamp > end_time:
                continue

            entries.append(
                AuditEntry(
                    event_id=event.id,
                    timestamp=event.timestamp,
                    actor=event.actor,
                    action=event.action,
                    result=event.result,
                )
            )

        return entries[:limit]

    def source_event(self, event_id: str) -> Event | None:
        """
        Retrieve a specific event by ID.
        """
        for event in self._event_cache:  # type: ignore[attr-defined]
            if event.id == event_id:
                return event
        return None

    def replay_events(
        self,
        from_time: float,
        to_time: float,
        filters: dict[str, Any] | None = None,
    ) -> list[Event]:
        """
        Replay events from a time range.
        """
        result = []

        for event in self._event_cache:  # type: ignore[attr-defined]
            if from_time <= event.timestamp <= to_time:
                if filters:
                    if filters.get("type") and event.type != filters["type"]:
                        continue
                    if filters.get("actor") and event.actor != filters["actor"]:
                        continue
                    if filters.get("result") and event.result != filters["result"]:
                        continue

                result.append(event)

        return result

    def _log_event(
        self,
        event_type: EventType,
        actor: str,
        action: str,
        target: str,
        result: str,
        payload: dict[str, Any] | None = None,
    ) -> str:
        """Internal helper to log events."""
        return self.log_event(event_type, actor, action, target, result, payload)

    # ========================================================================
    # S3 SNAPSHOT & ROLLBACK
    # ========================================================================

    def capture_snapshot(self, target_path: str) -> dict[str, Any]:
        """
        S3: Capture a ghost snapshot of a target file before modification.
        Used for real-time reversibility.
        """
        path_obj = Path(target_path)
        if not path_obj.is_absolute():
            path_obj = self._root_dir / path_obj  # type: ignore[attr-defined]

        if not path_obj.exists():
            return {"type": "delete", "target": str(path_obj)}

        import hashlib
        import shutil

        # Generate unique snapshot name
        root_dir: Path = self._root_dir  # type: ignore[attr-defined]
        rel_path = (
            str(path_obj.relative_to(root_dir))
            if path_obj.is_relative_to(root_dir)
            else str(path_obj)
        )
        path_hash = hashlib.sha256(rel_path.encode()).hexdigest()[:12]
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_name = f"{timestamp}_{path_hash}.bak"
        snapshot_dir: Path = self._snapshot_dir  # type: ignore[attr-defined]
        backup_path = snapshot_dir / backup_name

        try:
            shutil.copy2(path_obj, backup_path)
            return {
                "type": "restore",
                "target": str(path_obj),
                "backup": str(backup_path),
                "original_hash": hashlib.sha256(path_obj.read_bytes()).hexdigest()[
                    :12
                ],
            }
        except Exception as e:
            return {"type": "error", "reason": str(e)}

    def rollback(self, event_id: str) -> bool:
        """
        S3: Perform a physical rollback of an operation by its event ID.
        """
        event = self.source_event(event_id)
        if not event:
            # Fallback: Search in backend directly if cache is cold
            try:
                events = self.event_logger.retrieve_events(limit=1000)  # type: ignore[attr-defined]
                event = next((e for e in events if e.id == event_id), None)
            except Exception:
                pass

        if not event:
            print(f"ERROR: Event {event_id} not found for rollback.")
            return False

        revert_info = event.payload.get("revert_info")
        if not revert_info:
            print(f"ERROR: No S3 revert metadata found in event {event_id}.")
            return False

        rev_type = revert_info.get("type")
        target = revert_info.get("target")

        try:
            if rev_type == "restore":
                backup = revert_info.get("backup")
                if backup and os.path.exists(backup):
                    os.makedirs(os.path.dirname(target), exist_ok=True)
                    # Use direct write to avoid shutil complexity in trapped state
                    with open(backup, "rb") as f_in:
                        backup_content = f_in.read()
                    with open(target, "wb") as f_out:
                        f_out.write(backup_content)

                    # Verify restoration
                    with open(target, "rb") as f_verify:
                        if f_verify.read() == backup_content:
                            result_msg = (
                                f"Restored {target} from {backup} (Verified)"
                            )
                        else:
                            return False
                else:
                    return False

            elif rev_type == "delete":
                if os.path.exists(target):
                    if os.path.isdir(target):
                        import shutil

                        shutil.rmtree(target)
                    else:
                        os.remove(target)
                    result_msg = f"Deleted {target} (reverting creation)"
                else:
                    result_msg = f"Target {target} already gone (idempotent)"
            else:
                return False

            # Log Rollback Success
            self.log_event(
                event_type=EventType.S3_ROLLBACK,
                actor="@System-S3",
                action="rollback",
                target=target,
                result="success",
                payload={"original_event_id": event_id, "detail": result_msg},
            )
            print(f"✅ S3 ROLLBACK SUCCESS: {result_msg}")
            return True

        except Exception as e:
            print(f"❌ S3 ROLLBACK FAILED: {e}")
            return False

    # ========================================================================
    # S5 PRECEDENT
    # ========================================================================

    def _check_precedent(self, context: dict[str, Any]) -> bool:
        """S5: Precedent validation.
        Scans 07-memory/07-memrl for past violation patterns.
        """
        operation = context.get("operation", "read")
        context.get("target_path", "")
        root_dir: Path = self._root_dir  # type: ignore[attr-defined]
        learnings_dir = root_dir / "07-memory/07-memrl"

        if not learnings_dir.exists():
            return True

        # Common violation patterns
        patterns = {
            "delete": ["deletion", "removal", "purge", "rm"],
            "write": ["overwrite", "unauthorized-modification", "layer-flow"],
            "execute": ["unauthorized-execution", "script-injection"],
        }

        relevant_patterns = patterns.get(operation, [])
        found_precedent = False
        warnings = context.get("warnings", [])

        try:
            for file in learnings_dir.glob("*.md"):
                content = file.read_text(encoding="utf-8").lower()
                for pattern in relevant_patterns:
                    if pattern in file.name.lower() or f"tags: {pattern}" in content:
                        warnings.append(
                            f"PRECEDENT_WARNING: Past violation involving "
                            f"'{pattern}' found in {file.name}"
                        )
                        found_precedent = True
                        break
        except Exception:
            pass

        if found_precedent:
            context["warnings"] = warnings

        return True  # Warning only for now

    # ========================================================================
    # S2 EVIDENCE
    # ========================================================================

    def get_capability_evidence(self, capability_id: str) -> dict[str, Any] | None:
        """
        S2: Retrieve the latest verifiable evidence bundle for a capability.
        """
        evidence_dir: Path = self._evidence_dir  # type: ignore[attr-defined]
        evidence_file = evidence_dir / f"evidence-{capability_id}.json"
        if not evidence_file.exists():
            return None

        try:
            with open(evidence_file, encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load evidence for {capability_id}: {e}")
            return None
