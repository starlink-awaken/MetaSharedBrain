"""
MemRL Auto-Hook — Automatic Experience & Retro Triggers
========================================================
Wires system events to the MemRL pipeline automatically:

  1. RFC status → DONE      → write Experience (utility=0.75)
  2. EventLog utility > 0.8 → nominate Experience candidate
  3. error/violation event  → write negative Experience (utility=0.2)
  4. DLQ event              → write negative Experience (utility=0.1)
"""
from __future__ import annotations

import json
import logging
import sqlite3
import threading
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent.parent
EXPERIENCES_PATH = ROOT_DIR / "07-memory/07-memrl/experiences.json"
RETROS_DB = ROOT_DIR / "HIVE_CORE.db"
DREAM_QUEUE_DIR = ROOT_DIR / "07-memory/02-state/dream_queue"

# In-process lock guards concurrent writes from multiple threads
_experiences_lock = threading.Lock()


@contextmanager
def _locked_experiences():
    """Context manager: acquire in-process lock + optional file lock (fcntl)."""
    with _experiences_lock:
        # Best-effort file lock for multi-process safety
        lock_path = EXPERIENCES_PATH.with_suffix(".lock")
        lock_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            import fcntl
            with lock_path.open("w") as lf:
                fcntl.flock(lf, fcntl.LOCK_EX)
                try:
                    yield
                finally:
                    fcntl.flock(lf, fcntl.LOCK_UN)
        except ImportError:
            yield  # Windows fallback: in-process lock only


def _load_experiences() -> list[dict]:
    if EXPERIENCES_PATH.exists():
        try:
            return json.loads(EXPERIENCES_PATH.read_text(encoding="utf-8"))
        except Exception:
            pass
    return []


def _save_experiences(experiences: list[dict]) -> None:
    EXPERIENCES_PATH.parent.mkdir(parents=True, exist_ok=True)
    EXPERIENCES_PATH.write_text(
        json.dumps(experiences, indent=2, ensure_ascii=False), encoding="utf-8"
    )


def _next_exp_id(experiences: list[dict]) -> str:
    existing = [e.get("id", "") for e in experiences]
    n = len(existing) + 1
    while f"exp-{n:04d}" in existing:
        n += 1
    return f"exp-{n:04d}"


def _enqueue_dream_candidate(exp_dict: dict) -> None:
    """Add an experience to the dream queue for nightly distillation."""
    DREAM_QUEUE_DIR.mkdir(parents=True, exist_ok=True)
    path = DREAM_QUEUE_DIR / f"{exp_dict['id']}.json"
    path.write_text(json.dumps(exp_dict, indent=2, ensure_ascii=False), encoding="utf-8")


def _write_retro_to_db(rfc_id: str, rfc_data: dict[str, Any]) -> None:
    """Write retro record to HIVE_CORE.db retros table."""
    try:
        with sqlite3.connect(str(RETROS_DB)) as conn:
            # Ensure retros table exists
            conn.execute("""
                CREATE TABLE IF NOT EXISTS retros (
                    id TEXT PRIMARY KEY,
                    rfc_id TEXT,
                    title TEXT,
                    summary TEXT,
                    lessons TEXT,
                    utility REAL,
                    created_at TEXT
                )
            """)
            retro_id = f"retro-{rfc_id}-{datetime.now().strftime('%Y%m%d')}"
            conn.execute(
                "INSERT OR REPLACE INTO retros (id, rfc_id, title, summary, lessons, utility, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (
                    retro_id, rfc_id,
                    rfc_data.get("title", rfc_id),
                    rfc_data.get("description", "RFC completed"),
                    json.dumps(rfc_data.get("lessons", []), ensure_ascii=False),
                    rfc_data.get("utility", 0.75),
                    datetime.now().isoformat(),
                ),
            )
            logger.info("[MemRLAutoHook] Retro written: %s", retro_id)
    except Exception as e:
        logger.warning("[MemRLAutoHook] Failed to write retro: %s", e)


# ------------------------------------------------------------------
# Public trigger functions
# ------------------------------------------------------------------

def on_rfc_completed(rfc_id: str, rfc_data: dict[str, Any]) -> str:
    """
    Called when an RFC transitions to DONE status.
    Writes an Experience (utility=0.75) + retro record.

    Returns experience_id.
    """
    with _locked_experiences():
        experiences = _load_experiences()
        exp_id = _next_exp_id(experiences)

        title = rfc_data.get("title", rfc_id)
        description = rfc_data.get("description", "")
        domain = rfc_data.get("domain", "system")

        exp = {
            "id": exp_id,
            "intent_id": f"intent-rfc-{rfc_id}",
            "action": f"Implement {title}",
            "result": f"RFC {rfc_id} completed successfully. {description}",
            "feedback": 0.8,
            "utility": 0.75,
            "value_vector": {"quality": 0.8, "knowledge": 0.9, "efficiency": 0.7},
            "tags": ["rfc", domain, "implementation", "completed"],
            "duration_seconds": 0.0,
            "created_at": datetime.now().isoformat(),
        }

        experiences.append(exp)
        _save_experiences(experiences)

    _enqueue_dream_candidate(exp)
    _write_retro_to_db(rfc_id, {**rfc_data, "utility": 0.75})

    logger.info("[MemRLAutoHook] RFC completed experience: %s → %s", rfc_id, exp_id)
    return exp_id


def on_high_utility_event(event_type: str, payload: dict[str, Any],
                          utility: float, intent_id: str | None = None) -> str:
    """
    Called when EventLog records an event with utility > 0.8.
    Writes an Experience candidate to the dream queue.

    Returns experience_id.
    """
    with _locked_experiences():
        experiences = _load_experiences()
        exp_id = _next_exp_id(experiences)

        action = payload.get("action", event_type)
        result = payload.get("result", json.dumps(payload, ensure_ascii=False)[:200])

        exp = {
            "id": exp_id,
            "intent_id": intent_id or f"intent-{event_type}",
            "action": action,
            "result": result,
            "feedback": utility,
            "utility": utility,
            "value_vector": payload.get("_value_vector", {}),
            "tags": ["auto-captured", event_type],
            "duration_seconds": 0.0,
            "created_at": datetime.now().isoformat(),
        }

        experiences.append(exp)
        _save_experiences(experiences)

    if utility >= 0.75:
        _enqueue_dream_candidate(exp)

    logger.info("[MemRLAutoHook] High-utility event captured: %s (u=%.2f)", exp_id, utility)
    return exp_id


def on_error_event(event_type: str, payload: dict[str, Any],
                   error_msg: str, intent_id: str | None = None) -> str:
    """
    Called when a violation/error/DLQ event occurs.
    Writes a negative Experience (utility < 0.3) to inform the system
    what patterns to avoid.

    Returns experience_id.
    """
    with _locked_experiences():
        experiences = _load_experiences()
        exp_id = _next_exp_id(experiences)

        action = payload.get("action", event_type)
        utility = 0.1 if "dlq" in event_type.lower() else 0.2

        exp = {
            "id": exp_id,
            "intent_id": intent_id or f"intent-{event_type}",
            "action": action,
            "result": f"ERROR: {error_msg}",
            "feedback": -0.5,
            "utility": utility,
            "value_vector": {"quality": -0.5, "safety": -0.8},
            "tags": ["auto-captured", event_type, "negative", "error"],
            "duration_seconds": 0.0,
            "created_at": datetime.now().isoformat(),
        }

        experiences.append(exp)
        _save_experiences(experiences)

    # Negative experiences go to dream queue for avoidance learning
    _enqueue_dream_candidate(exp)

    logger.info("[MemRLAutoHook] Negative experience recorded: %s (u=%.2f)", exp_id, utility)
    return exp_id


def process_event_hook(event: dict[str, Any]) -> None:
    """
    Universal hook — call this from EventLogManager._run_batch_worker()
    for each event after it's committed to SQLite.

    Routes to the appropriate trigger based on event type.
    """
    etype = event.get("type", "")
    payload = event.get("payload", {})
    intent_id = event.get("intent_id")

    # RFC completed
    if etype == "rfc.completed":
        rfc_id = payload.get("rfc_id", "RFC-???")
        on_rfc_completed(rfc_id, payload)

    # High utility events
    elif event.get("utility", 0) > 0.8:
        on_high_utility_event(etype, payload, event["utility"], intent_id)

    # Error/violation events
    elif etype in ("error", "violation", "layer_violation", "dlq.enqueued"):
        error_msg = payload.get("message", payload.get("error", str(payload)[:200]))
        on_error_event(etype, payload, error_msg, intent_id)
