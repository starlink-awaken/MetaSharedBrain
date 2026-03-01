"""
Tests for 10-support/01-scripts/schnorr_lite.py

Covers SchnorrLite.generate_proof() and verify_proof().
"""
import importlib.util
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "10-support" / "01-scripts"

_spec = importlib.util.spec_from_file_location("schnorr_lite_mod", SCRIPTS_DIR / "schnorr_lite.py")
_mod = importlib.util.module_from_spec(_spec)
sys.modules.setdefault("schnorr_lite_mod", _mod)
_spec.loader.exec_module(_mod)

SchnorrLite = _mod.SchnorrLite


class TestSchnorrLiteProof:
    def test_generate_proof_returns_hex_string(self):
        sl = SchnorrLite(secret_key="test-secret")
        proof = sl.generate_proof("agent-1", "intent-abc")
        assert isinstance(proof, str)
        assert len(proof) == 64  # SHA-256 hex digest

    def test_verify_proof_valid(self):
        sl = SchnorrLite(secret_key="my-secret")
        proof = sl.generate_proof("agent-42", "hash-xyz")
        assert sl.verify_proof("agent-42", "hash-xyz", proof) is True

    def test_verify_proof_wrong_agent_id(self):
        sl = SchnorrLite(secret_key="my-secret")
        proof = sl.generate_proof("agent-1", "intent-1")
        assert sl.verify_proof("agent-99", "intent-1", proof) is False

    def test_verify_proof_wrong_intent_hash(self):
        sl = SchnorrLite(secret_key="my-secret")
        proof = sl.generate_proof("agent-1", "intent-correct")
        assert sl.verify_proof("agent-1", "intent-wrong", proof) is False

    def test_verify_proof_wrong_key(self):
        sl1 = SchnorrLite(secret_key="key-A")
        sl2 = SchnorrLite(secret_key="key-B")
        proof = sl1.generate_proof("agent-1", "intent-1")
        assert sl2.verify_proof("agent-1", "intent-1", proof) is False

    def test_different_agents_get_different_proofs(self):
        sl = SchnorrLite(secret_key="shared-key")
        p1 = sl.generate_proof("agent-A", "intent-X")
        p2 = sl.generate_proof("agent-B", "intent-X")
        assert p1 != p2

    def test_different_intents_get_different_proofs(self):
        sl = SchnorrLite(secret_key="shared-key")
        p1 = sl.generate_proof("agent-A", "intent-1")
        p2 = sl.generate_proof("agent-A", "intent-2")
        assert p1 != p2

    def test_default_key_from_env(self, monkeypatch):
        monkeypatch.setenv("SHAREDBRAIN_SOVEREIGN_KEY", "env-secret")
        sl = SchnorrLite()
        assert sl.secret_key == "env-secret"

    def test_default_key_fallback(self, monkeypatch):
        monkeypatch.delenv("SHAREDBRAIN_SOVEREIGN_KEY", raising=False)
        sl = SchnorrLite()
        assert sl.secret_key == "dev-key-123"

    def test_deterministic_proof(self):
        """Same inputs always yield the same proof."""
        sl = SchnorrLite(secret_key="fixed")
        p1 = sl.generate_proof("a", "b")
        p2 = sl.generate_proof("a", "b")
        assert p1 == p2
