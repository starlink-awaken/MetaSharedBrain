"""
EmbeddingWorker — Local sentence-transformer embedding pipeline
===============================================================
Provides async text-to-vector conversion for the MemoryGateway.

Uses: sentence-transformers/paraphrase-multilingual-mpnet-base-v2
- Supports Chinese + English
- 768-dim vectors, runs locally (no API cost, no data leakage)
- ~100ms/sentence on CPU

Install: pip install sentence-transformers
"""
from __future__ import annotations

import json
import logging
import queue
import sqlite3
import threading
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent.parent
EMBEDDINGS_DB = ROOT_DIR / "07-memory/03-vector/embeddings.sqlite"
MODEL_NAME = "paraphrase-multilingual-mpnet-base-v2"

_model = None
_model_lock = threading.Lock()


def _load_model():
    """Lazy-load sentence-transformers model (first call only)."""
    global _model
    if _model is not None:
        return _model
    with _model_lock:
        if _model is not None:
            return _model
        try:
            from sentence_transformers import SentenceTransformer
            logger.info("[EmbeddingWorker] Loading model %s ...", MODEL_NAME)
            _model = SentenceTransformer(MODEL_NAME)
            logger.info("[EmbeddingWorker] Model loaded ✓")
        except ImportError:
            logger.warning(
                "[EmbeddingWorker] sentence-transformers not installed. "
                "Run: pip install sentence-transformers"
            )
            _model = None
    return _model


def embed_text(text: str) -> list[float] | None:
    """
    Embed a single text string.
    Returns 768-dim float list, or None if model unavailable.
    """
    model = _load_model()
    if model is None:
        return None
    try:
        vec = model.encode(text[:512], normalize_embeddings=True)
        return vec.tolist()
    except Exception as e:
        logger.warning("[EmbeddingWorker] embed_text failed: %s", e)
        return None


def embed_batch(texts: list[str]) -> list[list[float] | None]:
    """Embed a batch of texts efficiently."""
    model = _load_model()
    if model is None:
        return [None] * len(texts)
    try:
        truncated = [t[:512] for t in texts]
        vecs = model.encode(truncated, normalize_embeddings=True, batch_size=32)
        return [v.tolist() for v in vecs]
    except Exception as e:
        logger.warning("[EmbeddingWorker] embed_batch failed: %s", e)
        return [None] * len(texts)


# ------------------------------------------------------------------
# Async embedding queue (non-blocking write path)
# ------------------------------------------------------------------

class EmbeddingWorker:
    """
    Background worker that processes an embedding queue.
    Wires into EventLog's batch processing pipeline.
    """

    def __init__(self, db_path: Path | None = None):
        self.db_path = db_path or EMBEDDINGS_DB
        self._queue: queue.Queue = queue.Queue(maxsize=500)
        self._thread: threading.Thread | None = None
        self._running = False
        self._init_db()

    def _init_db(self):
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(str(self.db_path)) as conn:
            # Use same schema as VectorStoreManager (vector_storage.py) for compatibility
            conn.execute("""
                CREATE TABLE IF NOT EXISTS embeddings (
                    path TEXT PRIMARY KEY,
                    content_hash TEXT NOT NULL,
                    vector BLOB NOT NULL,
                    metadata TEXT,
                    usage_stats TEXT,
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.execute("CREATE INDEX IF NOT EXISTS idx_embeddings_hash ON embeddings(content_hash)")

    def start(self):
        """Start the background embedding thread."""
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(target=self._run, daemon=True, name="EmbeddingWorker")
        self._thread.start()
        logger.info("[EmbeddingWorker] Background thread started")

    def stop(self):
        self._running = False
        if self._thread:
            self._thread.join(timeout=5)

    def enqueue(self, path: str, text: str, metadata: dict[str, Any] | None = None):
        """Non-blocking: add text to embedding queue."""
        try:
            self._queue.put_nowait({"path": path, "text": text, "meta": metadata or {}})
        except queue.Full:
            logger.debug("[EmbeddingWorker] Queue full, dropping: %s", path)

    def _run(self):
        """Worker loop: drain queue in batches."""
        while self._running:
            batch = []
            try:
                item = self._queue.get(timeout=2.0)
                batch.append(item)
                # Drain up to 16 more items
                for _ in range(15):
                    try:
                        batch.append(self._queue.get_nowait())
                    except queue.Empty:
                        break
            except queue.Empty:
                continue

            self._process_batch(batch)

    def _process_batch(self, batch: list[dict]):
        """Embed and store a batch of items."""
        import hashlib
        import struct

        texts = [item["text"] for item in batch]
        vecs = embed_batch(texts)

        with sqlite3.connect(str(self.db_path)) as conn:
            for item, vec in zip(batch, vecs, strict=False):
                if vec is None:
                    continue
                content_hash = hashlib.sha256(item["text"].encode()).hexdigest()
                # Use double precision (8 bytes/float) — matches VectorStoreManager
                blob = struct.pack(f"{len(vec)}d", *vec)
                conn.execute(
                    """INSERT OR REPLACE INTO embeddings
                       (path, content_hash, vector, metadata, updated_at)
                       VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)""",
                    (item["path"], content_hash, blob,
                     json.dumps(item["meta"], ensure_ascii=False)),
                )
        logger.debug("[EmbeddingWorker] Indexed %d items", len([v for v in vecs if v]))

    def index_file(self, file_path: Path, root_dir: Path | None = None) -> bool:
        """Immediately index a single file (blocking)."""
        try:
            content = file_path.read_text(encoding="utf-8")
            rel = str(file_path.relative_to(root_dir)) if root_dir else str(file_path)
            vec = embed_text(content[:1000])  # Use first 1000 chars as summary
            if vec is None:
                return False
            import hashlib
            import struct
            content_hash = hashlib.sha256(content.encode()).hexdigest()
            blob = struct.pack(f"{len(vec)}d", *vec)  # double precision
            with sqlite3.connect(str(self.db_path)) as conn:
                conn.execute(
                    "INSERT OR REPLACE INTO embeddings "
                    "(path, content_hash, vector, updated_at) VALUES (?,?,?,CURRENT_TIMESTAMP)",
                    (rel, content_hash, blob),
                )
            return True
        except Exception as e:
            logger.warning("[EmbeddingWorker] index_file failed %s: %s", file_path, e)
            return False

    def bulk_index(self, root_dir: Path, extensions: tuple = (".md", ".qmd")) -> int:
        """
        Index all knowledge files in root_dir.
        Returns count of successfully indexed files.
        """
        search_dirs = [
            root_dir / "07-memory/05-knowledge",
            root_dir / "07-memory/07-memrl",
            root_dir / "07-memory/11-qmd",
        ]
        count = 0
        for d in search_dirs:
            if not d.exists():
                continue
            for ext in extensions:
                for fp in d.rglob(f"*{ext}"):
                    if self.index_file(fp, root_dir):
                        count += 1
        logger.info("[EmbeddingWorker] Bulk indexed %d files", count)
        return count

    def get_vector(self, path: str) -> list[float] | None:
        """Retrieve stored vector for a path."""
        import struct
        with sqlite3.connect(str(self.db_path)) as conn:
            row = conn.execute("SELECT vector FROM embeddings WHERE path=?", (path,)).fetchone()
        if not row:
            return None
        n = len(row[0]) // 8  # double precision: 8 bytes per float
        return list(struct.unpack(f"{n}d", row[0]))


# ------------------------------------------------------------------
# CLI entry point
# ------------------------------------------------------------------

if __name__ == "__main__":
    import sys
    logging.basicConfig(level=logging.INFO)
    worker = EmbeddingWorker()
    if "--bulk" in sys.argv:
        n = worker.bulk_index(ROOT_DIR)
        print(f"✅ Indexed {n} files into {EMBEDDINGS_DB}")
    elif "--test" in sys.argv:
        vec = embed_text("测试文本：SharedBrain 记忆体系")
        if vec:
            print(f"✅ Embedding test OK: {len(vec)}-dim vector")
        else:
            print("❌ sentence-transformers not available")
