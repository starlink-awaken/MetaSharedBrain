"""
Tests for RFC-002 (Hybrid Incubation) + RFC-007 (Emotional Residuals) integration.

Covers the full birth → death → rebirth pipeline:
  calculate_entropy_seed → construct_hybrid_prompt (birth)
  on_agent_death → sanitize → extract_traits → store_residuals (death)
  load_residuals → construct_hybrid_prompt(residuals=...) (rebirth)
"""
import json
import os
import sqlite3
import tempfile

from cortex.gene_master import GeneMaster
from cortex.residual_extractor import ResidualExtractor

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_fresh_db() -> str:
    """Create a temp SQLite DB with the role_residuals schema, return its path."""
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    conn = sqlite3.connect(path)
    conn.execute("""
        CREATE TABLE role_residuals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role_class TEXT NOT NULL,
            agent_id TEXT,
            traits TEXT NOT NULL,
            created_at TEXT,
            session_id TEXT
        )
    """)
    conn.commit()
    conn.close()
    return path


# ---------------------------------------------------------------------------
# RFC-002: GeneMaster.calculate_entropy_seed
# ---------------------------------------------------------------------------

class TestCalculateEntropySeed:
    def test_returns_64_char_hex(self):
        seed = GeneMaster.calculate_entropy_seed("fp-abc", "epoch-123", "value-vec-xyz")
        assert len(seed) == 64
        assert all(c in "0123456789abcdef" for c in seed)

    def test_deterministic_same_inputs(self):
        seed1 = GeneMaster.calculate_entropy_seed("fp", "epoch", "vec")
        seed2 = GeneMaster.calculate_entropy_seed("fp", "epoch", "vec")
        assert seed1 == seed2

    def test_different_inputs_different_seeds(self):
        seed1 = GeneMaster.calculate_entropy_seed("fp-A", "epoch", "vec")
        seed2 = GeneMaster.calculate_entropy_seed("fp-B", "epoch", "vec")
        assert seed1 != seed2


# ---------------------------------------------------------------------------
# RFC-007: ResidualExtractor.extract_traits
# ---------------------------------------------------------------------------

class TestExtractTraits:
    def test_returns_list_of_three_strings(self):
        extractor = ResidualExtractor()
        transcript = "The agent helped debug a network routing issue efficiently."
        traits = extractor.extract_traits(transcript)
        assert isinstance(traits, list)
        assert len(traits) == 3
        assert all(isinstance(t, str) for t in traits)

    def test_sanitize_removes_pii(self):
        extractor = ResidualExtractor()
        raw = "User email was user@example.com and IP was 192.168.1.1"
        sanitized = extractor.sanitize_transcript(raw)
        assert "user@example.com" not in sanitized
        assert "192.168.1.1" not in sanitized
        assert "[EMAIL]" in sanitized
        assert "[IP]" in sanitized


# ---------------------------------------------------------------------------
# RFC-007: ResidualExtractor.store_residuals / GeneMaster.load_residuals
# ---------------------------------------------------------------------------

class TestStoreAndLoadResiduals:
    def test_store_residuals_writes_to_db(self):
        db_path = _make_fresh_db()
        try:
            extractor = ResidualExtractor()
            traits = ["Terse writing style", "Prefers bullet points", "Always cites sources"]
            extractor.store_residuals(db_path, "Architect", traits, agent_id="agent-42", session_id="sess-1")

            conn = sqlite3.connect(db_path)
            rows = conn.execute("SELECT role_class, agent_id, traits, session_id FROM role_residuals").fetchall()
            conn.close()

            assert len(rows) == 1
            role_class, agent_id, traits_json, session_id = rows[0]
            assert role_class == "Architect"
            assert agent_id == "agent-42"
            assert json.loads(traits_json) == traits
            assert session_id == "sess-1"
        finally:
            os.unlink(db_path)

    def test_load_residuals_reads_most_recent(self):
        db_path = _make_fresh_db()
        try:
            extractor = ResidualExtractor()
            older_traits = ["Old trait A", "Old trait B", "Old trait C"]
            newer_traits = ["New trait X", "New trait Y", "New trait Z"]
            extractor.store_residuals(db_path, "Engineer", older_traits, agent_id="v1")
            extractor.store_residuals(db_path, "Engineer", newer_traits, agent_id="v2")

            loaded = GeneMaster.load_residuals(db_path, "Engineer")
            assert loaded == newer_traits
        finally:
            os.unlink(db_path)

    def test_load_residuals_returns_empty_for_unknown_role(self):
        db_path = _make_fresh_db()
        try:
            result = GeneMaster.load_residuals(db_path, "NonExistentRole")
            assert result == []
        finally:
            os.unlink(db_path)


# ---------------------------------------------------------------------------
# RFC-007: ResidualExtractor.on_agent_death (full pipeline)
# ---------------------------------------------------------------------------

class TestOnAgentDeath:
    def test_on_agent_death_full_pipeline(self):
        db_path = _make_fresh_db()
        try:
            extractor = ResidualExtractor()
            transcript = "The agent resolved a memory leak. Contact me at admin@hive.ai or 10.0.0.1"
            traits = extractor.on_agent_death(
                transcript,
                role_class="SecurityAgent",
                db_path=db_path,
                agent_id="agent-007",
                session_id="sess-rfc007",
            )

            # Returns the extracted traits
            assert isinstance(traits, list)
            assert len(traits) == 3

            # Verify they were persisted
            loaded = GeneMaster.load_residuals(db_path, "SecurityAgent")
            assert loaded == traits
        finally:
            os.unlink(db_path)


# ---------------------------------------------------------------------------
# RFC-002: GeneMaster.construct_hybrid_prompt with residuals
# ---------------------------------------------------------------------------

class TestConstructHybridPromptWithResiduals:
    def test_prompt_includes_residuals_block(self):
        seed = GeneMaster.calculate_entropy_seed("fp", "epoch", "vec")
        residuals = ["Direct communication style", "Uses numbered lists", "Asks clarifying questions"]
        prompt = GeneMaster.construct_hybrid_prompt(
            role_class="Analyst",
            hard_logic="Verify all data before reporting.",
            soft_traits="Be concise.",
            entropy_seed=seed,
            residuals=residuals,
        )
        assert "[INHERITED_RESIDUALS]" in prompt
        for trait in residuals:
            assert trait in prompt
        assert "[HARD_LOGIC_70_PERCENT]" in prompt
        assert "[SOFT_TRAITS_30_PERCENT]" in prompt
        assert "Hard Logic ALWAYS overrides" in prompt

    def test_prompt_without_residuals_has_no_residual_block(self):
        seed = GeneMaster.calculate_entropy_seed("fp", "epoch", "vec")
        prompt = GeneMaster.construct_hybrid_prompt(
            role_class="Analyst",
            hard_logic="Verify all data before reporting.",
            soft_traits="Be concise.",
            entropy_seed=seed,
        )
        assert "[INHERITED_RESIDUALS]" not in prompt

    def test_full_birth_death_rebirth_cycle(self):
        """End-to-end: agent is born, dies, traits stored, next agent is born with residuals."""
        db_path = _make_fresh_db()
        try:
            # --- BIRTH (generation 1) ---
            seed_v1 = GeneMaster.calculate_entropy_seed("device-1", "t=0", "values-1")
            prompt_v1 = GeneMaster.construct_hybrid_prompt(
                role_class="Worker",
                hard_logic="Complete tasks accurately.",
                soft_traits="Be helpful.",
                entropy_seed=seed_v1,
            )
            assert "[INHERITED_RESIDUALS]" not in prompt_v1

            # --- DEATH ---
            extractor = ResidualExtractor()
            transcript = "Worked on data pipeline. Helped user debug their issue systematically."
            traits = extractor.on_agent_death(
                transcript,
                role_class="Worker",
                db_path=db_path,
                agent_id="worker-v1",
            )

            # --- REBIRTH (generation 2) ---
            residuals = GeneMaster.load_residuals(db_path, "Worker")
            assert residuals == traits

            seed_v2 = GeneMaster.calculate_entropy_seed("device-1", "t=1", "values-1")
            prompt_v2 = GeneMaster.construct_hybrid_prompt(
                role_class="Worker",
                hard_logic="Complete tasks accurately.",
                soft_traits="Be helpful.",
                entropy_seed=seed_v2,
                residuals=residuals,
            )
            assert "[INHERITED_RESIDUALS]" in prompt_v2
            for trait in residuals:
                assert trait in prompt_v2
        finally:
            os.unlink(db_path)
