"""
🧠 SemanticSovereigntyEngine (Ring 2) — 100% 离线语义主权引擎
负责本地模型交互、向量计算与 RFC-027 向量缓存。
使用 urllib 替代 requests 以减少核心依赖。
"""

import hashlib
import json
import os
import urllib.error
import urllib.request
from pathlib import Path

# RFC-028 Integration
try:
    from vector_migrator import JsonToSqliteMigrator
    from vector_storage import VectorStoreManager
except ImportError:
    # 路径对齐
    import sys
    sys.path.append(str(Path(__file__).resolve().parent.parent / "memory"))
    from vector_migrator import JsonToSqliteMigrator
    from vector_storage import VectorStoreManager

class SemanticSovereigntyEngine:
    """
    100% Offline Semantic Sovereignty (Track 6).
    Now with RFC-028 SQLite Vector Memory.
    """

    def __init__(self, model_name: str = "bge-m3", root_dir: Path | None = None):
        self.model_name = model_name
        self.ollama_url = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
        self.root_dir = root_dir or Path(__file__).resolve().parent.parent.parent.parent

        # RFC-028: SQLite Storage Layer
        self.db_path = self.root_dir / "HIVE_CORE.db"
        self.store = VectorStoreManager(self.db_path)
        self.migrator = JsonToSqliteMigrator(self.root_dir)

        # In-memory session cache for super-fast lookups during single query
        self._session_vectors = {}
        self._legacy_json = {} # Only loaded if migration needed

    def get_embedding(self, text: str, path: str | None = None, use_cache: bool = True) -> list[float]:
        """Fetches embedding vector, using SQLite cache if enabled."""
        if not text:
            return []

        # Create hash for identification
        content_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()

        # 1. Session Cache hit (FASTEST)
        if use_cache and content_hash in self._session_vectors:
            return self._session_vectors[content_hash]

        # 2. SQLite Cache hit (FAST)
        if use_cache and path:
            stored = self.store.get_by_path(path)
            if stored and stored["content_hash"] == content_hash:
                self._session_vectors[content_hash] = stored["vector"]
                return stored["vector"]

        # 3. Legacy JSON Fallback (MIGRATION BRIDGE)
        if use_cache:
            if not self._legacy_json:
                self._legacy_json = self.migrator.load_legacy_json()

            if content_hash in self._legacy_json:
                vector = self._legacy_json[content_hash]["vector"]
                # Auto-upgrade to SQLite if path is known
                if path:
                    self.store.upsert(path, content_hash, vector, {"title": text[:50]})
                self._session_vectors[content_hash] = vector
                return vector

        # 4. Call Ollama (COLD START / CHANGE)
        try:
            url = f"{self.ollama_url}/api/embeddings"
            data = json.dumps({
                "model": self.model_name,
                "prompt": text
            }).encode("utf-8")

            req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'})
            with urllib.request.urlopen(req, timeout=15) as response:
                if response.status == 200:
                    result = json.loads(response.read().decode("utf-8"))
                    vector = result["embedding"]

                    # Store in SQLite
                    if path:
                        self.store.upsert(path, content_hash, vector, {"title": text[:50]})

                    self._session_vectors[content_hash] = vector
                    return vector
        except Exception as e:
            print(f"[Semantic] Local model error ({self.model_name}): {e}")
            return [0.0] * 1024

    def load_all_vectors(self) -> dict[str, list[float]]:
        """RFC-028: Fast batch load for hybrid retrieval."""
        return self.store.get_all_vectors()

    def sync_cache(self):
        """Deprecated in RFC-028: SQLite is auto-persisted."""
        pass

    def cosine_similarity(self, vec_a: list[float], vec_b: list[float]) -> float:
        """Calculates similarity between two vectors."""
        if not vec_a or not vec_b or len(vec_a) != len(vec_b):
            return 0.0

        import math
        dot_product = sum(a * b for a, b in zip(vec_a, vec_b, strict=False))
        norm_a = math.sqrt(sum(a * a for a in vec_a))
        norm_b = math.sqrt(sum(b * b for b in vec_b))

        if norm_a == 0 or norm_b == 0:
            return 0.0

        return dot_product / (norm_a * norm_b)

if __name__ == "__main__":
    # Quick test
    engine = SemanticSovereigntyEngine()
    test_text = "SharedBrain Sovereign Identity"
    vec = engine.get_embedding(test_text)
    print(f"Text: {test_text}")
    print(f"Vector Dim: {len(vec)}")
    print(f"Sample: {vec[:5]}")
