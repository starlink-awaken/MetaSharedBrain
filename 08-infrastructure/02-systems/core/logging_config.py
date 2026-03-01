"""
🔍 SharedBrain 结构化日志配置

为所有系统组件提供一致的日志输出，生产环境支持 JSON 格式。

使用示例:
    >>> from logging_config import get_logger
    >>> logger = get_logger(__name__)
    >>> logger.info("daemon_started", extra={"interval": 300, "component": "neural_pulsar"})

Features:
    - 中心化日志配置
    - 支持多级别（DEBUG/INFO/WARNING/ERROR/CRITICAL）
    - 日志文件自动轮转
    - 组件特定 logger 辅助函数
"""

import logging
import logging.config
from pathlib import Path
from typing import Any


def setup_logging(
    log_level: str = "INFO", log_file: str | None = None, include_timestamp: bool = True
) -> None:
    """
    配置系统的结构化日志。

    Args:
        log_level: 日志级别 (DEBUG|INFO|WARNING|ERROR|CRITICAL)
        log_file: 可选的日志文件路径（如果为 None 则只输出到控制台）
        include_timestamp: 是否在输出中包含时间戳

    Example:
        >>> # 配置为 DEBUG 级别并输出到文件
        >>> setup_logging(log_level="DEBUG", log_file="logs/system.log")
        >>>
        >>> # 只输出到控制台，不包含时间戳
        >>> setup_logging(log_level="INFO", include_timestamp=False)
    """

    # Formatters
    timestamp_fmt = "[%(asctime)s] " if include_timestamp else ""
    console_format = timestamp_fmt + "[%(name)s:%(levelname)s] [Intent:%(intent_id)s] %(message)s"
    file_format = (
        timestamp_fmt
        + "[%(name)s:%(levelname)s:%(funcName)s:%(lineno)d] [Intent:%(intent_id)s] [Danger:%(danger_level)s] %(message)s"
    )

    # Handlers configuration
    handlers: dict[str, Any] = {
        "console": {
            "class": "logging.StreamHandler",
            "level": log_level,
            "formatter": "console",
            "stream": "ext://sys.stdout",
        }
    }

    # Add file handler if specified
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        handlers["file"] = {
            "class": "logging.handlers.RotatingFileHandler",
            "level": log_level,
            "formatter": "file",
            "filename": str(log_path),
            "maxBytes": 10485760,  # 10MB
            "backupCount": 5,
        }

    config = {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "console": {
                "format": console_format,
                "datefmt": "%Y-%m-%d %H:%M:%S",
            },
            "file": {
                "format": file_format,
                "datefmt": "%Y-%m-%d %H:%M:%S",
            },
        },
        "handlers": handlers,
        "loggers": {
            "sharedbrain": {
                "level": log_level,
                "handlers": list(handlers.keys()),
                "propagate": False,
            },
            "neural_pulsar": {
                "level": log_level,
                "handlers": list(handlers.keys()),
                "propagate": False,
            },
            "in_situ_governor": {
                "level": log_level,
                "handlers": list(handlers.keys()),
                "propagate": False,
            },
            "system_loader": {
                "level": log_level,
                "handlers": list(handlers.keys()),
                "propagate": False,
            },
        },
        "root": {
            "level": log_level,
            "handlers": list(handlers.keys()),
        },
    }

    logging.config.dictConfig(config)


def get_logger(name: str) -> logging.Logger:
    """
    Get a configured logger instance.
    """
    logger = logging.getLogger(name)

    # Ensure logging is configured
    if not logger.handlers:
        setup_logging()

    # Add Filter to ensure intent_id and danger_level are always present
    class ContextFilter(logging.Filter):
        def filter(self, record: logging.LogRecord) -> bool:
            if not hasattr(record, "intent_id"):
                record.intent_id = "none"
            if not hasattr(record, "danger_level"):
                record.danger_level = "0"
            return True

    if not any(isinstance(f, ContextFilter) for f in logger.filters):
        logger.addFilter(ContextFilter())

    return logger


# Convenience loggers for core components
def get_pulsar_logger() -> logging.Logger:
    """Get logger for NeuralPulsarDaemon."""
    return get_logger("neural_pulsar")


def get_governor_logger() -> logging.Logger:
    """Get logger for InSituGovernor."""
    return get_logger("in_situ_governor")


def get_loader_logger() -> logging.Logger:
    """Get logger for SystemLoader."""
    return get_logger("system_loader")


if __name__ == "__main__":
    # Test logging setup
    setup_logging(log_level="DEBUG")

    logger = get_logger(__name__)
    logger.debug("Debug message")
    logger.info("Info message with context", extra={"user": "test", "action": "login"})
    logger.warning("Warning message")
    logger.error("Error message")
    logger.critical("Critical message")

    print("✅ Logging system configured successfully")
