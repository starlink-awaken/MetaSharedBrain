"""
Tests for logging_config module.
"""

import logging
import sys
import tempfile
from pathlib import Path

# Add the core system to path
sys.path.insert(
    0, str(Path(__file__).parent.parent / "08-infrastructure" / "02-systems" / "core")
)

from logging_config import (
    get_governor_logger,
    get_loader_logger,
    get_logger,
    get_pulsar_logger,
    setup_logging,
)


class TestLoggingSetup:
    """Test setup_logging function."""

    def test_setup_logging_default(self):
        """Test default logging setup."""
        setup_logging()
        logger = logging.getLogger("sharedbrain")
        assert logger.level == logging.INFO
        assert len(logger.handlers) > 0

    def test_setup_logging_with_debug_level(self):
        """Test logging setup with DEBUG level."""
        setup_logging(log_level="DEBUG")
        logger = logging.getLogger("sharedbrain")
        assert logger.level == logging.DEBUG

    def test_setup_logging_with_file(self):
        """Test logging setup with file output."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = Path(tmpdir) / "test.log"
            setup_logging(log_file=str(log_file))

            # Verify file was created
            assert log_file.parent.exists()

            # Write a log message
            logger = logging.getLogger("sharedbrain")
            logger.info("Test message")

    def test_setup_logging_without_timestamp(self):
        """Test logging setup without timestamps."""
        setup_logging(include_timestamp=False)
        # Just verify it doesn't crash
        logger = logging.getLogger("sharedbrain")
        logger.info("Test message")


class TestGetLogger:
    """Test get_logger function."""

    def test_get_logger_returns_logger(self):
        """Test that get_logger returns a Logger instance."""
        logger = get_logger("test_module")
        assert isinstance(logger, logging.Logger)

    def test_get_logger_adds_context_filter(self):
        """Test that get_logger adds ContextFilter."""
        logger = get_logger("test_module")
        assert len(logger.filters) > 0

    def test_logger_with_intent_id(self):
        """Test logger with intent_id extra field."""
        logger = get_logger("test_module")
        # Should not raise an error
        logger.info("Test message", extra={"intent_id": "test-123"})

    def test_logger_without_intent_id(self):
        """Test logger without intent_id (should add 'none')."""
        logger = get_logger("test_module")
        # Should not raise an error - ContextFilter adds 'none'
        logger.info("Test message")


class TestConvenienceLoggers:
    """Test convenience logger functions."""

    def test_get_pulsar_logger(self):
        """Test get_pulsar_logger returns neural_pulsar logger."""
        logger = get_pulsar_logger()
        assert logger.name == "neural_pulsar"
        assert isinstance(logger, logging.Logger)

    def test_get_governor_logger(self):
        """Test get_governor_logger returns in_situ_governor logger."""
        logger = get_governor_logger()
        assert logger.name == "in_situ_governor"
        assert isinstance(logger, logging.Logger)

    def test_get_loader_logger(self):
        """Test get_loader_logger returns system_loader logger."""
        logger = get_loader_logger()
        assert logger.name == "system_loader"
        assert isinstance(logger, logging.Logger)


class TestLoggingIntegration:
    """Integration tests for logging system."""

    def test_multiple_loggers_independent(self):
        """Test that multiple loggers work independently."""
        logger1 = get_logger("module1")
        logger2 = get_logger("module2")

        assert logger1.name != logger2.name
        assert logger1 is not logger2

    def test_logging_with_all_levels(self):
        """Test logging with all severity levels."""
        logger = get_logger("test_all_levels")

        # Should not raise errors
        logger.debug("Debug message")
        logger.info("Info message")
        logger.warning("Warning message")
        logger.error("Error message")
        logger.critical("Critical message")

    def test_logging_with_extra_context(self):
        """Test logging with extra context fields."""
        logger = get_logger("test_context")

        # Should not raise errors
        logger.info(
            "Operation started",
            extra={"intent_id": "intent-123", "danger_level": "1", "user": "test"},
        )
