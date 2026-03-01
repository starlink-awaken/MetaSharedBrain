"""
Neural Pulsar Daemon — 5D Cognitive Loop (RFC-016)

SENSE → ALIGN → ACT → EVAL → EVOLVE
Runs a 300-second autonomous cycle.  Starts in SOFT_MODE (observe only, no
execution).  FULL_MODE requires explicit @Prime authorization via the
``SHAREDBRAIN_PULSAR_MODE=FULL`` environment variable.

Usage::

    from hive.neural_pulsar import NeuralPulsar
    from pathlib import Path

    pulsar = NeuralPulsar(root_dir=Path("/path/to/SharedBrain"))
    pulsar.start(daemon=True)
    # ... later ...
    pulsar.stop()
"""

from __future__ import annotations

import json
import logging
import os
import sqlite3
import threading
import time
from collections import deque
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

_HEARTBEAT_REL = Path("07-memory") / "05-state" / "pulsar_heartbeat.json"
_PROPOSALS_REL = Path("07-memory") / "06-feedback" / "pulsar-proposals.log"
_RFC_DRAFTS_REL = Path("04-governance") / "01-rfc" / "drafts"
_CHAIN_DB_REL = Path("07-memory") / "04-sqlite" / "omniscient_chain.db"
_EVENT_DB_CANDIDATES = [
    Path("HIVE_CORE.db"),
    Path("07-memory") / "02-state" / "event_log.db",
]


# ---------------------------------------------------------------------------
# NeuralPulsar
# ---------------------------------------------------------------------------


class NeuralPulsar:
    """5-phase autonomous cognitive loop daemon.

    Parameters
    ----------
    root_dir:
        Absolute path to the SharedBrain repository root.
    interval_seconds:
        How long to sleep between cycles (default 300 s).
    """

    SOFT_MODE = "SOFT"
    FULL_MODE = "FULL"

    # How many consecutive cycles a pattern must appear before drafting an RFC
    _RFC_TRIGGER_COUNT = 3

    def __init__(self, root_dir: Path, interval_seconds: int = 300) -> None:
        self.root_dir = Path(root_dir)
        self.interval = interval_seconds
        self.mode: str = os.environ.get("SHAREDBRAIN_PULSAR_MODE", self.SOFT_MODE).upper()
        if self.mode not in (self.SOFT_MODE, self.FULL_MODE):
            logger.warning(
                "[Pulsar] Unknown mode %r — defaulting to SOFT_MODE", self.mode
            )
            self.mode = self.SOFT_MODE

        self._running = False
        self._cycle_count = 0
        self._last_beat: datetime | None = None
        self._thread: threading.Thread | None = None
        self._stop_event = threading.Event()

        # Pattern tracking for the EVOLVE phase.
        # Maps pattern-key → deque of last N cycle indices where it appeared.
        self._pattern_history: dict[str, deque[int]] = {}

        # Ensure required directories exist
        for rel in (_HEARTBEAT_REL.parent, _PROPOSALS_REL.parent, _RFC_DRAFTS_REL):
            (self.root_dir / rel).mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------
    # Phase 1 — SENSE
    # ------------------------------------------------------------------

    def sense(self) -> dict[str, Any]:
        """Collect system signals.

        Returns
        -------
        dict
            Keys: ``governance_violations``, ``memory_pressure``,
            ``event_log_stats``, ``stale_wals``, ``timestamp``.
        """
        signals: dict[str, Any] = {
            "timestamp": time.time(),
            "governance_violations": 0,
            "memory_pressure": 0.0,
            "event_log_stats": {},
            "stale_wals": [],
        }

        # --- governance violations ---
        try:
            audit_db = self.root_dir / "07-memory" / "04-sqlite" / "omniscient_chain.db"
            if not audit_db.exists():
                audit_db = self.root_dir / "l0_audit.db"
            if audit_db.exists():
                with sqlite3.connect(str(audit_db)) as conn:
                    row = conn.execute(
                        "SELECT COUNT(*) FROM violations WHERE resolved=0"
                    ).fetchone()
                    signals["governance_violations"] = int(row[0]) if row else 0
        except Exception:
            pass

        # --- event log stats ---
        for rel in _EVENT_DB_CANDIDATES:
            db_path = self.root_dir / rel
            if db_path.exists():
                try:
                    with sqlite3.connect(str(db_path)) as conn:
                        total = int(
                            conn.execute("SELECT COUNT(*) FROM events").fetchone()[0] or 0
                        )
                        pending = int(
                            conn.execute(
                                "SELECT COUNT(*) FROM events WHERE status IN ('pending','frozen')"
                            ).fetchone()[0]
                            or 0
                        )
                    signals["event_log_stats"] = {
                        "total": total,
                        "pending": pending,
                        "pending_ratio": round(pending / total, 3) if total else 0.0,
                    }
                except Exception:
                    pass
                break

        # --- stale WAL files ---
        wal_dir = self.root_dir / "07-memory" / "04-sqlite"
        if wal_dir.exists():
            for wal in wal_dir.glob("*.db-wal"):
                try:
                    sz = wal.stat().st_size
                    if sz > 0:
                        signals["stale_wals"].append({"file": wal.name, "size_bytes": sz})
                except OSError:
                    pass

        # --- memory pressure (psutil) ---
        try:
            import psutil  # type: ignore[import]

            signals["memory_pressure"] = round(psutil.virtual_memory().percent / 100.0, 3)
        except Exception:
            pass

        return signals

    # ------------------------------------------------------------------
    # Phase 2 — ALIGN
    # ------------------------------------------------------------------

    def align(self, signals: dict[str, Any]) -> list[str]:
        """Identify candidate actions from signals.

        Returns
        -------
        list[str]
            Human-readable proposals, e.g. ``"compact_event_log"``.
        """
        proposals: list[str] = []

        violations = signals.get("governance_violations", 0)
        if violations > 0:
            proposals.append(f"resolve_governance_violations:count={violations}")

        stats = signals.get("event_log_stats", {})
        pending_ratio = stats.get("pending_ratio", 0.0)
        if pending_ratio > 0.50:
            proposals.append(f"flush_pending_events:ratio={pending_ratio:.3f}")

        stale_wals = signals.get("stale_wals", [])
        if stale_wals:
            total_wal_bytes = sum(w.get("size_bytes", 0) for w in stale_wals)
            proposals.append(f"checkpoint_wal_files:total_bytes={total_wal_bytes}")

        mem_pressure = signals.get("memory_pressure", 0.0)
        if mem_pressure > 0.85:
            proposals.append(f"reduce_memory_pressure:pct={mem_pressure:.1%}")

        return proposals

    # ------------------------------------------------------------------
    # Phase 3 — ACT
    # ------------------------------------------------------------------

    def act(self, proposals: list[str]) -> dict[str, Any]:
        """Execute or log proposals depending on mode.

        * **SOFT_MODE**: append proposals to the feedback log; no side effects.
        * **FULL_MODE**: submit each proposal to the InSituGovernor for
          approval; only run Governor-approved ones.

        Returns
        -------
        dict
            ``{"mode": str, "proposed": int, "executed": int, "logged": int}``
        """
        executed: list[str] = []
        logged: list[str] = []

        if not proposals:
            return {"mode": self.mode, "proposed": 0, "executed": 0, "logged": 0}

        if self.mode == self.SOFT_MODE:
            self._log_proposals(proposals)
            logged = list(proposals)
        else:  # FULL_MODE
            for prop in proposals:
                approved = self._submit_to_governor(prop)
                if approved:
                    self._execute_proposal(prop)
                    executed.append(prop)
                else:
                    self._log_proposals([f"BLOCKED:{prop}"])
                    logged.append(prop)

        return {
            "mode": self.mode,
            "proposed": len(proposals),
            "executed": len(executed),
            "logged": len(logged),
            "executed_list": executed,
        }

    def _log_proposals(self, proposals: list[str]) -> None:
        log_path = self.root_dir / _PROPOSALS_REL
        try:
            ts = datetime.now(tz=timezone.utc).isoformat()
            with open(log_path, "a", encoding="utf-8") as fh:
                for p in proposals:
                    fh.write(f"[{ts}] cycle={self._cycle_count} {p}\n")
        except OSError as exc:
            logger.warning("[Pulsar] Proposal log write failed: %s", exc)

    def _submit_to_governor(self, proposal: str) -> bool:
        """Ask InSituGovernor whether a proposal is approved.

        Falls back to False (block all) if Governor is unavailable.
        """
        try:
            import sys

            gov_path = Path(__file__).resolve().parent.parent / "governance"
            if str(gov_path) not in sys.path:
                sys.path.insert(0, str(gov_path))
            from in_situ_governor import ActionIntent, ActionStatus, InSituGovernor

            governor = InSituGovernor(root_dir=str(self.root_dir))
            intent = ActionIntent(
                actor="neural_pulsar",
                operation="execute_proposal",
                target_path=str(self.root_dir),
                target_layer=5,
                actor_layer=5,
                reversible=True,
                priority=5,
                context={"proposal": proposal},
            )
            status = governor.pre_action_intercept(intent, actor_layer=5)
            return status == ActionStatus.PERMITTED
        except Exception as exc:
            logger.warning("[Pulsar] Governor submit failed: %s", exc)
            return False

    def _execute_proposal(self, proposal: str) -> None:  # noqa: PLR0912
        """Minimal implementation of approved proposals."""
        logger.info("[Pulsar] Executing approved proposal: %s", proposal)
        action = proposal.split(":")[0]

        if action == "checkpoint_wal_files":
            wal_dir = self.root_dir / "07-memory" / "04-sqlite"
            for db_file in wal_dir.glob("*.db"):
                try:
                    with sqlite3.connect(str(db_file)) as conn:
                        conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
                except Exception:
                    pass
        # Other actions are no-ops for now — they are tracked via telemetry.

    # ------------------------------------------------------------------
    # Phase 4 — EVALUATE
    # ------------------------------------------------------------------

    def evaluate(self, actions_taken: dict[str, Any]) -> dict[str, Any]:
        """Score the ACT outcomes and write to omniscient_chain if available.

        Returns
        -------
        dict
            ``{"score": float, "patterns": list[str], "cycle": int}``
        """
        proposed = actions_taken.get("proposed", 0)
        executed = actions_taken.get("executed", 0)

        if proposed == 0:
            score = 1.0  # nothing to do → perfect
        else:
            score = round(executed / proposed, 3)

        # Derive observable patterns for EVOLVE phase
        patterns: list[str] = []
        for p in actions_taken.get("executed_list", []):
            patterns.append(p.split(":")[0])

        evaluation = {
            "cycle": self._cycle_count,
            "score": score,
            "patterns": patterns,
            "mode": self.mode,
        }

        self._write_to_chain(evaluation)
        return evaluation

    def _write_to_chain(self, evaluation: dict[str, Any]) -> None:
        """Append evaluation metrics to omniscient_chain.db if it exists."""
        chain_db = self.root_dir / _CHAIN_DB_REL
        if not chain_db.parent.exists():
            return
        try:
            with sqlite3.connect(str(chain_db)) as conn:
                conn.execute(
                    """CREATE TABLE IF NOT EXISTS pulsar_metrics (
                        id       INTEGER PRIMARY KEY AUTOINCREMENT,
                        cycle    INTEGER NOT NULL,
                        ts       REAL    NOT NULL,
                        score    REAL    NOT NULL,
                        mode     TEXT    NOT NULL,
                        patterns TEXT    NOT NULL
                    )"""
                )
                conn.execute(
                    "INSERT INTO pulsar_metrics (cycle, ts, score, mode, patterns) VALUES (?,?,?,?,?)",
                    (
                        evaluation["cycle"],
                        time.time(),
                        evaluation["score"],
                        evaluation["mode"],
                        json.dumps(evaluation["patterns"]),
                    ),
                )
                conn.commit()
        except Exception as exc:
            logger.debug("[Pulsar] Chain write failed (non-fatal): %s", exc)

    # ------------------------------------------------------------------
    # Phase 5 — EVOLVE
    # ------------------------------------------------------------------

    def evolve(self, evaluation: dict[str, Any]) -> None:
        """Generate RFC draft stubs when a pattern appears 3+ consecutive cycles.

        Writes to ``04-governance/01-rfc/drafts/``.
        """
        cycle = evaluation.get("cycle", self._cycle_count)
        patterns = evaluation.get("patterns", [])

        for pattern in patterns:
            hist = self._pattern_history.setdefault(pattern, deque(maxlen=self._RFC_TRIGGER_COUNT))
            hist.append(cycle)

            if len(hist) >= self._RFC_TRIGGER_COUNT:
                # Check they are consecutive (within +2 tolerance)
                cycles_list = list(hist)
                span = cycles_list[-1] - cycles_list[0]
                if span <= self._RFC_TRIGGER_COUNT + 1:
                    self._draft_rfc(pattern, cycles_list)

    def _draft_rfc(self, pattern: str, cycles: list[int]) -> None:
        """Write a minimal RFC stub file if it does not already exist."""
        drafts_dir = self.root_dir / _RFC_DRAFTS_REL
        drafts_dir.mkdir(parents=True, exist_ok=True)

        slug = pattern.replace("_", "-").lower()
        ts_tag = datetime.now(tz=timezone.utc).strftime("%Y%m%d")
        filename = drafts_dir / f"RFC-DRAFT-pulsar-{slug}-{ts_tag}.md"

        if filename.exists():
            logger.debug("[Pulsar] RFC draft already exists: %s", filename.name)
            return

        content = (
            f"# RFC DRAFT — Automated Pulsar Observation\n\n"
            f"**Pattern**: `{pattern}`\n"
            f"**Observed cycles**: {cycles}\n"
            f"**Generated by**: NeuralPulsar EVOLVE phase\n"
            f"**Date**: {datetime.now(tz=timezone.utc).isoformat()}\n\n"
            "## Summary\n\n"
            f"The pattern `{pattern}` has been observed in {len(cycles)} "
            f"consecutive NeuralPulsar cycles.  This draft RFC proposes a "
            "formal remediation strategy.\n\n"
            "## Proposed Actions\n\n"
            "- [ ] Investigate root cause\n"
            "- [ ] Define acceptance criteria\n"
            "- [ ] Assign owner\n\n"
            "## Status\n\n"
            "DRAFT — awaiting @Prime review\n"
        )
        try:
            filename.write_text(content, encoding="utf-8")
            logger.info("[Pulsar] RFC draft created: %s", filename.name)
        except OSError as exc:
            logger.warning("[Pulsar] RFC draft write failed: %s", exc)

    # ------------------------------------------------------------------
    # Cycle orchestration
    # ------------------------------------------------------------------

    def run_cycle(self) -> dict[str, Any]:
        """Run one complete SENSE→ALIGN→ACT→EVAL→EVOLVE cycle.

        Returns
        -------
        dict
            Full cycle report with phase outputs.
        """
        self._cycle_count += 1
        cycle_start = time.time()

        signals = self.sense()
        proposals = self.align(signals)
        actions = self.act(proposals)
        evaluation = self.evaluate(actions)
        self.evolve(evaluation)

        self._last_beat = datetime.now(tz=timezone.utc)
        self._write_heartbeat()

        return {
            "cycle": self._cycle_count,
            "mode": self.mode,
            "duration_s": round(time.time() - cycle_start, 3),
            "signals": signals,
            "proposals": proposals,
            "actions": actions,
            "evaluation": evaluation,
        }

    def _write_heartbeat(self) -> None:
        """Persist heartbeat JSON to 07-memory/05-state/pulsar_heartbeat.json."""
        hb_path = self.root_dir / _HEARTBEAT_REL
        hb_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "cycle_count": self._cycle_count,
            "last_beat": self._last_beat.isoformat() if self._last_beat else None,
            "next_beat": None,  # updated in _run_loop
            "mode": self.mode,
            "running": self._running,
        }
        try:
            hb_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        except OSError as exc:
            logger.warning("[Pulsar] Heartbeat write failed: %s", exc)

    # ------------------------------------------------------------------
    # Daemon lifecycle
    # ------------------------------------------------------------------

    def _run_loop(self) -> None:
        while not self._stop_event.is_set():
            try:
                self.run_cycle()
            except Exception as exc:
                logger.error("[Pulsar] Unhandled exception in cycle %d: %s", self._cycle_count, exc)

            # Update heartbeat with next-beat estimate before sleeping
            if self._last_beat is not None:
                try:
                    hb_path = self.root_dir / _HEARTBEAT_REL
                    data = json.loads(hb_path.read_text(encoding="utf-8"))
                    data["next_beat"] = (
                        datetime.fromtimestamp(
                            self._last_beat.timestamp() + self.interval, tz=timezone.utc
                        ).isoformat()
                    )
                    hb_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
                except Exception:
                    pass

            self._stop_event.wait(timeout=self.interval)

        self._running = False

    def start(self, daemon: bool = True) -> None:
        """Start the pulsar loop in a background thread."""
        if self._running:
            logger.warning("[Pulsar] Already running — start() ignored")
            return
        self._running = True
        self._stop_event.clear()
        self._thread = threading.Thread(
            target=self._run_loop, name="neural-pulsar", daemon=daemon
        )
        self._thread.start()
        logger.info("[Pulsar] Started in %s mode (interval=%ds)", self.mode, self.interval)

    def stop(self) -> None:
        """Gracefully stop the pulsar loop."""
        self._stop_event.set()
        self._running = False
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=max(5, self.interval * 0.1))
        logger.info("[Pulsar] Stopped after %d cycles", self._cycle_count)

    # ------------------------------------------------------------------
    # Status
    # ------------------------------------------------------------------

    def get_status(self) -> dict[str, Any]:
        """Return current daemon status.

        Returns
        -------
        dict
            Keys: ``mode``, ``running``, ``cycle_count``, ``last_beat``, ``next_beat``.
        """
        next_beat: str | None = None
        if self._last_beat is not None:
            next_ts = self._last_beat.timestamp() + self.interval
            next_beat = datetime.fromtimestamp(next_ts, tz=timezone.utc).isoformat()

        return {
            "mode": self.mode,
            "running": self._running,
            "cycle_count": self._cycle_count,
            "last_beat": self._last_beat.isoformat() if self._last_beat else None,
            "next_beat": next_beat,
        }
