#!/usr/bin/env python3
"""
DEPRECATED (RFC-012/RFC-013): Use 08-infrastructure/02-systems/phase3/bus/ instead.
This module is retained for backward-compat only. Do NOT add new subscribers here.

Secure Event Bus with Authentication and Authorization

This module provides a secure event bus implementation with:
- Token-based authentication using existing auth module
- Topic-level permission control
- Message signature verification
- Rate limiting (DoS protection)
- Audit logging

Author: Team Beta (Infrastructure)
Task: SEC-002 Event Bus 认证机制
Date: 2026-02-24
"""

import hashlib
import hmac
import json
import logging
import os
import re

# Import from existing auth module
import sys
import time
import uuid
from collections import deque
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from threading import Lock
from typing import Any

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "03-core" / "Security"))

from auth import (
    AuthError,
    Capability,
    PermissionDeniedError,
    Token,
    TokenAuthenticator,
    TokenExpiredError,
    TokenInvalidError,
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AuditLevel(Enum):
    """Audit log levels"""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class AuditAction(Enum):
    """Audit action types"""
    SUBSCRIBE = "SUBSCRIBE"
    UNSUBSCRIBE = "UNSUBSCRIBE"
    PUBLISH = "PUBLISH"
    AUTH_FAILURE = "AUTH_FAILURE"
    RATE_LIMIT = "RATE_LIMIT"
    SIGNATURE_FAILURE = "SIGNATURE_FAILURE"
    PERMISSION_DENIED = "PERMISSION_DENIED"


@dataclass
class AuditEntry:
    """Represents an audit log entry"""
    timestamp: datetime
    action: AuditAction
    agent_id: str
    topic: str
    details: dict[str, Any]
    level: AuditLevel = AuditLevel.INFO
    event_id: str = field(default_factory=lambda: str(uuid.uuid4()))


@dataclass
class AgentIdentity:
    """Represents an authenticated agent's identity"""
    agent_id: str
    agent_type: str  # e.g., "system", "worker", "auditor"
    token: Token
    authenticated_at: datetime


@dataclass
class Subscription:
    """Represents an active subscription"""
    subscription_id: str
    topic: str
    callback: Callable
    identity: AgentIdentity
    created_at: datetime
    is_active: bool = True


@dataclass
class SecureEvent:
    """
    Secure event with authentication and signature.

    Attributes:
        event_id: Unique event identifier
        trace_id: Trace ID for request tracking
        topic: Event topic/channel
        sender: Sender agent ID
        receiver: Target receiver (or "*" for broadcast)
        intent: Event intent/purpose
        payload: Event data
        signature: HMAC signature for integrity
        timestamp: Event creation timestamp
        ttl: Time to live in seconds
    """
    event_id: str
    trace_id: str
    topic: str
    sender: str
    receiver: str
    intent: str
    payload: dict[str, Any]
    signature: str = ""
    timestamp: float = field(default_factory=time.time)
    ttl: int = 300  # 5 minutes default


class RateLimiter:
    """
    Token bucket rate limiter for DoS protection.

    Implements per-agent rate limiting with configurable limits.
    """

    def __init__(
        self,
        max_requests: int = 100,
        window_seconds: int = 60,
        burst_size: int = 20
    ):
        """
        Initialize rate limiter.

        Args:
            max_requests: Maximum requests per window
            window_seconds: Time window in seconds
            burst_size: Maximum burst size
        """
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.burst_size = burst_size

        # Per-agent rate limiting
        self._buckets: dict[str, deque] = {}
        self._lock = Lock()

    def allow(self, agent_id: str) -> bool:
        """
        Check if request is allowed for agent.

        Args:
            agent_id: Agent identifier

        Returns:
            True if allowed, False if rate limited
        """
        with self._lock:
            now = time.time()

            # Initialize bucket for new agent
            if agent_id not in self._buckets:
                self._buckets[agent_id] = deque()

            bucket = self._buckets[agent_id]

            # Remove expired entries
            window_start = now - self.window_seconds
            while bucket and bucket[0] < window_start:
                bucket.popleft()

            # Check rate limit
            if len(bucket) >= self.max_requests:
                return False

            # Check burst limit (requests in last second)
            one_second_ago = now - 1
            recent_count = sum(1 for t in bucket if t > one_second_ago)
            if recent_count >= self.burst_size:
                return False

            # Allow request
            bucket.append(now)
            return True

    def get_remaining(self, agent_id: str) -> int:
        """Get remaining requests for agent"""
        with self._lock:
            if agent_id not in self._buckets:
                return self.max_requests

            now = time.time()
            bucket = self._buckets[agent_id]
            window_start = now - self.window_seconds

            # Count valid entries
            count = sum(1 for t in bucket if t >= window_start)
            return max(0, self.max_requests - count)


class AuditLogger:
    """
    Audit logger for security events.

    Records all authentication, authorization, and event actions.
    """

    def __init__(
        self,
        log_path: str | None = None,
        max_entries: int = 10000,
        retention_days: int = 30
    ):
        """
        Initialize audit logger.

        Args:
            log_path: Path to audit log file (None = memory only)
            max_entries: Maximum entries to keep in memory
            retention_days: Log retention period
        """
        self.log_path = log_path
        self.max_entries = max_entries
        self.retention_days = retention_days

        self._entries: deque[AuditEntry] = deque(maxlen=max_entries)
        self._lock = Lock()

        # Load existing logs if available
        if log_path and Path(log_path).exists():
            self._load_logs()

    def log(
        self,
        action: AuditAction,
        agent_id: str,
        topic: str,
        details: dict[str, Any],
        level: AuditLevel = AuditLevel.INFO,
        event_id: str | None = None
    ) -> AuditEntry:
        """
        Log an audit entry.

        Args:
            action: Action type
            agent_id: Agent identifier
            topic: Event topic
            details: Additional details
            level: Log level
            event_id: Optional event ID

        Returns:
            The created audit entry
        """
        entry = AuditEntry(
            timestamp=datetime.utcnow(),
            action=action,
            agent_id=agent_id,
            topic=topic,
            details=details,
            level=level,
            event_id=event_id or str(uuid.uuid4())
        )

        with self._lock:
            self._entries.append(entry)

            # Persist if configured
            if self.log_path:
                self._persist_entry(entry)

        # Also log to standard logging
        log_msg = f"[AUDIT] {action.value} | {agent_id} | {topic} | {details}"
        if level == AuditLevel.ERROR:
            logger.error(log_msg)
        elif level == AuditLevel.CRITICAL:
            logger.critical(log_msg)
        elif level == AuditLevel.WARNING:
            logger.warning(log_msg)
        else:
            logger.info(log_msg)

        return entry

    def log_subscribe(self, subscription: Subscription):
        """Log subscription event"""
        return self.log(
            action=AuditAction.SUBSCRIBE,
            agent_id=subscription.identity.agent_id,
            topic=subscription.topic,
            details={
                "subscription_id": subscription.subscription_id,
                "agent_type": subscription.identity.agent_type
            }
        )

    def log_publish(self, event: SecureEvent, success: bool = True):
        """Log publish event"""
        action = AuditAction.PUBLISH if success else AuditAction.AUTH_FAILURE
        return self.log(
            action=action,
            agent_id=event.sender,
            topic=event.topic,
            details={
                "event_id": event.event_id,
                "trace_id": event.trace_id,
                "success": success
            }
        )

    def log_auth_failure(self, agent_id: str, topic: str, reason: str):
        """Log authentication failure"""
        return self.log(
            action=AuditAction.AUTH_FAILURE,
            agent_id=agent_id,
            topic=topic,
            details={"reason": reason},
            level=AuditLevel.WARNING
        )

    def log_rate_limit(self, agent_id: str, topic: str):
        """Log rate limit event"""
        return self.log(
            action=AuditAction.RATE_LIMIT,
            agent_id=agent_id,
            topic=topic,
            details={"remaining": 0},
            level=AuditLevel.WARNING
        )

    def log_signature_failure(self, event_id: str, agent_id: str, reason: str):
        """Log signature verification failure"""
        return self.log(
            action=AuditAction.SIGNATURE_FAILURE,
            agent_id=agent_id,
            topic="N/A",
            details={
                "event_id": event_id,
                "reason": reason
            },
            level=AuditLevel.CRITICAL
        )

    def log_permission_denied(self, agent_id: str, topic: str, action: str):
        """Log permission denied event"""
        return self.log(
            action=AuditAction.PERMISSION_DENIED,
            agent_id=agent_id,
            topic=topic,
            details={"attempted_action": action},
            level=AuditLevel.WARNING
        )

    def get_entries(
        self,
        agent_id: str | None = None,
        action: AuditAction | None = None,
        since: datetime | None = None,
        limit: int = 100
    ) -> list[AuditEntry]:
        """
        Query audit entries.

        Args:
            agent_id: Filter by agent
            action: Filter by action type
            since: Filter by time
            limit: Max results

        Returns:
            List of matching entries
        """
        with self._lock:
            entries = list(self._entries)

        # Apply filters
        if agent_id:
            entries = [e for e in entries if e.agent_id == agent_id]
        if action:
            entries = [e for e in entries if e.action == action]
        if since:
            entries = [e for e in entries if e.timestamp >= since]

        return entries[-limit:]

    def _persist_entry(self, entry: AuditEntry):
        """Persist entry to file"""
        # Implementation for file persistence
        pass

    def _load_logs(self):
        """Load logs from file"""
        # Implementation for loading logs
        pass


class TopicPermissions:
    """
    Topic-level permission configuration.

    Manages permissions for event topics using pattern matching.
    """

    # Default permissions
    DEFAULT_PERMISSIONS = {
        # System topics - internal only
        "system.#": {
            "subscribe": ["system", "auditor"],
            "publish": ["system"]
        },
        # Economy topics
        "economy.#": {
            "subscribe": ["system", "economy", "auditor"],
            "publish": ["economy"]
        },
        # Agent-specific topics
        "agent.#": {
            "subscribe": ["*"],  # Any authenticated agent
            "publish": ["{agent_id}"]  # Only the agent itself
        },
        # Public topics - read only
        "public.#": {
            "subscribe": ["*"],
            "publish": ["system"]
        },
        # Governance topics
        "governance.#": {
            "subscribe": ["system", "governance", "auditor"],
            "publish": ["governance", "system"]
        }
    }

    def __init__(self, config_path: str | None = None):
        """
        Initialize topic permissions.

        Args:
            config_path: Path to YAML config file (optional)
        """
        self._permissions: dict[str, dict] = dict(self.DEFAULT_PERMISSIONS)
        self._lock = Lock()

        if config_path:
            self._load_config(config_path)

    def _load_config(self, config_path: str):
        """Load permissions from YAML config"""
        try:
            import yaml
            with open(config_path) as f:
                config = yaml.safe_load(f)
                if config and "permissions" in config:
                    with self._lock:
                        self._permissions.update(config["permissions"])
                    logger.info(f"Loaded permissions config from {config_path}")
        except FileNotFoundError:
            logger.warning(f"Permission config not found: {config_path}")
        except Exception as e:
            logger.error(f"Failed to load permission config: {e}")

    def can_subscribe(self, agent_type: str, topic: str, agent_id: str | None = None) -> bool:
        """
        Check if agent can subscribe to topic.

        Args:
            agent_type: Type of agent
            topic: Topic pattern
            agent_id: Specific agent ID (for template matching)

        Returns:
            True if allowed
        """
        return self._check_permission(
            agent_type=agent_type,
            topic=topic,
            action="subscribe",
            agent_id=agent_id
        )

    def can_publish(self, agent_type: str, topic: str, agent_id: str | None = None) -> bool:
        """
        Check if agent can publish to topic.

        Args:
            agent_type: Type of agent
            topic: Topic pattern
            agent_id: Specific agent ID

        Returns:
            True if allowed
        """
        return self._check_permission(
            agent_type=agent_type,
            topic=topic,
            action="publish",
            agent_id=agent_id
        )

    def _check_permission(
        self,
        agent_type: str,
        topic: str,
        action: str,
        agent_id: str | None = None
    ) -> bool:
        """
        Check permission for action on topic.

        Uses pattern matching with wildcards (# for multi-level, + for single-level).
        """
        with self._lock:
            for pattern, perms in self._permissions.items():
                if self._match_pattern(topic, pattern):
                    allowed = perms.get(action, [])

                    # Check if agent type is allowed
                    if "*" in allowed:
                        return True

                    # Check with template substitution
                    for allowed_type in allowed:
                        if allowed_type == agent_type:
                            return True
                        # Template substitution (e.g., {agent_id})
                        if agent_id and "{" in allowed_type:
                            substituted = allowed_type.replace("{agent_id}", agent_id)
                            if substituted == agent_type:
                                return True

        return False

    def _match_pattern(self, topic: str, pattern: str) -> bool:
        """
        Match topic against pattern.

        Patterns:
            # matches zero or more levels
            + matches exactly one level
        """
        # Convert pattern to regex
        regex_parts = []
        for part in pattern.split("."):
            if part == "#":
                regex_parts.append(".*")
            elif part == "+":
                regex_parts.append("[^.]+")
            else:
                regex_parts.append(re.escape(part))

        regex = "^" + "\\.".join(regex_parts) + "$"
        return bool(re.match(regex, topic))

    def add_permission(self, pattern: str, subscribe: list[str], publish: list[str]):
        """Add or update permission rule"""
        with self._lock:
            self._permissions[pattern] = {
                "subscribe": subscribe,
                "publish": publish
            }


class Credentials:
    """
    Credentials container for authentication.

    Wraps token and additional credential data.
    """

    def __init__(
        self,
        token: str,
        agent_id: str,
        agent_type: str,
        signature_key: str | None = None
    ):
        """
        Initialize credentials.

        Args:
            token: Authentication token
            agent_id: Agent identifier
            agent_type: Agent type (e.g., "system", "worker")
            signature_key: Optional key for message signing
        """
        self.token = token
        self.agent_id = agent_id
        self.agent_type = agent_type
        self.signature_key = signature_key or os.urandom(32).hex()

    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            "agent_id": self.agent_id,
            "agent_type": self.agent_type,
            "has_token": bool(self.token),
            "has_signature_key": bool(self.signature_key)
        }


class AuthenticationError(AuthError):
    """Raised when authentication fails"""
    pass


class AuthorizationError(PermissionDeniedError):
    """Raised when authorization fails"""
    pass


class RateLimitError(AuthError):
    """Raised when rate limit exceeded"""
    pass


class SignatureError(AuthError):
    """Raised when signature verification fails"""
    pass


class SecureEventBus:
    """
    Secure Event Bus with authentication and authorization.

    Features:
    - Token-based authentication
    - Topic-level permission control
    - Message signature verification
    - Rate limiting (DoS protection)
    - Comprehensive audit logging

    Usage:
        bus = SecureEventBus(authenticator=my_auth)

        # Subscribe with credentials
        creds = Credentials(token, agent_id, agent_type)
        sub = bus.subscribe("agent.my_agent.tasks", callback, creds)

        # Publish with credentials
        bus.publish("agent.my_agent.tasks", {
            "sender": "dispatcher",
            "receiver": "my_agent",
            "intent": "execute",
            "payload": {"task": "compute"}
        }, creds)
    """

    def __init__(
        self,
        authenticator: TokenAuthenticator | None = None,
        server_secret: str | None = None,
        permissions_config: str | None = None,
        audit_log_path: str | None = None,
        rate_limit_requests: int = 100,
        rate_limit_window: int = 60
    ):
        """
        Initialize secure event bus.

        Args:
            authenticator: TokenAuthenticator instance (creates default if None)
            server_secret: Secret for signing (required if no authenticator)
            permissions_config: Path to permissions YAML config
            audit_log_path: Path to audit log file
            rate_limit_requests: Max requests per window
            rate_limit_window: Rate limit window in seconds
        """
        # Authentication
        if authenticator:
            self.authenticator = authenticator
        elif server_secret:
            self.authenticator = TokenAuthenticator(server_secret=server_secret)
        else:
            self.authenticator = TokenAuthenticator(
                server_secret=os.environ.get("SHAREDBRAIN_EVENT_BUS_SECRET", "dev-secret")
            )

        self.server_secret = self.authenticator.server_secret

        # Subscription management
        self._subscribers: dict[str, list[Subscription]] = {}
        self._subscriptions: dict[str, Subscription] = {}
        self._lock = Lock()

        # Dead letter queue
        self.dlq: deque[SecureEvent] = deque(maxlen=1000)

        # Rate limiting
        self.rate_limiter = RateLimiter(
            max_requests=rate_limit_requests,
            window_seconds=rate_limit_window
        )

        # Audit logging
        self.audit_logger = AuditLogger(log_path=audit_log_path)

        # Topic permissions
        self.topic_permissions = TopicPermissions(config_path=permissions_config)

        # Statistics
        self._stats = {
            "events_published": 0,
            "events_delivered": 0,
            "auth_failures": 0,
            "rate_limited": 0,
            "signature_failures": 0
        }

    def subscribe(
        self,
        topic: str,
        callback: Callable,
        credentials: Credentials
    ) -> Subscription:
        """
        Subscribe to a topic with authentication.

        Args:
            topic: Topic pattern to subscribe to
            callback: Function to call with events
            credentials: Agent credentials

        Returns:
            Subscription object

        Raises:
            AuthenticationError: If authentication fails
            AuthorizationError: If not authorized for topic
        """
        # Check for empty/missing token
        if not credentials.token or not credentials.token.strip():
            self.audit_logger.log_auth_failure(
                agent_id=credentials.agent_id,
                topic=topic,
                reason="Missing token"
            )
            raise AuthenticationError("Missing authentication token")

        # Authenticate
        try:
            token = self.authenticator.authenticate(
                token_str=credentials.token,
                required_capability=Capability.READ,
                resource=f"event_bus:{topic}"
            )
        except TokenExpiredError as e:
            self.audit_logger.log_auth_failure(
                agent_id=credentials.agent_id,
                topic=topic,
                reason="Token expired"
            )
            raise AuthenticationError(f"Token expired: {e}") from e
        except TokenInvalidError as e:
            self.audit_logger.log_auth_failure(
                agent_id=credentials.agent_id,
                topic=topic,
                reason="Invalid token"
            )
            raise AuthenticationError(f"Invalid token: {e}") from e
        except PermissionDeniedError as e:
            self.audit_logger.log_permission_denied(
                agent_id=credentials.agent_id,
                topic=topic,
                action="subscribe"
            )
            raise AuthorizationError(f"Not authorized: {e}") from e

        # Create identity
        identity = AgentIdentity(
            agent_id=credentials.agent_id,
            agent_type=credentials.agent_type,
            token=token,
            authenticated_at=datetime.utcnow()
        )

        # Check topic permission
        if not self.topic_permissions.can_subscribe(
            agent_type=identity.agent_type,
            topic=topic,
            agent_id=identity.agent_id
        ):
            self.audit_logger.log_permission_denied(
                agent_id=identity.agent_id,
                topic=topic,
                action="subscribe"
            )
            raise AuthorizationError(
                f"Agent {identity.agent_id} cannot subscribe to {topic}"
            )

        # Create subscription
        subscription = Subscription(
            subscription_id=str(uuid.uuid4()),
            topic=topic,
            callback=callback,
            identity=identity,
            created_at=datetime.utcnow()
        )

        # Register subscription
        with self._lock:
            if topic not in self._subscribers:
                self._subscribers[topic] = []
            self._subscribers[topic].append(subscription)
            self._subscriptions[subscription.subscription_id] = subscription

        # Audit log
        self.audit_logger.log_subscribe(subscription)

        logger.info(f"[EventBus] {credentials.agent_id} subscribed to {topic}")
        return subscription

    def unsubscribe(self, subscription: Subscription) -> bool:
        """
        Unsubscribe from a topic.

        Args:
            subscription: Subscription to remove

        Returns:
            True if unsubscribed
        """
        with self._lock:
            # Remove from topic list
            if subscription.topic in self._subscribers:
                self._subscribers[subscription.topic] = [
                    s for s in self._subscribers[subscription.topic]
                    if s.subscription_id != subscription.subscription_id
                ]

            # Remove from subscription map
            if subscription.subscription_id in self._subscriptions:
                del self._subscriptions[subscription.subscription_id]

            subscription.is_active = False

        # Audit log
        self.audit_logger.log(
            action=AuditAction.UNSUBSCRIBE,
            agent_id=subscription.identity.agent_id,
            topic=subscription.topic,
            details={"subscription_id": subscription.subscription_id}
        )

        logger.info(f"[EventBus] {subscription.identity.agent_id} unsubscribed from {subscription.topic}")
        return True

    def publish(
        self,
        topic: str,
        message: dict[str, Any],
        credentials: Credentials,
        sign_message: bool = True
    ) -> SecureEvent:
        """
        Publish an event to a topic with authentication and authorization.

        Args:
            topic: Topic to publish to
            message: Event message dict (sender, receiver, intent, payload)
            credentials: Agent credentials
            sign_message: Whether to sign the message

        Returns:
            Published SecureEvent

        Raises:
            AuthenticationError: If authentication fails
            AuthorizationError: If not authorized for topic
            RateLimitError: If rate limit exceeded
            SignatureError: If message signing fails
        """
        # Check for empty/missing token
        if not credentials.token or not credentials.token.strip():
            self.audit_logger.log_auth_failure(
                agent_id=credentials.agent_id,
                topic=topic,
                reason="Missing token"
            )
            self._stats["auth_failures"] += 1
            raise AuthenticationError("Missing authentication token")

        # Authenticate
        try:
            token = self.authenticator.authenticate(
                token_str=credentials.token,
                required_capability=Capability.WRITE,
                resource=f"event_bus:{topic}"
            )
        except TokenExpiredError as e:
            self.audit_logger.log_auth_failure(
                agent_id=credentials.agent_id,
                topic=topic,
                reason="Token expired"
            )
            self._stats["auth_failures"] += 1
            raise AuthenticationError(f"Token expired: {e}") from e
        except TokenInvalidError as e:
            self.audit_logger.log_auth_failure(
                agent_id=credentials.agent_id,
                topic=topic,
                reason="Invalid token"
            )
            self._stats["auth_failures"] += 1
            raise AuthenticationError(f"Invalid token: {e}") from e
        except PermissionDeniedError as e:
            self.audit_logger.log_permission_denied(
                agent_id=credentials.agent_id,
                topic=topic,
                action="publish"
            )
            raise AuthorizationError(f"Not authorized: {e}") from e

        # Create identity
        identity = AgentIdentity(
            agent_id=credentials.agent_id,
            agent_type=credentials.agent_type,
            token=token,
            authenticated_at=datetime.utcnow()
        )

        # Rate limit check
        if not self.rate_limiter.allow(identity.agent_id):
            self.audit_logger.log_rate_limit(
                agent_id=identity.agent_id,
                topic=topic
            )
            self._stats["rate_limited"] += 1
            raise RateLimitError(
                f"Agent {identity.agent_id} rate limited on {topic}"
            )

        # Check topic permission
        if not self.topic_permissions.can_publish(
            agent_type=identity.agent_type,
            topic=topic,
            agent_id=identity.agent_id
        ):
            self.audit_logger.log_permission_denied(
                agent_id=identity.agent_id,
                topic=topic,
                action="publish"
            )
            raise AuthorizationError(
                f"Agent {identity.agent_id} cannot publish to {topic}"
            )

        # Build event
        event_dict = dict(message)
        if "trace_id" not in event_dict:
            event_dict["trace_id"] = str(uuid.uuid4())
        if "sender" not in event_dict:
            event_dict["sender"] = identity.agent_id

        # Create secure event
        event = SecureEvent(
            event_id=str(uuid.uuid4()),
            trace_id=event_dict.get("trace_id"),
            topic=topic,
            sender=event_dict.get("sender", identity.agent_id),
            receiver=event_dict.get("receiver", "*"),
            intent=event_dict.get("intent", ""),
            payload=event_dict.get("payload", {}),
            ttl=event_dict.get("ttl", 300)
        )

        # Sign message
        if sign_message:
            event.signature = self._sign_event(event, credentials)

        # Verify TTL
        if time.time() > event.timestamp + event.ttl:
            logger.warning(f"[EventBus] Event {event.event_id} expired before delivery")
            return event

        # Dispatch to subscribers
        self._dispatch(event)

        # Update stats
        self._stats["events_published"] += 1

        # Audit log
        self.audit_logger.log_publish(event, success=True)

        return event

    def _sign_event(self, event: SecureEvent, credentials: Credentials) -> str:
        """
        Sign an event for integrity verification.

        Args:
            event: Event to sign
            credentials: Credentials with signature key

        Returns:
            HMAC signature hex string
        """
        # Create message to sign
        message = json.dumps({
            "event_id": event.event_id,
            "trace_id": event.trace_id,
            "topic": event.topic,
            "sender": event.sender,
            "receiver": event.receiver,
            "intent": event.intent,
            "payload": event.payload,
            "timestamp": event.timestamp
        }, sort_keys=True)

        # Generate HMAC signature
        signature = hmac.new(
            credentials.signature_key.encode() if isinstance(credentials.signature_key, str) else credentials.signature_key,
            message.encode(),
            hashlib.sha256
        ).hexdigest()

        return signature

    def verify_signature(self, event: SecureEvent, credentials: Credentials) -> bool:
        """
        Verify event signature.

        Args:
            event: Event to verify
            credentials: Credentials with signature key

        Returns:
            True if signature valid
        """
        if not event.signature:
            return False

        expected_signature = self._sign_event(event, credentials)

        if not hmac.compare_digest(event.signature, expected_signature):
            self.audit_logger.log_signature_failure(
                event_id=event.event_id,
                agent_id=event.sender,
                reason="Signature mismatch"
            )
            self._stats["signature_failures"] += 1
            return False

        return True

    def _dispatch(self, event: SecureEvent):
        """
        Dispatch event to matching subscribers.

        Args:
            event: Event to dispatch
        """
        with self._lock:
            # Find matching subscribers
            matching_subscribers = []
            for topic, subscribers in self._subscribers.items():
                if self._topic_matches(event.topic, topic):
                    for sub in subscribers:
                        if sub.is_active:
                            matching_subscribers.append(sub)

        # Deliver to subscribers
        delivered = 0
        for subscriber in matching_subscribers:
            try:
                subscriber.callback(event)
                delivered += 1
            except Exception as e:
                logger.error(
                    f"[EventBus] Error delivering to {subscriber.identity.agent_id}: {e}"
                )
                # Add to dead letter queue
                self.dlq.append(event)

        self._stats["events_delivered"] += delivered

        if delivered == 0 and event.receiver != "*":
            # No subscribers, send to DLQ
            self.dlq.append(event)
            logger.debug(f"[EventBus] Event {event.event_id} sent to DLQ (no subscribers)")

    def _topic_matches(self, event_topic: str, subscription_pattern: str) -> bool:
        """
        Check if event topic matches subscription pattern.

        Supports wildcards:
            # matches zero or more levels
            + matches exactly one level
        """
        return self.topic_permissions._match_pattern(event_topic, subscription_pattern)

    def get_stats(self) -> dict:
        """Get bus statistics"""
        with self._lock:
            subscriber_count = sum(
                len(subs) for subs in self._subscribers.values()
            )

        return {
            **self._stats,
            "active_subscriptions": len(self._subscriptions),
            "topics": len(self._subscribers),
            "subscriber_count": subscriber_count,
            "dlq_size": len(self.dlq)
        }

    def get_audit_log(
        self,
        agent_id: str | None = None,
        action: AuditAction | None = None,
        since: datetime | None = None,
        limit: int = 100
    ) -> list[AuditEntry]:
        """Query audit log"""
        return self.audit_logger.get_entries(
            agent_id=agent_id,
            action=action,
            since=since,
            limit=limit
        )


# Backward compatibility wrapper
class EventBus(SecureEventBus):
    """
    Backward compatible EventBus that extends SecureEventBus.

    Maintains the original API while adding security features.
    Existing code continues to work, new code can use security features.
    """

    def __init__(self, secure: bool = False, **kwargs):
        """
        Initialize EventBus.

        Args:
            secure: Enable security features (default False for backward compat)
            **kwargs: Passed to SecureEventBus
        """
        if secure:
            super().__init__(**kwargs)
        else:
            # Backward compatible mode - minimal security
            super().__init__(
                server_secret="backward-compat-secret",
                **kwargs
            )

    def subscribe(self, receiver: str, callback: Callable):
        """
        Backward compatible subscribe.

        For secure subscribe, use subscribe_secure() or set secure=True.
        """
        # Create default credentials for backward compatibility
        creds = Credentials(
            token="",
            agent_id=receiver,
            agent_type="legacy"
        )

        try:
            # Try secure subscribe first
            return super().subscribe(
                topic=f"agent.{receiver}",
                callback=callback,
                credentials=creds
            )
        except (AuthenticationError, AuthorizationError):
            # Fall back to legacy mode
            logger.warning(f"[EventBus] Legacy subscribe for {receiver}")
            with self._lock:
                if receiver not in self._subscribers:
                    self._subscribers[receiver] = []
                self._subscribers[receiver].append(
                    Subscription(
                        subscription_id=str(uuid.uuid4()),
                        topic=receiver,
                        callback=callback,
                        identity=AgentIdentity(
                            agent_id=receiver,
                            agent_type="legacy",
                            token=None,
                            authenticated_at=datetime.utcnow()
                        ),
                        created_at=datetime.utcnow()
                    )
                )

    def publish(self, event_dict: dict[str, Any]):
        """
        Backward compatible publish.

        For secure publish, use publish_secure() or set secure=True.
        """
        # Create default credentials
        creds = Credentials(
            token="",
            agent_id=event_dict.get("sender", "legacy"),
            agent_type="legacy"
        )

        try:
            # Try secure publish
            return super().publish(
                topic=event_dict.get("receiver", "public"),
                message=event_dict,
                credentials=creds,
                sign_message=False  # Legacy mode doesn't sign
            )
        except (AuthenticationError, AuthorizationError, RateLimitError):
            # Fall back to legacy mode
            logger.warning("[EventBus] Legacy publish mode")

            if "trace_id" not in event_dict:
                event_dict["trace_id"] = str(uuid.uuid4())

            # Import HiveEvent from original event_bus module
            import importlib
            event_bus_module = importlib.import_module("hive.event_bus")
            HiveEvent = event_bus_module.HiveEvent

            event = HiveEvent(**event_dict)

            receiver = event.receiver
            if receiver in self._subscribers:
                for sub in self._subscribers[receiver]:
                    # Handle both legacy callbacks and Subscription objects
                    callback = sub.callback if hasattr(sub, 'callback') else sub
                    try:
                        callback(event)
                    except Exception as e:
                        logger.error(f"[EventBus] Error in subscriber {receiver}: {e}")
                        self.dlq.append(event)
            else:
                self.dlq.append(event)


# Convenience functions for secure event bus
_default_bus: SecureEventBus | None = None


def get_secure_bus(
    server_secret: str | None = None,
    permissions_config: str | None = None,
    **kwargs
) -> SecureEventBus:
    """Get or create default secure event bus"""
    global _default_bus
    if _default_bus is None:
        _default_bus = SecureEventBus(
            server_secret=server_secret or os.environ.get("SHAREDBRAIN_EVENT_BUS_SECRET"),
            permissions_config=permissions_config,
            **kwargs
        )
    return _default_bus


def subscribe_secure(
    topic: str,
    callback: Callable,
    credentials: Credentials
) -> Subscription:
    """Subscribe securely to a topic"""
    bus = get_secure_bus()
    return bus.subscribe(topic, callback, credentials)


def publish_secure(
    topic: str,
    message: dict[str, Any],
    credentials: Credentials
) -> SecureEvent:
    """Publish securely to a topic"""
    bus = get_secure_bus()
    return bus.publish(topic, message, credentials)
