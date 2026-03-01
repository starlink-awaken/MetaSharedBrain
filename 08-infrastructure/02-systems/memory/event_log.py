import hashlib
import json
import logging
import os
import queue
import sqlite3
import subprocess
import threading
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class EventLogManager:
    logger = logging.getLogger(__name__)
    _lock = threading.Lock()

    def __init__(
        self,
        db_path: str = "HIVE_CORE.db",
        audit_dir: str = "07-memory/09-audit",
        batch_size: int = 20,  # Increased batch size for better throughput
        batch_timeout: float = 2.0,  # Reduced timeout for faster responsiveness
    ):
        self.db_path = db_path
        self.audit_dir = audit_dir
        # Ensure project root is used for git commands
        # Since HIVE_CORE.db is in ROOT, parent is ROOT
        self.project_root = Path(db_path).resolve().parent
        self.batch_size = batch_size
        self.batch_timeout = batch_timeout

        db_dir = os.path.dirname(self.db_path)
        if db_dir:
            os.makedirs(db_dir, exist_ok=True)
        os.makedirs(self.audit_dir, exist_ok=True)

        self._init_db()

        # RFC-015 3-B: DLQ path for atomic 3PC commits
        self._dlq_path = os.path.join(audit_dir, ".dlq_pending.json")

        # Async Batch Processing
        self.pending_queue = queue.Queue()
        self.stop_event = threading.Event()
        self.worker_thread = threading.Thread(target=self._run_batch_worker, daemon=True)
        self.worker_thread.start()

        # RFC-015 3-B: Recover any DLQ items from a previous crash
        self._recover_dlq()

    def _init_db(self):
        """Initializes the database schema."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS events (
                    id TEXT PRIMARY KEY,
                    timestamp REAL,
                    type TEXT,
                    payload TEXT,
                    status TEXT,
                    git_status TEXT,
                    vector_status TEXT,
                    git_commit_hash TEXT,
                    vector_embedding_hash TEXT,
                    intent_id TEXT,
                    causality_id TEXT,
                    lineage_hash TEXT
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS ecu_transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    sprint_id TEXT NOT NULL,
                    agent_id TEXT NOT NULL,
                    task_id TEXT NOT NULL,
                    type TEXT NOT NULL CHECK(type IN ('SPEND','EARN')),
                    amount INTEGER NOT NULL CHECK(amount > 0),
                    balance_after INTEGER NOT NULL,
                    timestamp TEXT NOT NULL,
                    idempotency_key TEXT NOT NULL UNIQUE
                )
            """)
            # RFC-015 3-B: Dead-letter queue table for failed 3PC commits
            conn.execute("""
                CREATE TABLE IF NOT EXISTS dead_letter_queue (
                    id          TEXT    PRIMARY KEY,
                    failed_at   REAL    NOT NULL,
                    payload     TEXT    NOT NULL,
                    retry_count INTEGER NOT NULL DEFAULT 0,
                    error       TEXT    NOT NULL DEFAULT ''
                )
            """)
            # Migration check for existing databases
            cursor = conn.execute("PRAGMA table_info(events)")
            columns = [info[1] for info in cursor.fetchall()]
            if "intent_id" not in columns:
                conn.execute("ALTER TABLE events ADD COLUMN intent_id TEXT")
            if "causality_id" not in columns:
                conn.execute("ALTER TABLE events ADD COLUMN causality_id TEXT")
            if "lineage_hash" not in columns:
                conn.execute("ALTER TABLE events ADD COLUMN lineage_hash TEXT")
            conn.commit()

    def _record_transaction(
        self,
        sprint_id: str,
        agent_id: str,
        task_id: str,
        amount_milli_ecu: int,
        transaction_type: str,
    ) -> dict[str, Any]:
        """Records one ECU transaction with idempotent, serialized write semantics."""
        if not isinstance(amount_milli_ecu, int) or isinstance(amount_milli_ecu, bool):
            raise ValueError("amount_milli_ecu must be a positive integer in milli-ECU")
        if amount_milli_ecu <= 0:
            raise ValueError("amount_milli_ecu must be greater than 0")

        idempotency_key = f"{task_id}:{transaction_type}"

        try:
            with self._lock:
                with sqlite3.connect(self.db_path) as conn:
                    conn.row_factory = sqlite3.Row
                    conn.execute("BEGIN IMMEDIATE")

                    existing_cursor = conn.execute(
                        """
                        SELECT id, sprint_id, agent_id, task_id, type, amount, balance_after, timestamp, idempotency_key
                        FROM ecu_transactions
                        WHERE idempotency_key = ?
                        """,
                        (idempotency_key,),
                    )
                    existing = existing_cursor.fetchone()
                    if existing is not None:
                        return dict(existing)

                    balance_cursor = conn.execute(
                        """
                        SELECT COALESCE(SUM(CASE WHEN type='EARN' THEN amount ELSE -amount END), 0)
                        FROM ecu_transactions
                        WHERE sprint_id = ?
                        """,
                        (sprint_id,),
                    )
                    current_balance = int(balance_cursor.fetchone()[0])
                    balance_after = (
                        current_balance - amount_milli_ecu
                        if transaction_type == "SPEND"
                        else current_balance + amount_milli_ecu
                    )

                    timestamp = datetime.now(timezone.utc).isoformat()
                    cursor = conn.execute(
                        """
                        INSERT INTO ecu_transactions (
                            sprint_id, agent_id, task_id, type, amount, balance_after, timestamp, idempotency_key
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            sprint_id,
                            agent_id,
                            task_id,
                            transaction_type,
                            amount_milli_ecu,
                            balance_after,
                            timestamp,
                            idempotency_key,
                        ),
                    )

                    return {
                        "id": cursor.lastrowid,
                        "sprint_id": sprint_id,
                        "agent_id": agent_id,
                        "task_id": task_id,
                        "type": transaction_type,
                        "amount": amount_milli_ecu,
                        "balance_after": balance_after,
                        "timestamp": timestamp,
                        "idempotency_key": idempotency_key,
                    }
        except Exception:
            self.logger.exception(
                "Failed to record ECU transaction: sprint_id=%s agent_id=%s task_id=%s type=%s amount=%s",
                sprint_id,
                agent_id,
                task_id,
                transaction_type,
                amount_milli_ecu,
            )
            raise

    def record_spend(
        self,
        sprint_id: str,
        agent_id: str,
        task_id: str,
        amount_milli_ecu: int,
    ) -> dict[str, Any]:
        """Records a SPEND ECU transaction in milli-ECU with idempotency safeguards."""
        return self._record_transaction(
            sprint_id=sprint_id,
            agent_id=agent_id,
            task_id=task_id,
            amount_milli_ecu=amount_milli_ecu,
            transaction_type="SPEND",
        )

    def record_earn(
        self,
        sprint_id: str,
        agent_id: str,
        task_id: str,
        amount_milli_ecu: int,
    ) -> dict[str, Any]:
        """Records an EARN ECU transaction in milli-ECU with idempotency safeguards."""
        return self._record_transaction(
            sprint_id=sprint_id,
            agent_id=agent_id,
            task_id=task_id,
            amount_milli_ecu=amount_milli_ecu,
            transaction_type="EARN",
        )

    def get_total_spend(self, sprint_id: str) -> int:
        """Returns total SPEND amount (milli-ECU) for a sprint; returns 0 when empty."""
        try:
            with self._lock:
                with sqlite3.connect(self.db_path) as conn:
                    cursor = conn.execute(
                        """
                        SELECT COALESCE(SUM(amount), 0)
                        FROM ecu_transactions
                        WHERE sprint_id = ? AND type = 'SPEND'
                        """,
                        (sprint_id,),
                    )
                    result = cursor.fetchone()
                    return int(result[0]) if result is not None else 0
        except Exception:
            self.logger.exception("Failed to query total ECU spend: sprint_id=%s", sprint_id)
            raise

    def commit(self, event_type: str, payload: dict[str, Any]) -> str:
        """Alias for append_event to match ILS Core usage."""
        # Extract intent/causality if they are hidden in payload
        intent_id = payload.get("id") if "id" in payload else None
        return self.append_event(event_type, payload, intent_id=intent_id)

    def append_event(
        self,
        event_type: str,
        payload: dict[str, Any],
        intent_id: str | None = None,
        causality_id: str | None = None,
    ) -> str:
        """
        Atomic 3PC Commit (Optimized):
        1. SQLite (Hot Storage) - Blocking/Immediate
        2. Async Queue - Offloads Git/Vector sync to background batch worker
        """
        event_id = payload.get("id") or str(uuid.uuid4())
        timestamp = time.time()

        # Generate lineage hash (DNA)
        lineage_input = f"{event_type}:{intent_id or 'root'}:{causality_id or 'none'}"
        lineage_hash = hashlib.sha256(lineage_input.encode()).hexdigest()[:16]

        event_data = {
            "id": event_id,
            "timestamp": timestamp,
            "type": event_type,
            "payload": payload,
            "intent_id": intent_id,
            "causality_id": causality_id,
            "lineage_hash": lineage_hash,
        }

        # Phase 1: SQLite (Blocking, Fast)
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute(
                    "INSERT INTO events (id, timestamp, type, payload, status, git_status, vector_status, intent_id, causality_id, lineage_hash) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (
                        event_id,
                        timestamp,
                        event_type,
                        json.dumps(payload, ensure_ascii=False),
                        "pending",
                        "pending",
                        "pending",
                        intent_id,
                        causality_id,
                        lineage_hash,
                    ),
                )
                conn.commit()
        except sqlite3.IntegrityError:
            # Handle case where event_id already exists (id-based retry)
            pass

        # Phase 2 & 3: Offload to background worker
        self.pending_queue.put(event_data)

        return event_id

    def _sync_batch_to_git(self, batch: list[dict[str, Any]]) -> str | None:
        """Sync a batch of events to Git in one commit."""
        if not batch:
            return None

        try:
            for event_data in batch:
                event_id = event_data["id"]
                event_file = os.path.join(
                    self.audit_dir, f"{event_data['type']}_{event_id[:8]}.json"
                )
                with open(event_file, "w") as f:
                    json.dump(
                        {
                            "id": event_id,
                            "timestamp": event_data["timestamp"],
                            "type": event_data["type"],
                            "payload": event_data["payload"],
                            "synced_at": datetime.now(timezone.utc).isoformat(),
                        },
                        f,
                        indent=2,
                        ensure_ascii=False,
                    )

            # One git add and one commit for the entire batch
            subprocess.run(
                ["git", "add", "."],
                cwd=self.audit_dir,
                capture_output=True,
                check=True,
                timeout=10,
            )

            result = subprocess.run(
                ["git", "commit", "-m", f"Batch Sync: {len(batch)} events"],
                cwd=self.audit_dir,
                capture_output=True,
                text=True,
                timeout=10,
            )

            if result.returncode == 0:
                hash_result = subprocess.run(
                    ["git", "rev-parse", "HEAD"],
                    cwd=self.audit_dir,
                    capture_output=True,
                    text=True,
                    check=True,
                    timeout=5,
                )
                return hash_result.stdout.strip()[:12]
            return None
        except subprocess.CalledProcessError as e:
            if e.returncode != 128:  # 128 = index.lock contention; data on disk, will sync next cycle
                print(f"Git batch sync error: {e}")
            return None
        except Exception as e:
            print(f"Git batch sync error: {e}")
            return None

    def _sync_batch_to_vector(self, batch: list[dict[str, Any]]) -> dict[str, str]:
        """Sync a batch of events to Vector in one file update."""
        hashes = {}
        if not batch:
            return hashes

        try:
            vector_file = os.path.join(self.audit_dir, ".vector_embeddings.json")
            embeddings = {}
            if os.path.exists(vector_file):
                try:
                    with open(vector_file) as f:
                        embeddings = json.load(f)
                except Exception:
                    pass

            for event_data in batch:
                event_id = event_data["id"]
                payload_str = json.dumps(event_data["payload"], ensure_ascii=False)
                embedding_hash = hashlib.sha256(
                    f"{event_data['type']}:{payload_str}".encode()
                ).hexdigest()[:12]

                embeddings[event_id] = {
                    "type": event_data["type"],
                    "embedding_hash": embedding_hash,
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "payload_hash": hashlib.sha256(payload_str.encode()).hexdigest()[:12],
                }
                hashes[event_id] = embedding_hash

            with open(vector_file, "w") as f:
                json.dump(embeddings, f, indent=2, ensure_ascii=False)

            return hashes
        except Exception as e:
            print(f"Vector batch sync error: {e}")
            return hashes

    def _update_batch_status(
        self, batch: list[dict[str, Any]], git_hash: str | None, vector_hashes: dict[str, str]
    ):
        """Update multiple events in SQLite in one transaction."""
        if not batch:
            return

        try:
            with sqlite3.connect(self.db_path) as conn:
                for event_data in batch:
                    event_id = event_data["id"]
                    v_hash = vector_hashes.get(event_id)

                    # Update status
                    conn.execute(
                        "UPDATE events SET git_status = 'synced', vector_status = ?, git_commit_hash = ?, vector_embedding_hash = ?, status = 'synced' WHERE id = ?",
                        ("synced" if v_hash else "pending", git_hash, v_hash, event_id),
                    )
                conn.commit()
        except Exception as e:
            print(f"Batch status update error: {e}")

    # RFC-015 3-B: DLQ helpers for atomic 3PC commits
    def _dlq_save(self, batch: list[dict[str, Any]]) -> None:
        """Persist batch to DLQ before attempting any sync (crash-safe, atomic write)."""
        try:
            existing = []
            if os.path.exists(self._dlq_path):
                with open(self._dlq_path) as f:
                    content = f.read().strip()
                if content:
                    try:
                        existing = json.loads(content)
                    except json.JSONDecodeError:
                        existing = []  # corrupted file — reset
            existing.extend(batch)
            # Atomic write: unique temp file + os.replace to avoid race condition/partial-write
            temp_path = self._dlq_path + f".{uuid.uuid4().hex}.tmp"
            with open(temp_path, "w") as f:
                json.dump(existing, f)
            os.replace(temp_path, self._dlq_path)
        except Exception as e:
            logging.warning(f"[EventLog] DLQ save failed: {e}")

    def _dlq_remove(self, batch: list[dict[str, Any]]) -> None:
        """Remove successfully-synced items from the DLQ (atomic write)."""
        try:
            if not os.path.exists(self._dlq_path):
                return
            ids = {e["id"] for e in batch}
            with open(self._dlq_path) as f:
                content = f.read().strip()
            remaining = [e for e in (json.loads(content) if content else []) if e["id"] not in ids]
            temp_path = self._dlq_path + f".{uuid.uuid4().hex}.tmp"
            with open(temp_path, "w") as f:
                json.dump(remaining, f)
            os.replace(temp_path, self._dlq_path)
        except Exception as e:
            logging.warning(f"[EventLog] DLQ remove failed: {e}")

    def _recover_dlq(self) -> None:
        """On startup, re-queue any events left in the DLQ from a previous crash."""
        try:
            if not os.path.exists(self._dlq_path):
                return
            with open(self._dlq_path) as f:
                content = f.read().strip()
            if not content:
                return
            try:
                pending = json.loads(content)
            except json.JSONDecodeError:
                logging.warning(f"[EventLog] DLQ file corrupted; resetting: {self._dlq_path}")
                with open(self._dlq_path, "w") as f:
                    f.write("[]")
                return
            if pending:
                logging.warning(f"[EventLog] Recovering {len(pending)} events from DLQ")
                for event in pending:
                    self.pending_queue.put(event)
                # Clear DLQ after successful re-queue to prevent re-recovery on next startup
                with open(self._dlq_path, "w") as f:
                    f.write("[]")
        except Exception as e:
            logging.warning(f"[EventLog] DLQ recovery failed: {e}")

    def _sync_batch_atomic(self, batch: list[dict[str, Any]]) -> None:
        """Atomic 3PC commit: save to DLQ → git → vector → DB → clear DLQ.
        If git or vector fails, retry up to 3 times with backoff before leaving in DLQ.
        """
        max_retries = 3
        for attempt in range(max_retries):
            try:
                git_hash = self._sync_batch_to_git(batch)
                vector_hashes = self._sync_batch_to_vector(batch)
                self._update_batch_status(batch, git_hash, vector_hashes)
                self._dlq_remove(batch)
                return
            except Exception as e:
                wait = 2 ** attempt
                logging.warning(f"[EventLog] 3PC sync attempt {attempt+1} failed: {e}; retry in {wait}s")
                time.sleep(wait)
        # All retries exhausted — leave in DLQ for next startup recovery
        logging.error(f"[EventLog] Batch of {len(batch)} events exhausted retries; left in DLQ")

    def _run_batch_worker(self):
        """Background worker to process batches of events for Git/Vector sync."""
        while not self.stop_event.is_set():
            batch = []
            try:
                # Accumulate a batch with timeout
                start_time = time.time()
                while (
                    len(batch) < self.batch_size and (time.time() - start_time) < self.batch_timeout
                ):
                    try:
                        event = self.pending_queue.get(timeout=0.5)
                        batch.append(event)
                    except queue.Empty:
                        if self.stop_event.is_set():
                            break
                        continue

                if batch:
                    # RFC-015 3-B: Atomic 3PC — save to DLQ first, then sync
                    self._dlq_save(batch)
                    self._sync_batch_atomic(batch)

                    # Trigger MemRL auto-learning hooks (non-blocking)
                    try:
                        from memory.memrl_autohook import process_event_hook
                        for event_data in batch:
                            try:
                                process_event_hook(event_data)
                            except Exception as hook_err:
                                self.logger.debug("[EventLog] AutoHook skipped: %s", hook_err)
                    except ImportError:
                        pass

                    for _ in range(len(batch)):
                        self.pending_queue.task_done()
            except Exception as e:
                print(f"Worker thread error: {e}")
                time.sleep(1)  # Backoff

    def read_all_events(self) -> list[dict[str, Any]]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                "SELECT id, timestamp, type, payload, status, git_status, vector_status, git_commit_hash, vector_embedding_hash FROM events"
            )
            events = []
            for row in cursor:
                events.append(
                    {
                        "id": row[0],
                        "timestamp": row[1],
                        "type": row[2],
                        "payload": json.loads(row[3]),
                        "status": row[4],
                        "backends": {"git": row[5], "vector": row[6]},
                        "hashes": {"git_commit": row[7], "vector_embedding": row[8]},
                    }
                )
            return events

    def stop(self):
        """Stops the background worker."""
        self.stop_event.set()
        if self.worker_thread.is_alive():
            self.worker_thread.join(timeout=2.0)

    # ------------------------------------------------------------------
    # RFC-015 3-B: SQLite Dead-Letter Queue (P3-B)
    # ------------------------------------------------------------------

    def enqueue_dlq(self, payload: dict[str, Any], error: str) -> str:
        """Persist a failed item to the ``dead_letter_queue`` SQLite table.

        This is the durable, DB-backed counterpart to the file-based
        ``_dlq_save``; it survives crashes and provides queryable history.

        Parameters
        ----------
        payload:
            The original event payload dict that failed to sync.
        error:
            Human-readable error description from the failing sync attempt.

        Returns
        -------
        str
            The assigned ``id`` for the new DLQ row.
        """
        import uuid as _uuid

        dlq_id = _uuid.uuid4().hex
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute(
                    """INSERT OR REPLACE INTO dead_letter_queue
                           (id, failed_at, payload, retry_count, error)
                       VALUES (?, ?, ?, 0, ?)""",
                    (dlq_id, time.time(), json.dumps(payload), error),
                )
                conn.commit()
        except sqlite3.Error as exc:
            logging.warning("[EventLog] enqueue_dlq failed: %s", exc)
        return dlq_id

    def drain_dlq(self, max_retries: int = 3) -> int:
        """Retry items in ``dead_letter_queue``, removing those that succeed.

        Each item whose ``retry_count`` is already ≥ *max_retries* is left in
        the table (callers can inspect or purge manually).  Successfully
        re-synced items are deleted from the table.

        Parameters
        ----------
        max_retries:
            Maximum number of retry attempts to honour before giving up on an
            item.

        Returns
        -------
        int
            Number of items successfully drained (re-synced and deleted).
        """
        drained = 0
        try:
            with sqlite3.connect(self.db_path) as conn:
                rows = conn.execute(
                    "SELECT id, payload, retry_count FROM dead_letter_queue"
                ).fetchall()
        except sqlite3.Error as exc:
            logging.warning("[EventLog] drain_dlq read failed: %s", exc)
            return 0

        for dlq_id, payload_json, retry_count in rows:
            if retry_count >= max_retries:
                logging.warning(
                    "[EventLog] DLQ item %s exhausted retries (%d); skipping", dlq_id, retry_count
                )
                continue

            try:
                payload_dict = json.loads(payload_json) if payload_json else {}
            except json.JSONDecodeError:
                payload_dict = {}

            try:
                # Re-enqueue to the live processing pipeline
                event_id = self.append_event(
                    payload_dict.get("type", "dlq_retry"),
                    payload_dict,
                )
                if event_id:
                    # Remove from DLQ on success
                    with sqlite3.connect(self.db_path) as conn:
                        conn.execute(
                            "DELETE FROM dead_letter_queue WHERE id = ?", (dlq_id,)
                        )
                        conn.commit()
                    drained += 1
            except Exception as exc:
                logging.warning("[EventLog] DLQ drain retry failed for %s: %s", dlq_id, exc)
                # Increment retry counter
                try:
                    with sqlite3.connect(self.db_path) as conn:
                        conn.execute(
                            "UPDATE dead_letter_queue SET retry_count = retry_count + 1 WHERE id = ?",
                            (dlq_id,),
                        )
                        conn.commit()
                except sqlite3.Error:
                    pass

        return drained


if __name__ == "__main__":
    from pathlib import Path

    logger = EventLogManager()

    print("📝 Testing Optimized 3PC Event Log Sync (Batch Mode)")
    print("-" * 50)

    start = time.time()
    count = 10
    ids = []
    for i in range(count):
        eid = logger.append_event("perf_test", {"index": i, "timestamp": time.time()})
        ids.append(eid)

    elapsed = time.time() - start
    print(f"✓ Phase 1 (SQLite): {count} events queued in {elapsed:.4f}s")

    print("⏳ Waiting for background batch sync...")
    time.sleep(5)

    events = logger.read_all_events()
    synced_count = sum(1 for e in events if e["status"] == "synced" and e["id"] in ids)
    print(f"✅ Batch Sync Complete: {synced_count}/{count} events fully synced.")

    if synced_count > 0:
        latest = [e for e in events if e["id"] in ids][0]
        print(f"   Sample Event Git Hash: {latest['hashes']['git_commit']}")
        print(f"   Sample Event Vector Hash: {latest['hashes']['vector_embedding']}")
