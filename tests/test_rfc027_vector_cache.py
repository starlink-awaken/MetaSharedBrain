"""
RFC-027: Semantic Vector Cache Bug Fix — Test Suite

Verifies that SemanticEngine.get_embedding() correctly caches query vectors
in the session cache (in-memory) and SQLite, so repeated calls to the same
text do NOT trigger redundant Ollama network calls.
"""

import hashlib
import json
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

# ---------------------------------------------------------------------------
# Minimal stubs for store / migrator so SemanticEngine can be instantiated
# without a real HIVE_CORE.db on disk.
# ---------------------------------------------------------------------------

class _FakeStore:
    """In-memory stand-in for EmbeddingStore."""

    def __init__(self):
        self._data: dict[str, dict] = {}  # keyed by path

    def get_by_path(self, path: str):
        return self._data.get(path)

    def upsert(self, path: str, content_hash: str, vector: list, meta: dict):
        self._data[path] = {"content_hash": content_hash, "vector": vector, "meta": meta}

    def get_all_vectors(self) -> dict:
        return {p: v["vector"] for p, v in self._data.items()}


class _FakeMigrator:
    def load_legacy_json(self) -> dict:
        return {}


# ---------------------------------------------------------------------------
# Helper — build a SemanticEngine with injected fakes (no real DB/Ollama)
# ---------------------------------------------------------------------------

def _make_engine():
    """Return a SemanticSovereigntyEngine whose store and migrator are fakes."""
    import sys
    cortex_path = str(Path(__file__).parent.parent / "08-infrastructure" / "02-systems" / "cortex")
    sys.path.insert(0, cortex_path)

    # Stub heavyweight import-time dependencies so the module loads without a
    # real database or the sibling packages.
    import types
    fake_vs = types.ModuleType("vector_storage")
    fake_vs.VectorStoreManager = MagicMock  # __init__ not called via __new__
    fake_vm = types.ModuleType("vector_migrator")
    fake_vm.JsonToSqliteMigrator = MagicMock
    sys.modules.setdefault("vector_storage", fake_vs)
    sys.modules.setdefault("vector_migrator", fake_vm)

    from semantic_engine import SemanticSovereigntyEngine  # noqa: PLC0415

    engine = SemanticSovereigntyEngine.__new__(SemanticSovereigntyEngine)
    engine.ollama_url = "http://localhost:11434"
    engine.model_name = "nomic-embed-text"
    engine.store = _FakeStore()
    engine.migrator = _FakeMigrator()
    engine._session_vectors = {}
    engine._legacy_json = {}
    return engine


# ---------------------------------------------------------------------------
# Test cases
# ---------------------------------------------------------------------------

_FAKE_VECTOR = [0.1, 0.2, 0.3, 0.4]


class TestVectorCacheHit(unittest.TestCase):
    """Core RFC-027 regression: same query must not trigger two Ollama calls."""

    def _mock_urlopen(self):
        """Return a context-manager mock that yields a valid embedding response."""
        response = MagicMock()
        response.status = 200
        response.read.return_value = json.dumps({"embedding": _FAKE_VECTOR}).encode()
        cm = MagicMock()
        cm.__enter__ = MagicMock(return_value=response)
        cm.__exit__ = MagicMock(return_value=False)
        return cm

    def test_second_call_uses_session_cache_no_ollama(self):
        """
        Given: get_embedding("test query") is called with use_cache=True
        When:  the same text is requested a second time
        Then:  Ollama (urllib.request.urlopen) is called exactly once — the
               second result comes from the in-memory session cache.
        """
        engine = _make_engine()

        with patch("urllib.request.urlopen", return_value=self._mock_urlopen()) as mock_open:
            first = engine.get_embedding("test query", use_cache=True)
            second = engine.get_embedding("test query", use_cache=True)

        self.assertEqual(first, _FAKE_VECTOR, "First call should return Ollama result")
        self.assertEqual(second, _FAKE_VECTOR, "Second call should return cached result")
        mock_open.assert_called_once_with(
            unittest.mock.ANY, timeout=15
        )  # Ollama hit exactly once

    def test_use_cache_false_bypasses_session_cache(self):
        """
        Guard test: use_cache=False must still bypass the session cache,
        confirming the old (buggy) behaviour when explicitly requested.
        """
        engine = _make_engine()

        with patch("urllib.request.urlopen", return_value=self._mock_urlopen()) as mock_open:
            engine.get_embedding("test query", use_cache=True)   # prime the cache
            engine.get_embedding("test query", use_cache=False)  # must bypass

        self.assertEqual(mock_open.call_count, 2, "use_cache=False must re-call Ollama")

    def test_different_texts_each_call_ollama(self):
        """Different query strings each require a fresh Ollama embedding."""
        engine = _make_engine()

        with patch("urllib.request.urlopen", return_value=self._mock_urlopen()) as mock_open:
            engine.get_embedding("alpha query", use_cache=True)
            engine.get_embedding("beta query",  use_cache=True)

        self.assertEqual(mock_open.call_count, 2)

    def test_session_cache_keyed_by_sha256(self):
        """Internal: session_vectors dict uses the SHA-256 of the text as key."""
        engine = _make_engine()
        text = "cache key test"
        expected_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()

        with patch("urllib.request.urlopen", return_value=self._mock_urlopen()):
            engine.get_embedding(text, use_cache=True)

        self.assertIn(expected_hash, engine._session_vectors)
        self.assertEqual(engine._session_vectors[expected_hash], _FAKE_VECTOR)

    def test_sqlite_cache_hit_path(self):
        """
        When a path is supplied and the store already has a matching hash,
        Ollama must not be called at all.
        """
        engine = _make_engine()
        text = "stored document content"
        content_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()
        path = "some/doc.md"

        # Pre-seed the fake store (simulates a previously cached document)
        engine.store.upsert(path, content_hash, _FAKE_VECTOR, {})

        with patch("urllib.request.urlopen") as mock_open:
            result = engine.get_embedding(text, path=path, use_cache=True)

        mock_open.assert_not_called()
        self.assertEqual(result, _FAKE_VECTOR)

    def test_empty_text_returns_empty_list(self):
        """Edge case: empty string must return [] without touching Ollama."""
        engine = _make_engine()

        with patch("urllib.request.urlopen") as mock_open:
            result = engine.get_embedding("", use_cache=True)

        mock_open.assert_not_called()
        self.assertEqual(result, [])


if __name__ == "__main__":
    unittest.main()
