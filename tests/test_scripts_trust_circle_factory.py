"""
Tests for 10-support/01-scripts/trust_circle_factory.py

Covers TrustCircle (can_access, is_active) and CircleFactory (create_circle,
deactivate_circle).
"""
import importlib.util
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "10-support" / "01-scripts"

_spec = importlib.util.spec_from_file_location(
    "trust_circle_factory_mod", SCRIPTS_DIR / "trust_circle_factory.py"
)
_mod = importlib.util.module_from_spec(_spec)
sys.modules.setdefault("trust_circle_factory_mod", _mod)
_spec.loader.exec_module(_mod)

TrustCircle = _mod.TrustCircle
CircleFactory = _mod.CircleFactory


# ---------------------------------------------------------------------------
# TrustCircle
# ---------------------------------------------------------------------------

class TestTrustCircle:
    def test_default_is_active(self):
        tc = TrustCircle(track_id="TC-001")
        assert tc.is_active is True

    def test_can_access_allowed_prefix(self):
        tc = TrustCircle(track_id="TC-002", allowed_paths=["04-governance/"])
        assert tc.can_access("04-governance/03-standards/file.md") is True

    def test_can_access_disallowed_prefix(self):
        tc = TrustCircle(track_id="TC-003", allowed_paths=["04-governance/"])
        assert tc.can_access("07-memory/secret.db") is False

    def test_can_access_when_inactive(self):
        tc = TrustCircle(
            track_id="TC-004",
            allowed_paths=["04-governance/"],
            is_active=False,
        )
        assert tc.can_access("04-governance/allowed.md") is False

    def test_can_access_no_paths_returns_false(self):
        tc = TrustCircle(track_id="TC-005")
        assert tc.can_access("anything/path") is False

    def test_can_access_multiple_allowed_paths(self):
        tc = TrustCircle(
            track_id="TC-006",
            allowed_paths=["04-governance/", "06-context/"],
        )
        assert tc.can_access("04-governance/x") is True
        assert tc.can_access("06-context/y") is True
        assert tc.can_access("07-memory/z") is False

    def test_allowed_layers_stored_as_set(self):
        tc = TrustCircle(track_id="TC-007", allowed_layers={"L1", "L2"})
        assert isinstance(tc.allowed_layers, set)
        assert "L1" in tc.allowed_layers

    def test_default_allowed_paths_is_empty(self):
        tc = TrustCircle(track_id="TC-008")
        assert tc.allowed_paths == []


# ---------------------------------------------------------------------------
# CircleFactory
# ---------------------------------------------------------------------------

class TestCircleFactory:
    def test_create_circle_returns_trust_circle(self, capsys):
        factory = CircleFactory()
        circle = factory.create_circle("track-001")
        assert isinstance(circle, TrustCircle)

    def test_create_circle_sets_track_id(self, capsys):
        factory = CircleFactory()
        circle = factory.create_circle("track-abc")
        assert circle.track_id == "track-abc"

    def test_create_circle_sets_allowed_layers(self, capsys):
        factory = CircleFactory()
        circle = factory.create_circle("T1", allowed_layers=["L1", "L2"])
        assert "L1" in circle.allowed_layers

    def test_create_circle_sets_allowed_paths(self, capsys):
        factory = CircleFactory()
        circle = factory.create_circle("T2", allowed_paths=["04-governance/"])
        assert "04-governance/" in circle.allowed_paths

    def test_create_circle_active_by_default(self, capsys):
        factory = CircleFactory()
        circle = factory.create_circle("T3")
        assert circle.is_active is True

    def test_create_circle_prints_registration(self, capsys):
        factory = CircleFactory()
        factory.create_circle("T-print")
        out = capsys.readouterr().out
        assert "T-print" in out

    def test_deactivate_circle_prints_message(self, capsys):
        factory = CircleFactory()
        factory.deactivate_circle("T-deactivate")
        out = capsys.readouterr().out
        assert "T-deactivate" in out

    def test_no_allowed_layers_defaults_to_empty_set(self, capsys):
        factory = CircleFactory()
        circle = factory.create_circle("T-empty")
        assert circle.allowed_layers == set()
