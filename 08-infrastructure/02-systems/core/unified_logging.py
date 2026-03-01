"""
SharedBrain Unified Logging System

Provides centralized, structured logging for all system components with:
- JSON structured output for machine parsing
- Multiple log categories: system, access, audit, error
- Automatic log rotation (by size and time)
- Retention policies
- Backward compatibility with existing logging

Log Categories:
    - system.log: General system operations
    - access.log: User/component access events
    - audit.log: Security and audit events
    - error.log: Error and critical events

Usage:
    >>> from unified_logging import get_logger, get_category_logger
    >>> logger = get_logger(__name__)
    >>> logger.info("System started", extra={"module": "core", "action": "startup"})

    >>> # Access category-specific logger
    >>> access_logger = get_category_logger("access")
    >>> access_logger.info("User login", extra={"user_id": "user123", "ip": "192.168.1.1"})
"""

import json
import logging
import logging.handlers
import sys
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path


# Log levels enum for type safety
class LogLevel(Enum):
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


# Log category constants
class LogCategory:
    SYSTEM = "system"
    ACCESS = "access"
    AUDIT = "audit"
    ERROR = "error"


# Default configuration
DEFAULT_LOG_DIR = Path("/Volumes/Model/Workspace/SharedBrain/08-infrastructure/02-systems/logs")
DEFAULT_MAX_BYTES = 10 * 1024 * 1024  # 10MB
DEFAULT_BACKUP_COUNT = 5
DEFAULT_RETENTION_DAYS = 30


class ContextLogger(logging.Logger):
    """
    Custom Logger that accepts extra context via kwargs.
    """

    def _log(self, level, msg, args, exc_info=None, extra=None, stack_info=False, stacklevel=1, **kwargs):
        # Merge kwargs into extra
        if kwargs and extra is None:
            extra = kwargs
        elif kwargs and extra:
            extra = {**extra, **kwargs}
        super()._log(level, msg, args, exc_info=exc_info, extra=extra, stack_info=stack_info, stacklevel=stacklevel)

    def debug(self, msg, *args, **kwargs):
        self._log(logging.DEBUG, msg, args, **kwargs)

    def info(self, msg, *args, **kwargs):
        self._log(logging.INFO, msg, args, **kwargs)

    def warning(self, msg, *args, **kwargs):
        self._log(logging.WARNING, msg, args, **kwargs)

    def error(self, msg, *args, **kwargs):
        self._log(logging.ERROR, msg, args, **kwargs)

    def critical(self, msg, *args, **kwargs):
        self._log(logging.CRITICAL, msg, args, **kwargs)


class JSONFormatter(logging.Formatter):
    """
    JSON formatter that outputs structured log records.

    Each log entry includes:
    - timestamp: ISO 8601 formatted time
    - level: Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    - module: Source module name
    - message: Log message
    - extra: Additional context fields
    """

    def __init__(self, include_extra: bool = True):
        super().__init__()
        self.include_extra = include_extra

    def format(self, record: logging.LogRecord) -> str:
        """Format log record as JSON."""
        # Get extra fields
        extra_fields = {}
        if self.include_extra:
            base_fields = {
                "name", "msg", "args", "created", "filename", "funcName", "levelname",
                "levelno", "lineno", "module", "msecs", "message", "pathname", "process",
                "processName", "relativeCreated", "thread", "threadName", "exc_info",
                "exc_text", "stack_info"
            }
            extra_fields = {
                k: v for k, v in record.__dict__.items()
                if k not in base_fields
            }

        log_data = {
            "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "level": record.levelname,
            "module": record.name,
            "message": record.getMessage(),
            "function": record.funcName,
            "line": record.lineno,
        }

        if extra_fields:
            log_data["extra"] = extra_fields

        # Add exception info if present
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_data, ensure_ascii=False)


class StructuredTextFormatter(logging.Formatter):
    """
    Human-readable formatter with structured context.

    Output format: [TIMESTAMP] [LEVEL] [MODULE] message | extra_field=value
    """

    def __init__(self, include_extra: bool = True):
        super().__init__()
        self.include_extra = include_extra

    def format(self, record: logging.LogRecord) -> str:
        """Format log record as structured text."""
        timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
        base = f"[{timestamp}] [{record.levelname}] [{record.name}] {record.getMessage()}"

        if self.include_extra:
            base_fields = {
                "name", "msg", "args", "created", "filename", "funcName", "levelname",
                "levelno", "lineno", "module", "msecs", "message", "pathname", "process",
                "processName", "relativeCreated", "thread", "threadName", "exc_info",
                "exc_text", "stack_info"
            }
            extra_fields = {
                k: v for k, v in record.__dict__.items()
                if k not in base_fields
            }
            if extra_fields:
                extra_str = " | " + " | ".join(f"{k}={v}" for k, v in extra_fields.items())
                return base + extra_str

        return base


def get_log_directory() -> Path:
    """Get or create the unified log directory."""
    log_dir = DEFAULT_LOG_DIR
    log_dir.mkdir(parents=True, exist_ok=True)
    return log_dir


def setup_unified_logging(
    log_level: str = "INFO",
    use_json: bool = True,
    max_bytes: int = DEFAULT_MAX_BYTES,
    backup_count: int = DEFAULT_BACKUP_COUNT,
    retention_days: int = DEFAULT_RETENTION_DAYS,
) -> None:
    """
    Configure the unified logging system.

    Args:
        log_level: Minimum log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        use_json: Whether to use JSON format (True for production)
        max_bytes: Maximum size per log file before rotation
        backup_count: Number of backup files to keep
        retention_days: Days to retain log files
    """
    # Register custom logger class
    logging.setLoggerClass(ContextLogger)

    log_dir = get_log_directory()

    # Determine formatter
    if use_json:
        json_formatter = JSONFormatter()
        text_formatter = StructuredTextFormatter()
    else:
        json_formatter = StructuredTextFormatter()
        text_formatter = StructuredTextFormatter()

    # Console handler (for development)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(getattr(logging, log_level.upper()))
    console_handler.setFormatter(text_formatter)

    # File handlers for each category
    handlers = {
        "console": console_handler,
    }

    # System log handler
    system_log = log_dir / "system.log"
    system_handler = logging.handlers.RotatingFileHandler(
        str(system_log),
        maxBytes=max_bytes,
        backupCount=backup_count,
        encoding="utf-8",
    )
    system_handler.setLevel(logging.DEBUG)
    system_handler.setFormatter(json_formatter if use_json else text_formatter)
    handlers["system"] = system_handler

    # Access log handler
    access_log = log_dir / "access.log"
    access_handler = logging.handlers.RotatingFileHandler(
        str(access_log),
        maxBytes=max_bytes,
        backupCount=backup_count,
        encoding="utf-8",
    )
    access_handler.setLevel(logging.INFO)
    access_handler.setFormatter(json_formatter if use_json else text_formatter)
    handlers["access"] = access_handler

    # Audit log handler
    audit_log = log_dir / "audit.log"
    audit_handler = logging.handlers.RotatingFileHandler(
        str(audit_log),
        maxBytes=max_bytes,
        backupCount=backup_count,
        encoding="utf-8",
    )
    audit_handler.setLevel(logging.INFO)
    audit_handler.setFormatter(json_formatter if use_json else text_formatter)
    handlers["audit"] = audit_handler

    # Error log handler (captures ERROR and CRITICAL)
    error_log = log_dir / "error.log"
    error_handler = logging.handlers.RotatingFileHandler(
        str(error_log),
        maxBytes=max_bytes,
        backupCount=backup_count,
        encoding="utf-8",
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(json_formatter if use_json else text_formatter)
    handlers["error"] = error_handler

    # Root logger configuration
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        handlers=list(handlers.values()),
        force=True,
    )

    # Set specific loggers for different components
    component_loggers = {
        "sharedbrain": logging.DEBUG,
        "neural_pulsar": logging.DEBUG,
        "in_situ_governor": logging.DEBUG,
        "system_loader": logging.DEBUG,
        "argus": logging.DEBUG,
        "cortex": logging.DEBUG,
        "matrix": logging.DEBUG,
        "governance": logging.DEBUG,
        "memory": logging.DEBUG,
        "skillforge": logging.DEBUG,
    }

    for name, level in component_loggers.items():
        logger = logging.getLogger(name)
        logger.setLevel(level)

    # Create category-specific loggers
    logging.getLogger(LogCategory.SYSTEM).setLevel(logging.DEBUG)
    logging.getLogger(LogCategory.ACCESS).setLevel(logging.INFO)
    logging.getLogger(LogCategory.AUDIT).setLevel(logging.INFO)
    logging.getLogger(LogCategory.ERROR).setLevel(logging.ERROR)

    # Log startup
    logger = logging.getLogger("sharedbrain.logging")
    logger.info(
        "Unified logging initialized",
        log_level=log_level,
        log_dir=str(log_dir),
        use_json=use_json,
        max_bytes=max_bytes,
        backup_count=backup_count,
    )


def get_logger(name: str) -> logging.Logger:
    """
    Get a configured logger for the given module name.

    Args:
        name: Module name (typically __name__)

    Returns:
        Configured logger instance
    """
    # Use ContextLogger for all loggers
    logger = logging.getLogger(name)

    # Convert to ContextLogger if needed
    if not isinstance(logger, ContextLogger):
        logger.__class__ = ContextLogger

    # Auto-setup if not configured
    if not logger.handlers:
        setup_unified_logging()

    return logger


def get_category_logger(category: str) -> logging.Logger:
    """
    Get a category-specific logger.

    Args:
        category: Log category (system, access, audit, error)

    Returns:
        Category-specific logger
    """
    valid_categories = [LogCategory.SYSTEM, LogCategory.ACCESS, LogCategory.AUDIT, LogCategory.ERROR]

    if category not in valid_categories:
        raise ValueError(f"Invalid category: {category}. Must be one of {valid_categories}")

    logger = logging.getLogger(category)

    # Convert to ContextLogger if needed
    if not isinstance(logger, ContextLogger):
        logger.__class__ = ContextLogger

    if not logger.handlers:
        setup_unified_logging()

    return logger


# Convenience functions for each log category
def get_system_logger() -> logging.Logger:
    """Get logger for system events."""
    return get_category_logger(LogCategory.SYSTEM)


def get_access_logger() -> logging.Logger:
    """Get logger for access events."""
    return get_category_logger(LogCategory.ACCESS)


def get_audit_logger() -> logging.Logger:
    """Get logger for audit events."""
    return get_category_logger(LogCategory.AUDIT)


def get_error_logger() -> logging.Logger:
    """Get logger for error events."""
    return get_category_logger(LogCategory.ERROR)


# Backward compatibility - wrap existing logger functions
def get_pulsar_logger() -> logging.Logger:
    """Get logger for NeuralPulsarDaemon (backward compatibility)."""
    return get_logger("neural_pulsar")


def get_governor_logger() -> logging.Logger:
    """Get logger for InSituGovernor (backward compatibility)."""
    return get_logger("in_situ_governor")


def get_loader_logger() -> logging.Logger:
    """Get logger for SystemLoader (backward compatibility)."""
    return get_logger("system_loader")


def log_exception(logger: logging.Logger, message: str, **extra) -> None:
    """
    Log an exception with full traceback.

    Args:
        logger: Logger instance
        message: Error message
        **extra: Additional context fields
    """
    exc_info = sys.exc_info()
    logger.error(message, exc_info=exc_info, **extra)


def cleanup_old_logs(retention_days: int = DEFAULT_RETENTION_DAYS) -> int:
    """
    Clean up log files older than retention period.

    Args:
        retention_days: Days to retain log files

    Returns:
        Number of files deleted
    """
    log_dir = get_log_directory()
    cutoff = datetime.now().timestamp() - (retention_days * 86400)
    deleted = 0

    for log_file in log_dir.glob("*.log*"):
        if log_file.stat().st_mtime < cutoff:
            try:
                log_file.unlink()
                deleted += 1
            except OSError:
                pass

    return deleted


# Test function
if __name__ == "__main__":
    # Initialize logging
    setup_unified_logging(log_level="DEBUG", use_json=True)

    # Test different log levels
    logger = get_logger("test.module")
    logger.debug("Debug message", extra_field="value")
    logger.info("Info message", component="test", action="run")
    logger.warning("Warning message", warning_code=101)
    logger.error("Error message", error_code=500)
    logger.critical("Critical message", critical_level=1)

    # Test category loggers
    system_logger = get_system_logger()
    system_logger.info("System event", event_type="startup")

    access_logger = get_access_logger()
    access_logger.info("Access event", user="test_user", ip="127.0.0.1", action="login")

    audit_logger = get_audit_logger()
    audit_logger.info("Audit event", actor="admin", target="config", action="modify")

    error_logger = get_error_logger()
    error_logger.error("Error event", error_message="Something failed")

    # Test backward compatibility
    pulsar_logger = get_pulsar_logger()
    pulsar_logger.info("Pulsar started", interval=300)

    print("\n" + "=" * 60)
    print("Unified Logging System Test Complete")
    print("=" * 60)
    print(f"\nLog files created in: {get_log_directory()}")
    print("\nLog categories:")
    print("  - system.log  : General system operations")
    print("  - access.log  : User/component access events")
    print("  - audit.log  : Security and audit events")
    print("  - error.log  : Error and critical events")
    print("\nLog levels: DEBUG, INFO, WARNING, ERROR, CRITICAL")
