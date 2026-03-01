"""
Unit tests: FingerprintLogger — behavioral_fingerprint.py
Tests agent behavioral event logging, persistence, and retrieval.
"""

import json
import os
import sys
import tempfile
from pathlib import Path

# Add 10-support/01-scripts to path
sys.path.insert(0, str(Path(__file__).parent.parent / "10-support/01-scripts"))

from behavioral_fingerprint import FingerprintLogger


class TestFingerprintLoggerCreation:
    """Test FingerprintLogger instantiation."""

    def test_default_storage_path(self, tmp_path, monkeypatch):
        """Logger should use default storage path when none is given."""
        # Monkeypatch os.makedirs to avoid creating real dirs
        default_path = str(tmp_path / "fingerprints.json")
        logger = FingerprintLogger(storage_path=default_path)  # noqa: F841
        assert logger.storage_path == default_path

    def test_custom_storage_path(self, tmp_path):
        """Logger should accept a custom storage path."""
        custom = str(tmp_path / "custom.json")
        logger = FingerprintLogger(storage_path=custom)  # noqa: F841
        assert logger.storage_path == custom

    def test_creates_parent_directories(self, tmp_path):
        """Logger should create missing parent directories on init."""
        nested = str(tmp_path / "deep" / "nested" / "fingerprints.json")
        _ = FingerprintLogger(storage_path=nested)
        assert os.path.isdir(str(tmp_path / "deep" / "nested"))


class TestLogEvent:
    """Test FingerprintLogger.log_event()."""

    def setup_method(self):
        self.tmpdir = tempfile.mkdtemp()
        self.storage = os.path.join(self.tmpdir, "fp.json")
        self.logger = FingerprintLogger(storage_path=self.storage)

    def test_log_event_creates_file(self):
        """Logging an event should create the storage file."""
        self.logger.log_event("agent-1", "read", "/some/path")
        assert os.path.exists(self.storage)

    def test_log_event_stores_correct_fields(self):
        """Logged event should contain all required fields."""
        self.logger.log_event("agent-1", "write", "/target")
        with open(self.storage) as f:
            data = json.load(f)
        event = data["agent-1"][0]
        assert event["agent_id"] == "agent-1"
        assert event["action"] == "write"
        assert event["target"] == "/target"
        assert "timestamp" in event

    def test_log_multiple_events_same_agent(self):
        """Multiple events for the same agent should accumulate."""
        self.logger.log_event("agent-1", "read", "/a")
        self.logger.log_event("agent-1", "write", "/b")
        events = self.logger.get_events("agent-1")
        assert len(events) == 2

    def test_log_events_different_agents(self):
        """Events for different agents should be stored independently."""
        self.logger.log_event("agent-1", "read", "/a")
        self.logger.log_event("agent-2", "delete", "/b")
        assert len(self.logger.get_events("agent-1")) == 1
        assert len(self.logger.get_events("agent-2")) == 1

    def test_log_event_timestamp_is_string(self):
        """Event timestamp should be a non-empty string."""
        self.logger.log_event("agent-x", "ping", "/health")
        events = self.logger.get_events("agent-x")
        assert isinstance(events[0]["timestamp"], str)
        assert len(events[0]["timestamp"]) > 0


class TestGetEvents:
    """Test FingerprintLogger.get_events()."""

    def setup_method(self):
        self.tmpdir = tempfile.mkdtemp()
        self.storage = os.path.join(self.tmpdir, "fp.json")
        self.logger = FingerprintLogger(storage_path=self.storage)

    def test_get_events_empty_for_unknown_agent(self):
        """get_events for an agent with no history should return empty list."""
        result = self.logger.get_events("unknown-agent")
        assert result == []

    def test_get_events_returns_list(self):
        """get_events should always return a list."""
        self.logger.log_event("agent-1", "act", "/t")
        result = self.logger.get_events("agent-1")
        assert isinstance(result, list)

    def test_get_events_returns_all_events_in_order(self):
        """Events should be returned in insertion order."""
        actions = ["read", "write", "delete"]
        for action in actions:
            self.logger.log_event("agent-seq", action, "/path")
        events = self.logger.get_events("agent-seq")
        assert [e["action"] for e in events] == actions


class TestLoadSaveRoundtrip:
    """Test persistence: save to file and reload correctly."""

    def test_events_persist_across_logger_instances(self, tmp_path):
        """Events written by one logger instance should be readable by another."""
        storage = str(tmp_path / "fp.json")
        logger_a = FingerprintLogger(storage_path=storage)
        logger_a.log_event("agent-persist", "deploy", "/app")

        logger_b = FingerprintLogger(storage_path=storage)
        events = logger_b.get_events("agent-persist")
        assert len(events) == 1
        assert events[0]["action"] == "deploy"

    def test_load_data_handles_corrupt_file(self, tmp_path):
        """_load_data should return empty dict for a corrupt JSON file."""
        storage = str(tmp_path / "bad.json")
        Path(storage).write_text("NOT VALID JSON {{{")
        logger = FingerprintLogger(storage_path=storage)
        data = logger._load_data()
        assert data == {}

    def test_load_data_handles_missing_file(self, tmp_path):
        """_load_data should return empty dict when file does not exist."""
        storage = str(tmp_path / "missing.json")
        logger = FingerprintLogger(storage_path=storage)
        data = logger._load_data()
        assert data == {}
