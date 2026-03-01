"""
🧠 VectorStoreManager (Ring 2) — 语义内存管理器
负责基于 SQLite 的向量持久化、增量校验与检索加速。
遵循 RFC-028。
"""

import json
import logging
import sqlite3
import struct
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

class VectorStoreManager:
    def __init__(self, db_path: Path):
        self.db_path = db_path
        self._conn = None
        self._init_db()

    def _get_conn(self):
        """保持持久连接以提升性能."""
        if self._conn is None:
            self._conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
        return self._conn

    def close(self):
        if self._conn:
            self._conn.close()
            self._conn = None

    def _init_db(self):
        """确保表结构完整."""
        conn = self._get_conn()
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS embeddings (
                path TEXT PRIMARY KEY,
                content_hash TEXT NOT NULL,
                vector BLOB NOT NULL,
                metadata TEXT,
                usage_stats TEXT,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_embeddings_hash ON embeddings(content_hash)")
        conn.commit()

    def _vector_to_blob(self, vector: list[float]) -> bytes:
        """将浮点数组转换为紧凑的二进制 BLOB (使用 double 保证精度)."""
        return struct.pack(f"{len(vector)}d", *vector)

    def _blob_to_vector(self, blob: bytes) -> list[float]:
        """将二进制 BLOB 还原为浮点数组."""
        n = len(blob) // 8
        return list(struct.unpack(f"{n}d", blob))

    def upsert(self, path: str, content_hash: str, vector: list[float], metadata: dict[str, Any]):
        """插入或更新向量记录."""
        vector_blob = self._vector_to_blob(vector)
        metadata_json = json.dumps(metadata, ensure_ascii=False)
        usage_stats = json.dumps({"access_count": 0, "last_hit": None})

        conn = self._get_conn()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO embeddings (path, content_hash, vector, metadata, usage_stats, updated_at)
                VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(path) DO UPDATE SET
                    content_hash = excluded.content_hash,
                    vector = excluded.vector,
                    metadata = excluded.metadata,
                    updated_at = CURRENT_TIMESTAMP
            """, (path, content_hash, vector_blob, metadata_json, usage_stats))
            conn.commit()
        except Exception as e:
            logger.error(f"Failed to upsert vector for {path}: {e}")

    def get_by_path(self, path: str) -> dict[str, Any] | None:
        """根据路径获取向量数据."""
        conn = self._get_conn()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM embeddings WHERE path = ?", (path,))
        row = cursor.fetchone()

        if row:
            # 更新访问统计 (异步建议，此处同步)
            self._increment_access(path)
            return {
                "path": row["path"],
                "content_hash": row["content_hash"],
                "vector": self._blob_to_vector(row["vector"]),
                "metadata": json.loads(row["metadata"] or "{}"),
                "updated_at": row["updated_at"]
            }
        return None

    def get_all_vectors(self) -> dict[str, list[float]]:
        """全量加载向量用于内存计算 (检索加速)."""
        conn = self._get_conn()
        cursor = conn.cursor()
        cursor.execute("SELECT path, vector FROM embeddings")
        rows = cursor.fetchall()

        return {r[0]: self._blob_to_vector(r[1]) for r in rows}

    def _increment_access(self, path: str):
        """原子化增加访问计数."""
        conn = self._get_conn()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE embeddings SET
                usage_stats = json_set(COALESCE(usage_stats, '{}'), '$.access_count',
                    COALESCE(json_extract(usage_stats, '$.access_count'), 0) + 1,
                    '$.last_hit', CURRENT_TIMESTAMP)
            WHERE path = ?
        """, (path,))
        conn.commit()

    def get_hash_map(self) -> dict[str, str]:
        """获取路径到 Hash 的映射，用于增量索引对比."""
        conn = self._get_conn()
        cursor = conn.cursor()
        cursor.execute("SELECT path, content_hash FROM embeddings")
        rows = cursor.fetchall()
        return {r[0]: r[1] for r in rows}
