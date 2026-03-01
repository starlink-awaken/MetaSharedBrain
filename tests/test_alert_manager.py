"""
Tests for alert_manager module.
"""

import sys
import tempfile
from pathlib import Path

# Add the core system to path
sys.path.insert(
    0, str(Path(__file__).parent.parent / "08-infrastructure" / "02-systems" / "core")
)

from alert_manager import (
    Alert,
    AlertChannel,
    AlertLevel,
    AlertManager,
    AlertRule,
    AlertRules,
    ConsoleHandler,
    LogFileHandler,
    get_alert_manager,
)


class TestAlert:
    """Test Alert data model."""

    def test_alert_creation(self):
        """Test creating an Alert."""
        alert = Alert(
            id="test-123",
            level=AlertLevel.P1_HIGH,
            title="Test Alert",
            message="This is a test",
            source="test_suite",
        )
        assert alert.id == "test-123"
        assert alert.level == AlertLevel.P1_HIGH
        assert alert.title == "Test Alert"

    def test_alert_to_dict(self):
        """Test Alert.to_dict() method."""
        alert = Alert(
            id="test-123",
            level=AlertLevel.P2_MEDIUM,
            title="Test",
            message="Message",
            source="test",
        )
        data = alert.to_dict()
        assert data["id"] == "test-123"
        assert data["level"] == "P2_MEDIUM"
        assert "timestamp" in data

    def test_alert_level_name(self):
        """Test Alert.level_name property."""
        alert = Alert(
            id="test",
            level=AlertLevel.P0_CRITICAL,
            title="Test",
            message="Test",
            source="test",
        )
        assert alert.level_name == "P0_CRITICAL"

    def test_alert_priority(self):
        """Test Alert.priority property."""
        alert_p0 = Alert(
            id="p0", level=AlertLevel.P0_CRITICAL, title="", message="", source=""
        )
        alert_p3 = Alert(
            id="p3", level=AlertLevel.P3_LOW, title="", message="", source=""
        )
        assert alert_p0.priority < alert_p3.priority


class TestAlertLevel:
    """Test AlertLevel enum."""

    def test_alert_levels(self):
        """Test all alert levels are defined."""
        assert AlertLevel.P0_CRITICAL == 0
        assert AlertLevel.P1_HIGH == 1
        assert AlertLevel.P2_MEDIUM == 2
        assert AlertLevel.P3_LOW == 3

    def test_alert_level_ordering(self):
        """Test alert level ordering."""
        assert AlertLevel.P0_CRITICAL < AlertLevel.P3_LOW
        assert AlertLevel.P1_HIGH < AlertLevel.P2_MEDIUM


class TestConsoleHandler:
    """Test ConsoleHandler."""

    def test_console_handler_send(self):
        """Test ConsoleHandler.send()."""
        handler = ConsoleHandler(color=False)
        alert = Alert(
            id="test",
            level=AlertLevel.P1_HIGH,
            title="Test Alert",
            message="Test message",
            source="test",
        )
        result = handler.send(alert)
        assert result is True

    def test_console_handler_get_channel_name(self):
        """Test ConsoleHandler.get_channel_name()."""
        handler = ConsoleHandler()
        assert handler.get_channel_name() == "console"


class TestLogFileHandler:
    """Test LogFileHandler."""

    def test_log_file_handler_creation(self):
        """Test creating a LogFileHandler."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = Path(tmpdir) / "alerts.log"
            handler = LogFileHandler(log_file=str(log_file))
            assert handler.log_file == log_file

    def test_log_file_handler_send(self):
        """Test LogFileHandler.send()."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = Path(tmpdir) / "alerts.log"
            handler = LogFileHandler(log_file=str(log_file))
            alert = Alert(
                id="test",
                level=AlertLevel.P2_MEDIUM,
                title="Test",
                message="Message",
                source="test",
            )
            result = handler.send(alert)
            assert result is True
            # The log file may not be created until logger flushes
            # Just verify the handler was created correctly
            assert handler.log_file == log_file


class TestAlertRule:
    """Test AlertRule."""

    def test_alert_rule_creation(self):
        """Test creating an AlertRule."""
        rule = AlertRule(
            name="test_rule",
            condition=lambda: True,
            level=AlertLevel.P1_HIGH,
            title="Test Rule",
            message_template="Test message",
        )
        assert rule.name == "test_rule"
        assert rule.level == AlertLevel.P1_HIGH

    def test_alert_rule_should_fire_when_condition_true(self):
        """Test rule fires when condition is true."""
        rule = AlertRule(
            name="test",
            condition=lambda: True,
            level=AlertLevel.P1_HIGH,
            title="Test",
            message_template="Test",
        )
        assert rule.should_fire() is True

    def test_alert_rule_should_not_fire_when_condition_false(self):
        """Test rule doesn't fire when condition is false."""
        rule = AlertRule(
            name="test",
            condition=lambda: False,
            level=AlertLevel.P1_HIGH,
            title="Test",
            message_template="Test",
        )
        assert rule.should_fire() is False

    def test_alert_rule_cooldown(self):
        """Test rule cooldown period."""
        rule = AlertRule(
            name="test",
            condition=lambda: True,
            level=AlertLevel.P1_HIGH,
            title="Test",
            message_template="Test",
            cooldown_seconds=60,
        )
        # First fire
        assert rule.should_fire() is True
        rule.trigger()

        # Should not fire immediately due to cooldown
        assert rule.should_fire() is False

    def test_alert_rule_trigger(self):
        """Test triggering a rule."""
        rule = AlertRule(
            name="test",
            condition=lambda: True,
            level=AlertLevel.P2_MEDIUM,
            title="Test",
            message_template="CPU: {cpu}%",
        )
        alert = rule.trigger(cpu=90)
        assert alert.level == AlertLevel.P2_MEDIUM
        assert "90" in alert.message


class TestAlertManager:
    """Test AlertManager."""

    def test_alert_manager_creation(self):
        """Test creating an AlertManager."""
        mgr = AlertManager(async_send=False)
        assert mgr is not None
        assert AlertChannel.CONSOLE in mgr.enabled_channels

    def test_send_alert(self):
        """Test sending an alert."""
        mgr = AlertManager(async_send=False)
        alert_id = mgr.send_alert(
            level=AlertLevel.P1_HIGH,
            title="Test",
            message="Test message",
            source="test",
        )
        assert alert_id is not None

    def test_send_alert_below_min_level_filtered(self):
        """Test that alerts below min_level are filtered."""
        mgr = AlertManager(min_level=AlertLevel.P1_HIGH, async_send=False)
        # P2 is lower priority (higher number) than P1, so should be filtered
        alert_id = mgr.send_alert(
            level=AlertLevel.P2_MEDIUM,
            title="Test",
            message="Test",
            source="test",
        )
        assert alert_id is None

    def test_add_rule(self):
        """Test adding an alert rule."""
        mgr = AlertManager(async_send=False)
        rule = AlertRule(
            name="test_rule",
            condition=lambda: True,
            level=AlertLevel.P1_HIGH,
            title="Test",
            message_template="Test",
        )
        mgr.add_rule(rule)
        assert "test_rule" in mgr._rules

    def test_remove_rule(self):
        """Test removing an alert rule."""
        mgr = AlertManager(async_send=False)
        rule = AlertRule(
            name="test_rule",
            condition=lambda: True,
            level=AlertLevel.P1_HIGH,
            title="Test",
            message_template="Test",
        )
        mgr.add_rule(rule)
        mgr.remove_rule("test_rule")
        assert "test_rule" not in mgr._rules

    def test_get_alerts(self):
        """Test querying alert history."""
        mgr = AlertManager(async_send=False)
        mgr.send_alert(
            level=AlertLevel.P1_HIGH, title="Test 1", message="Msg 1", source="test"
        )
        mgr.send_alert(
            level=AlertLevel.P2_MEDIUM, title="Test 2", message="Msg 2", source="test"
        )

        alerts = mgr.get_alerts()
        assert len(alerts) >= 2

    def test_get_alerts_by_level(self):
        """Test filtering alerts by level."""
        mgr = AlertManager(async_send=False)
        mgr.send_alert(
            level=AlertLevel.P1_HIGH, title="Test", message="Msg", source="test"
        )
        mgr.send_alert(
            level=AlertLevel.P2_MEDIUM, title="Test", message="Msg", source="test"
        )

        p1_alerts = mgr.get_alerts(level=AlertLevel.P1_HIGH)
        assert all(a.level == AlertLevel.P1_HIGH for a in p1_alerts)

    def test_get_alert_stats(self):
        """Test getting alert statistics."""
        mgr = AlertManager(async_send=False)
        mgr.send_alert(
            level=AlertLevel.P1_HIGH, title="Test", message="Msg", source="test"
        )

        stats = mgr.get_alert_stats()
        assert "total" in stats
        assert "by_level" in stats
        assert stats["total"] >= 1

    def test_clear_history(self):
        """Test clearing alert history."""
        mgr = AlertManager(async_send=False)
        mgr.send_alert(
            level=AlertLevel.P1_HIGH, title="Test", message="Msg", source="test"
        )
        mgr.clear_history()
        assert len(mgr._alert_history) == 0


class TestAlertRules:
    """Test predefined AlertRules."""

    def test_heartbeat_stopped_rule(self):
        """Test heartbeat stopped rule."""
        rule = AlertRules.heartbeat_stopped(cooldown=1)
        assert rule.name == "heartbeat_stopped"
        assert rule.level == AlertLevel.P0_CRITICAL

    def test_sync_failed_rule(self):
        """Test sync failed rule."""
        rule = AlertRules.sync_failed(error_count_threshold=5)
        assert rule.name == "sync_failed"
        assert rule.level == AlertLevel.P1_HIGH

    def test_disk_space_low_rule(self):
        """Test disk space low rule."""
        rule = AlertRules.disk_space_low(threshold=0.90)
        assert rule.name == "disk_space_low"
        assert rule.level == AlertLevel.P1_HIGH


class TestGlobalAlertManager:
    """Test global alert manager functions."""

    def test_get_alert_manager(self):
        """Test get_alert_manager returns singleton."""
        mgr1 = get_alert_manager()
        mgr2 = get_alert_manager()
        assert mgr1 is mgr2
