"""
Alert Manager - SharedBrain 告警系统

提供统一的告警管理，支持多级别、多渠道告警。

告警级别:
    - P0 (critical): 系统崩溃、数据丢失
    - P1 (high): 功能失效、性能严重下降
    - P2 (medium): 性能下降、功能异常
    - P3 (low): 警告信息

告警渠道:
    - 控制台输出
    - 日志文件
    - 邮件 (可选)
    - Webhook (可选)

告警规则:
    - 心跳停止
    - 同步失败
    - 负载过高
    - 磁盘空间不足
    - 错误率飙升

使用示例:
    >>> from alert_manager import AlertManager, AlertLevel, AlertRule
    >>>
    >>> # 初始化告警管理器
    >>> alert_mgr = AlertManager()
    >>>
    >>> # 发送告警
    >>> alert_mgr.send_alert(
    ...     level=AlertLevel.P0,
    ...     title="系统崩溃",
    ...     message="数据库连接失败",
    ...     source="health_monitor"
    ... )
"""

import json
import logging
import smtplib

# Import system root resolution from system_loader
import threading
import time
from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from enum import IntEnum
from pathlib import Path
from pathlib import Path as PathLib
from queue import Full, Queue
from typing import Any
from urllib.error import URLError
from urllib.request import Request, urlopen


def _resolve_system_root() -> PathLib:
    """Find the SharedBrain root directory robustly."""
    current = PathLib(__file__).resolve()
    for parent in current.parents:
        if (parent / "00-origin").exists() and (parent / "08-infrastructure").exists():
            return parent
    return current.parents[3]

SYSTEM_ROOT = _resolve_system_root()

logger = logging.getLogger("alert_manager")


class AlertLevel(IntEnum):
    """告警级别枚举"""
    P0_CRITICAL = 0  # 系统崩溃、数据丢失
    P1_HIGH = 1      # 功能失效、性能严重下降
    P2_MEDIUM = 2    # 性能下降、功能异常
    P3_LOW = 3       # 警告信息


class AlertChannel(IntEnum):
    """告警渠道枚举"""
    CONSOLE = 0
    LOG_FILE = 1
    EMAIL = 2
    WEBHOOK = 3


@dataclass
class Alert:
    """告警数据模型"""
    id: str
    level: AlertLevel
    title: str
    message: str
    source: str
    timestamp: datetime = field(default_factory=datetime.now)
    tags: dict[str, str] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """转换为字典"""
        return {
            "id": self.id,
            "level": self.level.name,
            "title": self.title,
            "message": self.message,
            "source": self.source,
            "timestamp": self.timestamp.isoformat(),
            "tags": self.tags,
            "metadata": self.metadata,
        }

    @property
    def level_name(self) -> str:
        """获取级别名称"""
        return self.level.name

    @property
    def priority(self) -> int:
        """获取优先级 (0 = 最高)"""
        return int(self.level)


class AlertChannelHandler(ABC):
    """告警渠道处理器基类"""

    @abstractmethod
    def send(self, alert: Alert) -> bool:
        """发送告警"""
        pass

    @abstractmethod
    def get_channel_name(self) -> str:
        """获取渠道名称"""
        pass


class ConsoleHandler(AlertChannelHandler):
    """控制台告警处理器"""

    def __init__(self, color: bool = True):
        self.color = color
        self._level_colors = {
            AlertLevel.P0_CRITICAL: "\033[91m",  # Red
            AlertLevel.P1_HIGH: "\033[93m",      # Yellow
            AlertLevel.P2_MEDIUM: "\033[94m",    # Blue
            AlertLevel.P3_LOW: "\033[92m",       # Green
        }
        self._reset = "\033[0m" if color else ""

    def send(self, alert: Alert) -> bool:
        """发送告警到控制台"""
        color = self._level_colors.get(alert.level, "")
        level_str = f"{color}[{alert.level_name}]{self._reset}"
        timestamp = alert.timestamp.strftime("%Y-%m-%d %H:%M:%S")

        print(f"{timestamp} {level_str} [{alert.source}] {alert.title}")
        print(f"  {color}->{self._reset} {alert.message}")

        if alert.metadata:
            print(f"  {color}->{self._reset} Metadata: {json.dumps(alert.metadata, ensure_ascii=False)}")

        return True

    def get_channel_name(self) -> str:
        return "console"


class LogFileHandler(AlertChannelHandler):
    """日志文件告警处理器"""

    def __init__(self, log_file: str | None = None):
        if log_file is None:
            log_file = str(SYSTEM_ROOT / "08-infrastructure" / "01-hive" / "alerts.log")

        self.log_file = Path(log_file)
        self.log_file.parent.mkdir(parents=True, exist_ok=True)

        # 设置专用 logger
        self._logger = logging.getLogger("alert_manager.file")
        if not self._logger.handlers:
            handler = logging.FileHandler(self.log_file, encoding="utf-8")
            handler.setFormatter(
                logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
            )
            self._logger.addHandler(handler)
            self._logger.setLevel(logging.INFO)

    def send(self, alert: Alert) -> bool:
        """发送告警到日志文件"""
        log_entry = json.dumps(alert.to_dict(), ensure_ascii=False)
        self._logger.info(log_entry)
        return True

    def get_channel_name(self) -> str:
        return "log_file"


class EmailHandler(AlertChannelHandler):
    """邮件告警处理器 (可选)"""

    def __init__(
        self,
        smtp_host: str = "smtp.gmail.com",
        smtp_port: int = 587,
        username: str = "",
        password: str = "",
        from_addr: str = "",
        to_addrs: list[str] = None,
        use_tls: bool = True,
    ):
        self.smtp_host = smtp_host
        self.smtp_port = smtp_port
        self.username = username
        self.password = password
        self.from_addr = from_addr or username
        self.to_addrs = to_addrs or []
        self.use_tls = use_tls

    def send(self, alert: Alert) -> bool:
        """发送告警到邮件"""
        if not self.to_addrs or not self.username:
            logger.debug("Email handler not configured, skipping")
            return False

        try:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = f"[{alert.level_name}] {alert.title}"
            msg["From"] = self.from_addr
            msg["To"] = ", ".join(self.to_addrs)

            # Plain text version
            text_content = f"""
Alert: {alert.title}

Level: {alert.level_name}
Source: {alert.source}
Time: {alert.timestamp.isoformat()}

Message:
{alert.message}

Metadata:
{json.dumps(alert.metadata, indent=2)}
"""
            msg.attach(MIMEText(text_content, "plain"))

            # HTML version
            html_content = f"""
<html>
<body>
<h2 style="color: {'red' if alert.level == AlertLevel.P0_CRITICAL else 'orange'}">
    [{alert.level_name}] {alert.title}
</h2>
<table>
<tr><td><b>Level:</b></td><td>{alert.level_name}</td></tr>
<tr><td><b>Source:</b></td><td>{alert.source}</td></tr>
<tr><td><b>Time:</b></td><td>{alert.timestamp.isoformat()}</td></tr>
</table>
<p><b>Message:</b><br>{alert.message}</p>
<p><b>Metadata:</b><br><pre>{json.dumps(alert.metadata, indent=2)}</pre></p>
</body>
</html>
"""
            msg.attach(MIMEText(html_content, "html"))

            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                if self.use_tls:
                    server.starttls()
                server.login(self.username, self.password)
                server.sendmail(self.from_addr, self.to_addrs, msg.as_string())

            logger.info(f"Alert email sent: {alert.id}")
            return True

        except Exception as e:
            logger.error(f"Failed to send email alert: {e}")
            return False

    def get_channel_name(self) -> str:
        return "email"


class WebhookHandler(AlertChannelHandler):
    """Webhook 告警处理器 (可选)"""

    def __init__(self, webhook_url: str = "", headers: dict[str, str] = None):
        self.webhook_url = webhook_url
        self.headers = headers or {"Content-Type": "application/json"}

    def send(self, alert: Alert) -> bool:
        """发送告警到 Webhook"""
        if not self.webhook_url:
            logger.debug("Webhook handler not configured, skipping")
            return False

        try:
            payload = json.dumps(alert.to_dict(), ensure_ascii=False).encode("utf-8")
            request = Request(
                self.webhook_url,
                data=payload,
                headers=self.headers,
                method="POST"
            )

            with urlopen(request, timeout=10) as response:
                if response.status < 400:
                    logger.info(f"Alert webhook sent: {alert.id}")
                    return True
                else:
                    logger.warning(f"Webhook returned status {response.status}")
                    return False

        except URLError as e:
            logger.error(f"Failed to send webhook alert: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error sending webhook: {e}")
            return False

    def get_channel_name(self) -> str:
        return "webhook"


class AlertRule:
    """告警规则"""

    def __init__(
        self,
        name: str,
        condition: Callable[[], bool],
        level: AlertLevel,
        title: str,
        message_template: str,
        cooldown_seconds: int = 300,
    ):
        self.name = name
        self.condition = condition
        self.level = level
        self.title = title
        self.message_template = message_template
        self.cooldown_seconds = cooldown_seconds
        self.last_triggered: datetime | None = None

    def should_fire(self) -> bool:
        """检查是否应该触发告警"""
        if not self.condition():
            return False

        if self.last_triggered is None:
            return True

        # 检查冷却时间
        elapsed = (datetime.now() - self.last_triggered).total_seconds()
        return elapsed >= self.cooldown_seconds

    def trigger(self, **kwargs) -> Alert:
        """触发告警"""
        self.last_triggered = datetime.now()
        message = self.message_template.format(**kwargs)
        return Alert(
            id=f"alert_{self.name}_{int(time.time())}",
            level=self.level,
            title=self.title,
            message=message,
            source=f"rule:{self.name}",
            metadata=kwargs,
        )


class AlertManager:
    """
    告警管理器

    提供统一的告警发送、多渠道分发、规则管理功能。

    Attributes:
        enabled_channels: 启用的告警渠道
        min_level: 最低告警级别

    Example:
        >>> # 初始化
        >>> mgr = AlertManager()
        >>>
        >>> # 发送告警
        >>> mgr.send_alert(
        ...     level=AlertLevel.P1_HIGH,
        ...     title="性能下降",
        ...     message="CPU 使用率超过 90%",
        ...     source="monitor"
        ... )
        >>>
        >>> # 添加自定义规则
        >>> mgr.add_rule(AlertRule(
        ...     name="high_load",
        ...     condition=lambda: psutil.cpu_percent() > 90,
        ...     level=AlertLevel.P1_HIGH,
        ...     title="高负载告警",
        ...     message_template="CPU 使用率: {}%",
        ... ))
    """

    def __init__(
        self,
        enabled_channels: list[AlertChannel] = None,
        min_level: AlertLevel = AlertLevel.P3_LOW,
        async_send: bool = True,
        queue_size: int = 100,
    ):
        """
        初始化告警管理器

        Args:
            enabled_channels: 启用的渠道列表
            min_level: 最低告警级别 (低于此级别的告警将被过滤)
            async_send: 是否异步发送
            queue_size: 异步队列大小
        """
        self.enabled_channels = enabled_channels or [
            AlertChannel.CONSOLE,
            AlertChannel.LOG_FILE,
        ]
        self.min_level = min_level
        self._handlers: dict[AlertChannel, AlertChannelHandler] = {}
        self._rules: dict[str, AlertRule] = {}
        self._alert_history: list[Alert] = []
        self._max_history = 1000

        # 异步发送
        self.async_send = async_send
        self._queue: Queue | None = None
        self._worker_thread: threading.Thread | None = None

        # 初始化默认处理器
        self._init_default_handlers()

        # 启动异步 worker
        if async_send:
            self._start_worker(queue_size)

    def _init_default_handlers(self):
        """初始化默认处理器"""
        # Console handler (always available)
        self._handlers[AlertChannel.CONSOLE] = ConsoleHandler()

        # Log file handler (always available)
        self._handlers[AlertChannel.LOG_FILE] = LogFileHandler()

    def add_handler(self, channel: AlertChannel, handler: AlertChannelHandler):
        """添加告警渠道处理器"""
        self._handlers[channel] = handler
        if channel not in self.enabled_channels:
            self.enabled_channels.append(channel)
        logger.info(f"Added handler for channel: {channel.name}")

    def remove_handler(self, channel: AlertChannel):
        """移除告警渠道处理器"""
        if channel in self._handlers:
            del self._handlers[channel]
        if channel in self.enabled_channels:
            self.enabled_channels.remove(channel)

    def configure_email(
        self,
        smtp_host: str = "smtp.gmail.com",
        smtp_port: int = 587,
        username: str = "",
        password: str = "",
        from_addr: str = "",
        to_addrs: list[str] = None,
    ):
        """配置邮件告警"""
        handler = EmailHandler(
            smtp_host=smtp_host,
            smtp_port=smtp_port,
            username=username,
            password=password,
            from_addr=from_addr,
            to_addrs=to_addrs,
        )
        self.add_handler(AlertChannel.EMAIL, handler)

    def configure_webhook(self, webhook_url: str, headers: dict[str, str] = None):
        """配置 Webhook 告警"""
        handler = WebhookHandler(webhook_url=webhook_url, headers=headers)
        self.add_handler(AlertChannel.WEBHOOK, handler)

    def add_rule(self, rule: AlertRule):
        """添加告警规则"""
        self._rules[rule.name] = rule
        logger.info(f"Added alert rule: {rule.name}")

    def remove_rule(self, name: str):
        """移除告警规则"""
        if name in self._rules:
            del self._rules[name]

    def check_rules(self) -> list[Alert]:
        """检查所有规则并返回触发的告警"""
        triggered = []
        for rule in self._rules.values():
            if rule.should_fire():
                alert = rule.trigger()
                triggered.append(alert)
        return triggered

    def _start_worker(self, queue_size: int):
        """启动异步工作线程"""
        self._queue = Queue(maxsize=queue_size)

        def worker():
            while True:
                try:
                    alert = self._queue.get(timeout=1)
                    self._send_alert_sync(alert)
                    self._queue.task_done()
                except Exception:
                    continue

        self._worker_thread = threading.Thread(target=worker, daemon=True)
        self._worker_thread.start()

    def send_alert(
        self,
        level: AlertLevel,
        title: str,
        message: str,
        source: str = "system",
        tags: dict[str, str] = None,
        metadata: dict[str, Any] = None,
    ) -> str | None:
        """
        发送告警

        Args:
            level: 告警级别
            title: 告警标题
            message: 告警消息
            source: 告警来源
            tags: 告警标签
            metadata: 告警元数据

        Returns:
            告警 ID，如果被过滤则返回 None
        """
        # 过滤低级别告警
        if level > self.min_level:
            return None

        alert = Alert(
            id=f"alert_{int(time.time() * 1000)}",
            level=level,
            title=title,
            message=message,
            source=source,
            tags=tags or {},
            metadata=metadata or {},
        )

        # 添加到历史
        self._alert_history.append(alert)
        if len(self._alert_history) > self._max_history:
            self._alert_history = self._alert_history[-self._max_history:]

        if self.async_send and self._queue:
            try:
                self._queue.put(alert, block=False)
                return alert.id
            except Full:
                logger.warning("Alert queue full, dropping alert")
                return None
        else:
            return self._send_alert_sync(alert)

    def _send_alert_sync(self, alert: Alert) -> str:
        """同步发送告警到所有渠道"""
        for channel in self.enabled_channels:
            handler = self._handlers.get(channel)
            if handler:
                try:
                    handler.send(alert)
                except Exception as e:
                    logger.error(f"Failed to send alert via {channel.name}: {e}")

        return alert.id

    def get_alerts(
        self,
        level: AlertLevel = None,
        source: str = None,
        since: datetime = None,
        limit: int = 100,
    ) -> list[Alert]:
        """查询告警历史"""
        results = self._alert_history

        if level is not None:
            results = [a for a in results if a.level == level]

        if source:
            results = [a for a in results if source in a.source]

        if since:
            results = [a for a in results if a.timestamp >= since]

        return results[-limit:]

    def get_alert_stats(self) -> dict[str, Any]:
        """获取告警统计"""
        if not self._alert_history:
            return {"total": 0, "by_level": {}}

        by_level = {}
        for level in AlertLevel:
            count = len([a for a in self._alert_history if a.level == level])
            by_level[level.name] = count

        return {
            "total": len(self._alert_history),
            "by_level": by_level,
            "enabled_channels": [c.name for c in self.enabled_channels],
            "active_rules": len(self._rules),
        }

    def clear_history(self):
        """清除告警历史"""
        self._alert_history.clear()


# === 预定义告警规则 ===

class AlertRules:
    """预定义告警规则工厂"""

    @staticmethod
    def heartbeat_stopped(cooldown: int = 60) -> AlertRule:
        """心跳停止告警"""
        _last_heartbeat = {"time": datetime.now()}

        def check() -> bool:
            elapsed = (datetime.now() - _last_heartbeat["time"]).total_seconds()
            return elapsed > 30  # 超过 30 秒无心跳

        return AlertRule(
            name="heartbeat_stopped",
            condition=check,
            level=AlertLevel.P0_CRITICAL,
            title="心跳停止",
            message_template="系统心跳已停止超过 30 秒",
            cooldown_seconds=cooldown,
        )

    @staticmethod
    def sync_failed(error_count_threshold: int = 5) -> AlertRule:
        """同步失败告警"""
        _error_count = {"count": 0}

        def check() -> bool:
            return _error_count["count"] >= error_count_threshold

        return AlertRule(
            name="sync_failed",
            condition=check,
            level=AlertLevel.P1_HIGH,
            title="同步失败",
            message_template="同步失败次数: {}",
            cooldown_seconds=300,
        )

    @staticmethod
    def high_load(load_threshold: float = 0.90) -> AlertRule:
        """高负载告警"""
        def check() -> bool:
            try:
                # 尝试从 health_manager 获取负载
                from system_loader import ModuleLoaders
                health_mgr_class = ModuleLoaders.load_health_manager()
                if health_mgr_class:
                    health_mgr = health_mgr_class()
                    health = health_mgr.evaluate_system_health()
                    return health.get("load", 0) >= load_threshold
            except Exception:
                pass
            return False

        return AlertRule(
            name="high_load",
            condition=check,
            level=AlertLevel.P1_HIGH,
            title="系统负载过高",
            message_template=f"系统负载超过 {load_threshold:.0%}",
            cooldown_seconds=300,
        )

    @staticmethod
    def disk_space_low(threshold: float = 0.90) -> AlertRule:
        """磁盘空间不足告警"""
        def check() -> bool:
            try:
                import shutil
                usage = shutil.disk_usage("/")
                return (usage.used / usage.total) >= threshold
            except Exception:
                return False

        return AlertRule(
            name="disk_space_low",
            condition=check,
            level=AlertLevel.P1_HIGH,
            title="磁盘空间不足",
            message_template=f"磁盘使用率超过 {threshold:.0%}",
            cooldown_seconds=600,
        )

    @staticmethod
    def error_rate_spike(threshold: float = 0.10, window_seconds: int = 60) -> AlertRule:
        """错误率飙升告警"""
        _recent_errors = []

        def check() -> bool:
            now = datetime.now()
            # 清理旧数据
            nonlocal _recent_errors
            _recent_errors = [
                t for t in _recent_errors
                if (now - t).total_seconds() < window_seconds
            ]
            # 简化实现：假设有错误记录机制
            return len(_recent_errors) > 10

        return AlertRule(
            name="error_rate_spike",
            condition=check,
            level=AlertLevel.P2_MEDIUM,
            title="错误率飙升",
            message_template="过去 {} 秒内错误数: {}".format(window_seconds, "{}"),
            cooldown_seconds=120,
        )


# === 全局告警管理器实例 ===

_default_manager: AlertManager | None = None


def get_alert_manager() -> AlertManager:
    """获取全局告警管理器实例"""
    global _default_manager
    if _default_manager is None:
        _default_manager = AlertManager(
            enabled_channels=[
                AlertChannel.CONSOLE,
                AlertChannel.LOG_FILE,
            ],
            min_level=AlertLevel.P3_LOW,
            async_send=True,
        )
    return _default_manager


def send_alert(
    level: AlertLevel,
    title: str,
    message: str,
    source: str = "system",
    **kwargs,
) -> str | None:
    """快捷告警发送函数"""
    return get_alert_manager().send_alert(
        level=level,
        title=title,
        message=message,
        source=source,
        **kwargs,
    )


if __name__ == "__main__":
    # 测试告警系统
    logging.basicConfig(level=logging.INFO)

    # 创建告警管理器
    mgr = AlertManager(
        enabled_channels=[AlertChannel.CONSOLE, AlertChannel.LOG_FILE],
        min_level=AlertLevel.P3_LOW,
    )

    # 发送不同级别的告警
    print("\n=== Testing Alert Levels ===\n")

    mgr.send_alert(
        level=AlertLevel.P0_CRITICAL,
        title="系统崩溃",
        message="数据库连接失败，需要立即处理",
        source="test",
    )

    mgr.send_alert(
        level=AlertLevel.P1_HIGH,
        title="功能失效",
        message="支付模块响应超时",
        source="test",
    )

    mgr.send_alert(
        level=AlertLevel.P2_MEDIUM,
        title="性能下降",
        message="API 响应时间超过 2 秒",
        source="test",
    )

    mgr.send_alert(
        level=AlertLevel.P3_LOW,
        title="警告信息",
        message="内存使用率达到 70%",
        source="test",
    )

    # 测试告警统计
    print("\n=== Alert Stats ===\n")
    print(json.dumps(mgr.get_alert_stats(), indent=2))

    # 测试告警查询
    print("\n=== Recent Alerts ===\n")
    alerts = mgr.get_alerts(limit=10)
    for alert in alerts:
        print(f"[{alert.level_name}] {alert.title} - {alert.message}")

    print("\n✅ Alert system test completed")
