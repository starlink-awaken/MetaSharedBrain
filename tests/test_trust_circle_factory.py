"""
Unit tests: CircleFactory / TrustCircle — trust_circle_factory.py
Tests permission context creation, validation, and deactivation.
"""

import sys
from pathlib import Path
from unittest.mock import patch

# Add 10-support/01-scripts to path
sys.path.insert(0, str(Path(__file__).parent.parent / "10-support/01-scripts"))

from trust_circle_factory import CircleFactory, TrustCircle


class TestTrustCircleCreation:
    """Test TrustCircle dataclass behaviour."""

    def test_trust_circle_default_values(self):
        """TrustCircle created with only track_id should have safe defaults."""
        circle = TrustCircle(track_id="track-001")
        assert circle.track_id == "track-001"
        assert circle.allowed_layers == set()
        assert circle.allowed_paths == []
        assert circle.is_active is True

    def test_trust_circle_custom_values(self):
        """TrustCircle should store custom layers and paths."""
        circle = TrustCircle(
            track_id="track-007",
            allowed_layers={"layer-01", "layer-02"},
            allowed_paths=["/data", "/config"],
            is_active=False,
        )
        assert "layer-01" in circle.allowed_layers
        assert "/data" in circle.allowed_paths
        assert circle.is_active is False


class TestCanAccess:
    """Test TrustCircle.can_access() path validation."""

    def test_can_access_allowed_path(self):
        """can_access should return True for an explicitly allowed path."""
        circle = TrustCircle(
            track_id="t1",
            allowed_paths=["/data/", "/config/"],
        )
        assert circle.can_access("/data/file.txt") is True

    def test_can_access_disallowed_path(self):
        """can_access should return False for a path not in allowed_paths."""
        circle = TrustCircle(track_id="t2", allowed_paths=["/safe/"])
        assert circle.can_access("/unsafe/file.txt") is False

    def test_can_access_returns_false_when_inactive(self):
        """can_access should always return False when circle is inactive."""
        circle = TrustCircle(
            track_id="t3",
            allowed_paths=["/data/"],
            is_active=False,
        )
        assert circle.can_access("/data/file.txt") is False

    def test_can_access_empty_allowed_paths(self):
        """can_access should return False when no paths are configured."""
        circle = TrustCircle(track_id="t4")
        assert circle.can_access("/any/path") is False

    def test_can_access_prefix_matching(self):
        """can_access uses startswith, so prefix match should succeed."""
        circle = TrustCircle(track_id="t5", allowed_paths=["/app"])
        assert circle.can_access("/app/service/api") is True


class TestCircleFactoryCreation:
    """Test CircleFactory instantiation."""

    def test_factory_default_storage_path(self):
        """Factory should store the default storage path."""
        factory = CircleFactory()
        assert "active_circles" in factory.storage_path

    def test_factory_custom_storage_path(self):
        """Factory should accept a custom storage path."""
        factory = CircleFactory(storage_path="/tmp/custom_circles.json")
        assert factory.storage_path == "/tmp/custom_circles.json"


class TestCreateCircle:
    """Test CircleFactory.create_circle()."""

    def setup_method(self):
        self.factory = CircleFactory()

    def test_create_circle_returns_trust_circle(self):
        """create_circle should return a TrustCircle instance."""
        with patch.object(self.factory, "_save_circle"):
            circle = self.factory.create_circle("track-new")
        assert isinstance(circle, TrustCircle)

    def test_create_circle_sets_track_id(self):
        """Created circle should have the provided track_id."""
        with patch.object(self.factory, "_save_circle"):
            circle = self.factory.create_circle("track-abc")
        assert circle.track_id == "track-abc"

    def test_create_circle_with_layers(self):
        """Created circle should contain the specified allowed layers."""
        with patch.object(self.factory, "_save_circle"):
            circle = self.factory.create_circle(
                "track-layers", allowed_layers=["layer-01", "layer-02"]
            )
        assert "layer-01" in circle.allowed_layers
        assert "layer-02" in circle.allowed_layers

    def test_create_circle_with_paths(self):
        """Created circle should contain the specified allowed paths."""
        with patch.object(self.factory, "_save_circle"):
            circle = self.factory.create_circle(
                "track-paths", allowed_paths=["/data", "/logs"]
            )
        assert "/data" in circle.allowed_paths
        assert "/logs" in circle.allowed_paths

    def test_create_circle_defaults_empty_collections(self):
        """Circle created without layers or paths should have empty collections."""
        with patch.object(self.factory, "_save_circle"):
            circle = self.factory.create_circle("track-empty")
        assert circle.allowed_layers == set()
        assert circle.allowed_paths == []

    def test_create_circle_is_active_by_default(self):
        """Newly created circles should be active."""
        with patch.object(self.factory, "_save_circle"):
            circle = self.factory.create_circle("track-active")
        assert circle.is_active is True


class TestDeactivateCircle:
    """Test CircleFactory.deactivate_circle()."""

    def test_deactivate_circle_prints_message(self, capsys):
        """deactivate_circle should print a deactivation message."""
        factory = CircleFactory()
        factory.deactivate_circle("track-xyz")
        captured = capsys.readouterr()
        assert "track-xyz" in captured.out

    def test_deactivate_circle_idempotent(self, capsys):
        """deactivate_circle should be callable multiple times without error."""
        factory = CircleFactory()
        factory.deactivate_circle("track-safe")
        factory.deactivate_circle("track-safe")
        # No exception = idempotent behaviour verified


class TestSaveCircle:
    """Test CircleFactory._save_circle() side effects."""

    def test_save_circle_prints_registration(self, capsys):
        """_save_circle should print confirmation of registration."""
        factory = CircleFactory()
        circle = TrustCircle(track_id="track-reg")
        factory._save_circle(circle)
        captured = capsys.readouterr()
        assert "track-reg" in captured.out
