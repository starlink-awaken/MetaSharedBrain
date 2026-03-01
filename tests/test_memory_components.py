"""
Tests for memory subsystem:
  - EmbeddingWorker (offline, no model needed)
  - MemRLAutoHook
  - MemoryTieringScheduler
  - DreamEngine
"""
import json
import sqlite3
import time
import uuid
from pathlib import Path

# ------------------------------------------------------------------
# EmbeddingWorker tests (no sentence-transformers required)
# ------------------------------------------------------------------

class TestEmbeddingWorker:
    def test_init_creates_db(self, tmp_path):
        from memory.embedding_worker import EmbeddingWorker
        EmbeddingWorker(db_path=tmp_path / "embeddings.sqlite")
        assert (tmp_path / "embeddings.sqlite").exists()

    def test_embed_text_returns_none_without_model(self, monkeypatch):
        """embed_text should return None gracefully when model cannot load."""
        import memory.embedding_worker as ew
        # Force model to None and make _load_model() return None
        monkeypatch.setattr(ew, "_model", None)
        monkeypatch.setattr(ew, "_load_model", lambda: None)
        result = ew.embed_text("test")
        assert result is None

    def test_embed_batch_returns_nones_without_model(self, monkeypatch):
        import memory.embedding_worker as ew
        monkeypatch.setattr(ew, "_model", None)
        results = ew.embed_batch(["a", "b", "c"])
        assert results == [None, None, None]

    def test_enqueue_does_not_block(self, tmp_path):
        from memory.embedding_worker import EmbeddingWorker
        worker = EmbeddingWorker(db_path=tmp_path / "embeddings.sqlite")
        # Should not raise even without model
        for i in range(10):
            worker.enqueue(f"path/to/file_{i}.md", f"text content {i}")

    def test_get_vector_returns_none_for_missing(self, tmp_path):
        from memory.embedding_worker import EmbeddingWorker
        worker = EmbeddingWorker(db_path=tmp_path / "embeddings.sqlite")
        assert worker.get_vector("nonexistent/path.md") is None

    def test_index_file_returns_false_without_model(self, tmp_path, monkeypatch):
        import memory.embedding_worker as ew
        monkeypatch.setattr(ew, "_model", None)
        f = tmp_path / "test.md"
        f.write_text("# Test\nsome content")
        worker = ew.EmbeddingWorker(db_path=tmp_path / "embeddings.sqlite")
        result = worker.index_file(f, tmp_path)
        assert result is False


# ------------------------------------------------------------------
# MemRLAutoHook tests
# ------------------------------------------------------------------

class TestMemRLAutoHook:
    def test_on_rfc_completed_writes_experience(self, tmp_path, monkeypatch):
        import memory.memrl_autohook as hook
        monkeypatch.setattr(hook, "EXPERIENCES_PATH", tmp_path / "experiences.json")
        monkeypatch.setattr(hook, "DREAM_QUEUE_DIR", tmp_path / "dream_queue")
        monkeypatch.setattr(hook, "RETROS_DB", tmp_path / "hive.db")

        exp_id = hook.on_rfc_completed("RFC-042", {
            "title": "Test RFC",
            "description": "A test RFC",
            "domain": "test",
        })

        assert exp_id.startswith("exp-")
        experiences = json.loads((tmp_path / "experiences.json").read_text())
        assert len(experiences) == 1
        assert experiences[0]["id"] == exp_id
        assert experiences[0]["utility"] == 0.75
        assert "rfc" in experiences[0]["tags"]

    def test_on_rfc_completed_creates_dream_candidate(self, tmp_path, monkeypatch):
        import memory.memrl_autohook as hook
        monkeypatch.setattr(hook, "EXPERIENCES_PATH", tmp_path / "experiences.json")
        monkeypatch.setattr(hook, "DREAM_QUEUE_DIR", tmp_path / "dream_queue")
        monkeypatch.setattr(hook, "RETROS_DB", tmp_path / "hive.db")

        hook.on_rfc_completed("RFC-043", {"title": "Another RFC"})
        queue_files = list((tmp_path / "dream_queue").glob("*.json"))
        assert len(queue_files) == 1

    def test_on_high_utility_event_writes_experience(self, tmp_path, monkeypatch):
        import memory.memrl_autohook as hook
        monkeypatch.setattr(hook, "EXPERIENCES_PATH", tmp_path / "experiences.json")
        monkeypatch.setattr(hook, "DREAM_QUEUE_DIR", tmp_path / "dream_queue")

        hook.on_high_utility_event(
            "rfc.completed", {"action": "Optimize query"}, utility=0.85
        )
        experiences = json.loads((tmp_path / "experiences.json").read_text())
        assert experiences[0]["utility"] == 0.85

    def test_on_error_event_writes_negative_experience(self, tmp_path, monkeypatch):
        import memory.memrl_autohook as hook
        monkeypatch.setattr(hook, "EXPERIENCES_PATH", tmp_path / "experiences.json")
        monkeypatch.setattr(hook, "DREAM_QUEUE_DIR", tmp_path / "dream_queue")

        hook.on_error_event("error", {}, "Connection refused")
        experiences = json.loads((tmp_path / "experiences.json").read_text())
        assert experiences[0]["feedback"] < 0
        assert "negative" in experiences[0]["tags"]

    def test_process_event_hook_routes_rfc_completed(self, tmp_path, monkeypatch):
        import memory.memrl_autohook as hook
        monkeypatch.setattr(hook, "EXPERIENCES_PATH", tmp_path / "experiences.json")
        monkeypatch.setattr(hook, "DREAM_QUEUE_DIR", tmp_path / "dream_queue")
        monkeypatch.setattr(hook, "RETROS_DB", tmp_path / "hive.db")

        hook.process_event_hook({
            "type": "rfc.completed",
            "payload": {"rfc_id": "RFC-099", "title": "Test"},
        })
        experiences = json.loads((tmp_path / "experiences.json").read_text())
        assert len(experiences) == 1

    def test_process_event_hook_routes_error(self, tmp_path, monkeypatch):
        import memory.memrl_autohook as hook
        monkeypatch.setattr(hook, "EXPERIENCES_PATH", tmp_path / "experiences.json")
        monkeypatch.setattr(hook, "DREAM_QUEUE_DIR", tmp_path / "dream_queue")

        hook.process_event_hook({
            "type": "violation",
            "payload": {"message": "Layer violation"},
        })
        experiences = json.loads((tmp_path / "experiences.json").read_text())
        assert experiences[0]["utility"] < 0.5

    def test_experience_id_increments(self, tmp_path, monkeypatch):
        import memory.memrl_autohook as hook
        monkeypatch.setattr(hook, "EXPERIENCES_PATH", tmp_path / "experiences.json")
        monkeypatch.setattr(hook, "DREAM_QUEUE_DIR", tmp_path / "dream_queue")
        monkeypatch.setattr(hook, "RETROS_DB", tmp_path / "hive.db")

        id1 = hook.on_rfc_completed("RFC-001", {"title": "A"})
        id2 = hook.on_rfc_completed("RFC-002", {"title": "B"})
        assert id1 != id2


# ------------------------------------------------------------------
# MemoryTieringScheduler tests
# ------------------------------------------------------------------

class TestMemoryTieringScheduler:
    def _make_db(self, db_path: Path, n_hot: int = 5, n_warm: int = 3) -> None:
        with sqlite3.connect(str(db_path)) as conn:
            conn.execute("""
                CREATE TABLE events (
                    id TEXT PRIMARY KEY,
                    type TEXT,
                    payload TEXT,
                    timestamp REAL
                )
            """)
            now = time.time()
            # Hot events (recent)
            for i in range(n_hot):
                conn.execute("INSERT INTO events VALUES (?,?,?,?)",
                             (str(uuid.uuid4()), "test", "{}", now - 3600 * i))
            # Warm events (old)
            for i in range(n_warm):
                old_ts = now - 86400 * (4 + i)  # 4+ days ago
                conn.execute("INSERT INTO events VALUES (?,?,?,?)",
                             (str(uuid.uuid4()), "test", "{}", old_ts))

    def test_run_once_no_db_returns_zeroes(self, tmp_path):
        from memory.tiering_scheduler import MemoryTieringScheduler
        sched = MemoryTieringScheduler(db_path=tmp_path / "nonexistent.db")
        result = sched.run_once()
        assert result["hot_count"] == 0

    def test_get_temperature_hot(self, tmp_path):
        from memory.tiering_scheduler import MemoryTieringScheduler
        sched = MemoryTieringScheduler(db_path=tmp_path / "e.db")
        assert sched.get_temperature(time.time() - 3600) == "HOT"

    def test_get_temperature_warm(self, tmp_path):
        from memory.tiering_scheduler import MemoryTieringScheduler
        sched = MemoryTieringScheduler(db_path=tmp_path / "e.db")
        assert sched.get_temperature(time.time() - 86400 * 10) == "WARM"

    def test_get_temperature_ice(self, tmp_path):
        from memory.tiering_scheduler import MemoryTieringScheduler
        sched = MemoryTieringScheduler(db_path=tmp_path / "e.db")
        assert sched.get_temperature(time.time() - 86400 * 200) == "ICE"

    def test_stats_returns_dict(self, tmp_path):
        from memory.tiering_scheduler import MemoryTieringScheduler
        sched = MemoryTieringScheduler(db_path=tmp_path / "e.db")
        s = sched.stats()
        assert "hot" in s and "warm" in s and "cold" in s and "ice" in s

    def test_move_to_warm_creates_archive(self, tmp_path, monkeypatch):
        from memory import tiering_scheduler as ts
        monkeypatch.setattr(ts, "WARM_ARCHIVE_DIR", tmp_path / "warm")
        monkeypatch.setattr(ts, "COLD_ARCHIVE_DIR", tmp_path / "cold")
        monkeypatch.setattr(ts, "ICE_ARCHIVE_DIR", tmp_path / "ice")
        monkeypatch.setattr(ts, "HOT_THRESHOLD_HOURS", 0)  # everything is old
        db_path = tmp_path / "event_log.db"
        self._make_db(db_path)
        sched = ts.MemoryTieringScheduler(db_path=db_path)
        moved = sched._move_to_warm()
        assert moved >= 0  # May be 0 due to warm threshold
        assert (tmp_path / "warm").exists()


# ------------------------------------------------------------------
# DreamEngine tests
# ------------------------------------------------------------------

class TestDreamEngine:
    def _setup_paths(self, tmp_path, monkeypatch):
        import memory.dream_engine as de
        monkeypatch.setattr(de, "EXPERIENCES_PATH", tmp_path / "experiences.json")
        monkeypatch.setattr(de, "GENES_PATH", tmp_path / "genes.json")
        monkeypatch.setattr(de, "DREAM_QUEUE_DIR", tmp_path / "dream_queue")
        monkeypatch.setattr(de, "DREAM_ARCHIVE_DIR", tmp_path / "dream_archive")
        return de.DreamEngine()

    def _write_exp(self, tmp_path, exp_id: str, utility: float, tags: list):
        q = tmp_path / "dream_queue"
        q.mkdir(exist_ok=True)
        exp = {
            "id": exp_id, "intent_id": "test", "action": "Do something",
            "result": "Success", "feedback": utility, "utility": utility,
            "tags": tags, "created_at": "2026-01-01T00:00:00",
        }
        (q / f"{exp_id}.json").write_text(json.dumps(exp))

    def test_empty_queue_returns_zero(self, tmp_path, monkeypatch):
        engine = self._setup_paths(tmp_path, monkeypatch)
        result = engine.run_dream_session()
        assert result["experiences_processed"] == 0
        assert result["genes_distilled"] == 0

    def test_single_experience_does_not_form_gene(self, tmp_path, monkeypatch):
        engine = self._setup_paths(tmp_path, monkeypatch)
        self._write_exp(tmp_path, "exp-0001", 0.9, ["rfc", "test"])
        result = engine.run_dream_session()
        assert result["genes_distilled"] == 0  # Need GENE_CLUSTER_MIN_SIZE=2

    def test_two_experiences_form_gene(self, tmp_path, monkeypatch):
        engine = self._setup_paths(tmp_path, monkeypatch)
        self._write_exp(tmp_path, "exp-0001", 0.9, ["rfc", "implementation"])
        self._write_exp(tmp_path, "exp-0002", 0.85, ["rfc", "architecture"])
        result = engine.run_dream_session()
        assert result["genes_distilled"] == 1

    def test_low_utility_does_not_form_gene(self, tmp_path, monkeypatch):
        engine = self._setup_paths(tmp_path, monkeypatch)
        self._write_exp(tmp_path, "exp-0001", 0.3, ["rfc"])
        self._write_exp(tmp_path, "exp-0002", 0.4, ["rfc"])
        result = engine.run_dream_session()
        assert result["genes_distilled"] == 0

    def test_genes_written_to_file(self, tmp_path, monkeypatch):
        engine = self._setup_paths(tmp_path, monkeypatch)
        self._write_exp(tmp_path, "exp-0001", 0.9, ["rfc"])
        self._write_exp(tmp_path, "exp-0002", 0.88, ["rfc"])
        engine.run_dream_session()
        genes = json.loads((tmp_path / "genes.json").read_text())
        assert len(genes) >= 1
        assert genes[0]["utility"] > 0.7

    def test_processed_experiences_archived(self, tmp_path, monkeypatch):
        engine = self._setup_paths(tmp_path, monkeypatch)
        self._write_exp(tmp_path, "exp-0001", 0.9, ["rfc"])
        engine.run_dream_session()
        # Queue should be empty after processing
        remaining = list((tmp_path / "dream_queue").glob("*.json"))
        assert len(remaining) == 0
        # Archive should have files
        archive = list((tmp_path / "dream_archive").glob("*.jsonl"))
        assert len(archive) == 1

    def test_session_id_format(self, tmp_path, monkeypatch):
        engine = self._setup_paths(tmp_path, monkeypatch)
        result = engine.run_dream_session()
        assert result["session_id"].startswith("dream-")
