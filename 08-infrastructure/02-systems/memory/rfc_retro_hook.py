#!/usr/bin/env python3
"""
RFC Retro Hook — writes a structured retro/experience when an RFC reaches DONE.

Listens for the ``rfc.completed`` event type and persists two artefacts:

1. **HIVE_CORE.db** ``retros`` table — structured SQL record referencing the RFC.
2. **07-memory/07-memrl/experiences.json** — IEU-triplet Experience entry that
   feeds the MemRL / SkillForge distillation pipeline.

Public API
----------
``on_rfc_completed(rfc_id, rfc_data)``
    Called by any emitter (e.g. rfc_scanner, rfc_events) when an RFC
    transitions to DONE status.

Wire-up
-------
See the ``# WIRE-UP`` comment in ``10-support/01-scripts/rfc_scanner.py`` for
the exact call-site where ``on_rfc_completed`` should be invoked.

Usage (standalone):
    python rfc_retro_hook.py RFC-019 --title "My RFC" --cost 12.5
"""

from __future__ import annotations

import json
import logging
import sqlite3
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path

logger = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parents[3]
HIVE_DB = ROOT / "HIVE_CORE.db"
EXPERIENCES_PATH = ROOT / "07-memory/07-memrl/experiences.json"


# ── Internal helpers ──────────────────────────────────────────────────────────

def _write_retros_db(
    rfc_id: str,
    summary: str,
    lessons: str,
    file_path: str,
    db_path: Path,
) -> str:
    """Insert a row into the ``retros`` table; returns the new retro id."""
    retro_id = f"retro-{rfc_id.lower()}-{uuid.uuid4().hex[:8]}"
    created_at = datetime.now(tz=timezone.utc).isoformat()

    try:
        with sqlite3.connect(db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS retros (
                    id         TEXT PRIMARY KEY,
                    rfc_id     TEXT,
                    summary    TEXT,
                    lessons    TEXT,
                    created_at TEXT NOT NULL,
                    file_path  TEXT
                )
            """)
            conn.execute(
                """INSERT OR REPLACE INTO retros
                   (id, rfc_id, summary, lessons, created_at, file_path)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (retro_id, rfc_id.upper(), summary, lessons, created_at, file_path),
            )
            conn.commit()
    except Exception as exc:
        logger.warning("retros DB write failed (non-fatal): %s", exc)

    return retro_id


def _write_experience_entry(
    rfc_id: str,
    title: str,
    domain: str,
    description: str,
    cost_ecu: float,
    experiences_path: Path,
) -> None:
    """Append an IEU-triplet Experience entry to experiences.json (atomic write)."""
    today = datetime.now(tz=timezone.utc).strftime("%Y%m%d")
    entry: dict = {
        "id": f"exp-rfc-{rfc_id.lower()}-{today}",
        "intent_id": rfc_id.upper(),
        "action": f"Implement {title}",
        "result": f"RFC {rfc_id.upper()} completed: {description}  ECU cost: {cost_ecu}",
        "feedback": 0.8,   # default positive for a completed RFC
        "utility": 0.75,   # above gene distillation threshold
        "duration_seconds": 0.0,
        "created_at": datetime.now(tz=timezone.utc).isoformat(),
        "tags": ["rfc", domain or "general", "implementation"],
    }

    try:
        experiences_path.parent.mkdir(parents=True, exist_ok=True)

        if experiences_path.exists():
            try:
                existing: list[dict] = json.loads(
                    experiences_path.read_text(encoding="utf-8")
                )
                if not isinstance(existing, list):
                    existing = []
            except Exception:
                existing = []
        else:
            existing = []

        # Deduplicate by id — idempotent if called twice on same day
        if any(e.get("id") == entry["id"] for e in existing):
            return

        existing.append(entry)

        tmp_fd, tmp_str = tempfile.mkstemp(
            dir=str(experiences_path.parent), suffix=".json.tmp"
        )
        tmp_path = Path(tmp_str)
        try:
            with open(tmp_fd, "w", encoding="utf-8") as fh:
                json.dump(existing, fh, indent=2, ensure_ascii=False)
                fh.write("\n")
            tmp_path.replace(experiences_path)
        except Exception:
            tmp_path.unlink(missing_ok=True)
            raise
    except Exception as exc:
        logger.warning("MemRL experience write failed (non-fatal): %s", exc)


# ── Public API ────────────────────────────────────────────────────────────────

def on_rfc_completed(
    rfc_id: str,
    rfc_data: dict | None = None,
    *,
    db_path: Path | None = None,
    experiences_path: Path | None = None,
) -> dict:
    """Handle ``rfc.completed`` event: persist retro row + Experience entry.

    Parameters
    ----------
    rfc_id:
        RFC identifier, e.g. ``"RFC-019"``.
    rfc_data:
        Optional dict with keys ``title``, ``description``, ``strategy``
        (domain), ``cost_ecu``, ``file_path``.  All values default gracefully.
    db_path:
        Path to HIVE_CORE.db; defaults to repo root.
    experiences_path:
        Path to experiences.json; defaults to repo root.

    Returns
    -------
    dict with ``retro_id`` and ``experience_id`` for caller inspection / tests.
    """
    data = rfc_data or {}
    title = data.get("title") or rfc_id
    description = data.get("description") or f"{rfc_id} implementation complete"
    domain = data.get("strategy") or data.get("domain") or "general"
    cost_ecu = float(data.get("cost_ecu") or data.get("Cost-ECU") or 0.0)
    file_path = data.get("file_path") or ""

    _db_path = db_path or HIVE_DB
    _exp_path = experiences_path or EXPERIENCES_PATH

    today = datetime.now(tz=timezone.utc).strftime("%Y-%m-%d")

    # 1. Write structured retro row to HIVE_CORE.db
    summary = f"RFC {rfc_id.upper()} completed on {today}: {title}"
    lessons = (
        f"Implementation of '{title}' concluded. "
        f"Domain: {domain}. ECU cost: {cost_ecu}. "
        "Review artefacts for distillation into genes."
    )
    retro_id = _write_retros_db(
        rfc_id=rfc_id,
        summary=summary,
        lessons=lessons,
        file_path=file_path,
        db_path=_db_path,
    )

    # 2. Write IEU-triplet Experience entry to experiences.json
    exp_id = f"exp-rfc-{rfc_id.lower()}-{datetime.now(tz=timezone.utc).strftime('%Y%m%d')}"
    _write_experience_entry(
        rfc_id=rfc_id,
        title=title,
        domain=domain,
        description=description,
        cost_ecu=cost_ecu,
        experiences_path=_exp_path,
    )

    logger.info(
        "rfc_retro_hook: retro=%s  experience=%s  rfc=%s",
        retro_id, exp_id, rfc_id.upper(),
    )

    return {"retro_id": retro_id, "experience_id": exp_id}


# ── CLI shim ──────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import argparse

    logging.basicConfig(level=logging.INFO)
    parser = argparse.ArgumentParser(description="Manually trigger RFC retro hook")
    parser.add_argument("rfc_id", help="RFC identifier e.g. RFC-019")
    parser.add_argument("--title", default="", help="RFC title")
    parser.add_argument("--description", default="", help="RFC description")
    parser.add_argument("--domain", default="general", help="Strategy domain / tag")
    parser.add_argument("--cost", type=float, default=0.0, help="Cost in ECU")
    args = parser.parse_args()

    result = on_rfc_completed(
        rfc_id=args.rfc_id,
        rfc_data={
            "title": args.title,
            "description": args.description,
            "strategy": args.domain,
            "cost_ecu": args.cost,
        },
    )
    print(f"✅  retro_id={result['retro_id']}")
    print(f"✅  experience_id={result['experience_id']}")
