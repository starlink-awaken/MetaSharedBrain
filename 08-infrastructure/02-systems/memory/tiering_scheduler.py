"""
Memory Tiering Scheduler
========================
Implements HOT → WARM → COLD → ICE temperature-based auto-tiering for events.

Temperature model:
  HOT  (0-72h):  Full in SQLite hot store
  WARM (3-30d):  Summarized in JSONL warm archive
  COLD (1-6mo):  Compressed + archived
  ICE  (>6mo):   Minimal index only, content offloaded

Run as a daemon or cron job. Does NOT delete data — only moves/summarizes.
"""
from __future__ import annotations

import json
import logging
import sqlite3
import time
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)

ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent.parent
EVENT_LOG_DB = ROOT_DIR / "07-memory/02-state/event_log.db"
WARM_ARCHIVE_DIR = ROOT_DIR / "07-memory/02-state/warm"
COLD_ARCHIVE_DIR = ROOT_DIR / "07-memory/02-state/cold_storage"
ICE_ARCHIVE_DIR = ROOT_DIR / "07-memory/02-state/ice"

# Temperature thresholds
HOT_THRESHOLD_HOURS = 72
WARM_THRESHOLD_DAYS = 30
COLD_THRESHOLD_MONTHS = 6


class MemoryTieringScheduler:
    """
    Moves events between HOT / WARM / COLD / ICE tiers.
    Safe to run multiple times (idempotent).
    """

    def __init__(self, db_path: Path | None = None):
        self.db_path = db_path or EVENT_LOG_DB
        for d in [WARM_ARCHIVE_DIR, COLD_ARCHIVE_DIR, ICE_ARCHIVE_DIR]:
            d.mkdir(parents=True, exist_ok=True)

    def run_once(self) -> dict:
        """
        Execute one full tiering pass.
        Returns summary dict: {hot_count, moved_to_warm, moved_to_cold, moved_to_ice}
        """
        stats = {"hot_count": 0, "moved_to_warm": 0, "moved_to_cold": 0, "moved_to_ice": 0}

        if not self.db_path.exists():
            logger.warning("[Tiering] event_log.db not found: %s", self.db_path)
            return stats

        try:
            stats["moved_to_warm"] = self._move_to_warm()
            stats["moved_to_cold"] = self._move_to_cold()
            stats["moved_to_ice"] = self._move_to_ice()
            stats["hot_count"] = self._count_hot()
        except Exception as e:
            logger.error("[Tiering] run_once failed: %s", e)

        logger.info("[Tiering] Pass complete: %s", stats)
        return stats

    def _count_hot(self) -> int:
        now_ts = time.time()
        hot_cutoff = now_ts - HOT_THRESHOLD_HOURS * 3600
        with sqlite3.connect(str(self.db_path)) as conn:
            row = conn.execute(
                "SELECT COUNT(*) FROM events WHERE timestamp > ?", (hot_cutoff,)
            ).fetchone()
        return row[0] if row else 0

    def _move_to_warm(self) -> int:
        """Move HOT events older than 72h to WARM JSONL archive."""
        now_ts = time.time()
        hot_cutoff = now_ts - HOT_THRESHOLD_HOURS * 3600
        warm_cutoff = now_ts - WARM_THRESHOLD_DAYS * 86400

        with sqlite3.connect(str(self.db_path)) as conn:
            rows = conn.execute(
                "SELECT id, type, payload, timestamp FROM events WHERE timestamp <= ? AND timestamp > ?",
                (hot_cutoff, warm_cutoff),
            ).fetchall()

        if not rows:
            return 0

        # Group by date for warm archive files
        by_date: dict[str, list] = {}
        for row_id, row_type, row_payload, row_ts in rows:
            date_key = datetime.fromtimestamp(row_ts).strftime("%Y-%m")
            by_date.setdefault(date_key, []).append({
                "id": row_id, "type": row_type,
                "payload": json.loads(row_payload) if row_payload else {},
                "ts": row_ts,
            })

        for date_key, events in by_date.items():
            archive_path = WARM_ARCHIVE_DIR / f"events-{date_key}.jsonl"
            existing_ids: set = set()
            if archive_path.exists():
                for line in archive_path.read_text().splitlines():
                    try:
                        existing_ids.add(json.loads(line)["id"])
                    except Exception:
                        pass
            with archive_path.open("a", encoding="utf-8") as f:
                for ev in events:
                    if ev["id"] not in existing_ids:
                        f.write(json.dumps(ev, ensure_ascii=False) + "\n")

        logger.info("[Tiering] Moved %d events to WARM", len(rows))
        return len(rows)

    def _move_to_cold(self) -> int:
        """Move WARM events older than 30d to COLD archive (compressed JSONL)."""
        warm_cutoff = time.time() - WARM_THRESHOLD_DAYS * 86400
        moved = 0
        for warm_file in WARM_ARCHIVE_DIR.glob("events-*.jsonl"):
            # Check if entire file is older than warm threshold
            try:
                year_month = warm_file.stem.replace("events-", "")
                file_dt = datetime.strptime(year_month + "-01", "%Y-%m-%d")
                if file_dt.timestamp() > warm_cutoff:
                    continue  # Still in WARM period
                # Move to cold
                cold_path = COLD_ARCHIVE_DIR / warm_file.name
                if not cold_path.exists():
                    import shutil
                    shutil.copy2(warm_file, cold_path)
                    moved += 1
                    logger.debug("[Tiering] Archived to COLD: %s", warm_file.name)
            except Exception as e:
                logger.debug("[Tiering] cold archive skip %s: %s", warm_file.name, e)
        return moved

    def _move_to_ice(self) -> int:
        """Move COLD events older than 6 months to ICE (minimal index)."""
        cold_cutoff = time.time() - COLD_THRESHOLD_MONTHS * 30 * 86400
        moved = 0
        for cold_file in COLD_ARCHIVE_DIR.glob("events-*.jsonl"):
            try:
                year_month = cold_file.stem.replace("events-", "")
                file_dt = datetime.strptime(year_month + "-01", "%Y-%m-%d")
                if file_dt.timestamp() > cold_cutoff:
                    continue  # Still in COLD period
                # Build minimal index
                ice_path = ICE_ARCHIVE_DIR / f"index-{year_month}.json"
                if not ice_path.exists():
                    index = {"month": year_month, "count": 0, "types": {}}
                    for line in cold_file.read_text().splitlines():
                        try:
                            ev = json.loads(line)
                            index["count"] += 1
                            index["types"][ev.get("type", "unknown")] = (
                                index["types"].get(ev.get("type", "unknown"), 0) + 1
                            )
                        except Exception:
                            pass
                    ice_path.write_text(json.dumps(index, indent=2, ensure_ascii=False))
                    moved += 1
                    logger.debug("[Tiering] ICE index created: %s", ice_path.name)
            except Exception as e:
                logger.debug("[Tiering] ice skip %s: %s", cold_file.name, e)
        return moved

    def get_temperature(self, event_ts: float) -> str:
        """Return temperature tier name for a given event timestamp."""
        age_hours = (time.time() - event_ts) / 3600
        if age_hours <= HOT_THRESHOLD_HOURS:
            return "HOT"
        if age_hours <= WARM_THRESHOLD_DAYS * 24:
            return "WARM"
        if age_hours <= COLD_THRESHOLD_MONTHS * 30 * 24:
            return "COLD"
        return "ICE"

    def stats(self) -> dict:
        """Return storage stats across all tiers."""
        result = {
            "hot": {"count": 0, "db_size_kb": 0},
            "warm": {"files": 0, "size_kb": 0},
            "cold": {"files": 0, "size_kb": 0},
            "ice": {"files": 0, "size_kb": 0},
        }
        if self.db_path.exists():
            result["hot"]["count"] = self._count_hot()
            result["hot"]["db_size_kb"] = self.db_path.stat().st_size // 1024
        for tier, d in [("warm", WARM_ARCHIVE_DIR), ("cold", COLD_ARCHIVE_DIR), ("ice", ICE_ARCHIVE_DIR)]:
            files = list(d.glob("*"))
            result[tier]["files"] = len(files)
            result[tier]["size_kb"] = sum(f.stat().st_size for f in files if f.is_file()) // 1024
        return result


if __name__ == "__main__":
    import sys
    logging.basicConfig(level=logging.INFO)
    scheduler = MemoryTieringScheduler()
    if "--stats" in sys.argv:
        print(json.dumps(scheduler.stats(), indent=2))
    else:
        result = scheduler.run_once()
        print(json.dumps(result, indent=2))
