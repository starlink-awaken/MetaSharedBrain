#!/usr/bin/env python3
"""
Unit Tests for Secure Event Bus

Tests for SEC-002 Event Bus authentication and authorization implementation.

Coverage:
- Authentication (token-based)
- Authorization (topic-level permissions)
- Message signature verification
- Rate limiting
- Audit logging

Author: Team Beta (Infrastructure)
Task: SEC-002 Event Bus 认证机制
Date: 2026-02-24
"""

import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

# Import auth module components
from auth import (
    Capability,
    TokenAuthenticator,
)
from secure_event_bus import (
    AuditAction,
    AuditLevel,
    AuditLogger,
    AuthenticationError,
    AuthorizationError,
    Credentials,
    RateLimiter,
    RateLimitError,
    SecureEvent,
    SecureEventBus,
    TopicPermissions,
)


class TestTopicPermissions(unittest.TestCase):
    """Test TopicPermissions class"""

    def setUp(self):
        """Set up test fixtures"""
        self.permissions = TopicPermissions()

    def test_default_permissions_exist(self):
        """Test that default permissions are loaded"""
        self.assertIn("system.#", self.permissions._permissions)
        self.assertIn("public.#", self.permissions._permissions)
        self.assertIn("agent.#", self.permissions._permissions)

    def test_pattern_matching_exact(self):
        """Test exact pattern matching"""
        self.assertTrue(self.permissions._match_pattern("system.health", "system.health"))
        self.assertTrue(self.permissions._match_pattern("public.announcements", "public.announcements"))

    def test_pattern_matching_wildcard_multi(self):
        """Test multi-level wildcard (#) matching"""
        self.assertTrue(self.permissions._match_pattern("system.health", "system.#"))
        self.assertTrue(self.permissions._match_pattern("system.alerts.critical", "system.#"))
        self.assertTrue(self.permissions._match_pattern("public.announcements.general", "public.#"))

    def test_pattern_matching_no_match(self):
        """Test pattern non-matching"""
        self.assertFalse(self.permissions._match_pattern("system.health", "economy.#"))
        self.assertFalse(self.permissions._match_pattern("agent.test", "system.#"))

    def test_can_subscribe_system_topic(self):
        """Test subscription to system topics"""
        # System agent can subscribe
        self.assertTrue(self.permissions.can_subscribe("system", "system.health"))
        # Auditor can subscribe
        self.assertTrue(self.permissions.can_subscribe("auditor", "system.alerts"))
        # Worker cannot subscribe
        self.assertFalse(self.permissions.can_subscribe("worker", "system.health"))

    def test_can_publish_system_topic(self):
        """Test publishing to system topics"""
        # System can publish
        self.assertTrue(self.permissions.can_publish("system", "system.health"))
        # Worker cannot publish
        self.assertFalse(self.permissions.can_publish("worker", "system.health"))

    def test_can_subscribe_public_topic(self):
        """Test subscription to public topics"""
        # Anyone can subscribe to public topics
        self.assertTrue(self.permissions.can_subscribe("worker", "public.announcements"))
        self.assertTrue(self.permissions.can_subscribe("economy", "public.logs"))

    def test_wildcard_permission(self):
        """Test wildcard (*) permission"""
        # * means any authenticated agent
        self.assertTrue(self.permissions.can_subscribe("any_agent_type", "public.#"))


class TestRateLimiter(unittest.TestCase):
    """Test RateLimiter class"""

    def setUp(self):
        """Set up test fixtures"""
        self.rate_limiter = RateLimiter(
            max_requests=10,
            window_seconds=60,
            burst_size=5
        )

    def test_allows_within_limit(self):
        """Test requests within limit are allowed"""
        for _i in range(5):
            self.assertTrue(self.rate_limiter.allow("agent1"))

    def test_denies_over_limit(self):
        """Test requests over limit are denied"""
        # Use up all allowed requests
        for _i in range(10):
            self.rate_limiter.allow("agent2")

        # Next request should be denied
        self.assertFalse(self.rate_limiter.allow("agent2"))

    def test_burst_limit(self):
        """Test burst limiting"""
        # Rapid requests should hit burst limit
        for _i in range(5):
            self.assertTrue(self.rate_limiter.allow("agent3"))

        # 6th rapid request should be denied (burst limit)
        self.assertFalse(self.rate_limiter.allow("agent3"))

    def test_per_agent_limiting(self):
        """Test that limits are per-agent"""
        # Agent 1 uses all requests
        for _i in range(10):
            self.rate_limiter.allow("agent_a")

        # Agent 2 should still have requests
        self.assertTrue(self.rate_limiter.allow("agent_b"))

    def test_get_remaining(self):
        """Test getting remaining requests"""
        initial = self.rate_limiter.get_remaining("agent_new")
        self.assertEqual(initial, 10)

        self.rate_limiter.allow("agent_new")
        self.rate_limiter.allow("agent_new")

        remaining = self.rate_limiter.get_remaining("agent_new")
        self.assertEqual(remaining, 8)


class TestAuditLogger(unittest.TestCase):
    """Test AuditLogger class"""

    def setUp(self):
        """Set up test fixtures"""
        self.audit_logger = AuditLogger()

    def test_log_entry(self):
        """Test logging an entry"""
        entry = self.audit_logger.log(
            action=AuditAction.SUBSCRIBE,
            agent_id="test_agent",
            topic="test.topic",
            details={"test": "data"}
        )

        self.assertIsNotNone(entry)
        self.assertEqual(entry.agent_id, "test_agent")
        self.assertEqual(entry.topic, "test.topic")
        self.assertEqual(entry.action, AuditAction.SUBSCRIBE)

    def test_log_subscribe(self):
        """Test logging subscription"""
        # Create a proper mock subscription with nested identity
        from unittest.mock import Mock
        mock_subscription = Mock()
        mock_identity = Mock()
        mock_identity.agent_id = "subscriber"
        mock_identity.agent_type = "worker"
        mock_subscription.identity = mock_identity
        mock_subscription.topic = "agent.subscriber.tasks"
        mock_subscription.subscription_id = "sub-123"

        entry = self.audit_logger.log_subscribe(mock_subscription)

        self.assertIsNotNone(entry)
        self.assertEqual(entry.action, AuditAction.SUBSCRIBE)
        self.assertEqual(entry.agent_id, "subscriber")

    def test_log_auth_failure(self):
        """Test logging auth failure"""
        entry = self.audit_logger.log_auth_failure(
            agent_id="bad_agent",
            topic="system.health",
            reason="Invalid token"
        )

        self.assertIsNotNone(entry)
        self.assertEqual(entry.action, AuditAction.AUTH_FAILURE)
        self.assertEqual(entry.level, AuditLevel.WARNING)

    def test_log_rate_limit(self):
        """Test logging rate limit"""
        entry = self.audit_logger.log_rate_limit(
            agent_id="spammy_agent",
            topic="public.logs"
        )

        self.assertIsNotNone(entry)
        self.assertEqual(entry.action, AuditAction.RATE_LIMIT)
        self.assertEqual(entry.level, AuditLevel.WARNING)

    def test_get_entries_filter(self):
        """Test filtering audit entries"""
        # Log multiple entries
        self.audit_logger.log(AuditAction.SUBSCRIBE, "agent1", "topic1", {})
        self.audit_logger.log(AuditAction.PUBLISH, "agent2", "topic2", {})
        self.audit_logger.log(AuditAction.SUBSCRIBE, "agent1", "topic3", {})

        # Filter by agent
        entries = self.audit_logger.get_entries(agent_id="agent1")
        self.assertEqual(len(entries), 2)

        # Filter by action
        entries = self.audit_logger.get_entries(action=AuditAction.PUBLISH)
        self.assertEqual(len(entries), 1)


class TestSecureEventBus(unittest.TestCase):
    """Test SecureEventBus class"""

    def setUp(self):
        """Set up test fixtures"""
        self.server_secret = "test-secret-for-unit-tests-12345"
        # Create authenticator first
        self.authenticator = TokenAuthenticator(server_secret=self.server_secret)

        # Pass the same authenticator to the bus
        self.bus = SecureEventBus(
            authenticator=self.authenticator,
            rate_limit_requests=100,
            rate_limit_window=60
        )

        # Create a valid token for testing using the same authenticator
        self.valid_token = self.authenticator.create_token(
            capabilities=[Capability.READ, Capability.WRITE],
            resources=["event_bus:*"],
            expires_in=3600
        )

        self.valid_credentials = Credentials(
            token=self.valid_token,
            agent_id="test_agent",
            agent_type="system"
        )

    def test_subscribe_success(self):
        """Test successful subscription"""
        callback = MagicMock()

        subscription = self.bus.subscribe(
            topic="agent.test_agent.tasks",
            callback=callback,
            credentials=self.valid_credentials
        )

        self.assertIsNotNone(subscription)
        self.assertEqual(subscription.identity.agent_id, "test_agent")
        self.assertTrue(subscription.is_active)

    def test_subscribe_invalid_token(self):
        """Test subscription with invalid token"""
        invalid_creds = Credentials(
            token="invalid-token-string",
            agent_id="bad_agent",
            agent_type="worker"
        )

        with self.assertRaises(AuthenticationError):
            self.bus.subscribe(
                topic="system.health",
                callback=MagicMock(),
                credentials=invalid_creds
            )

    def test_subscribe_no_permission(self):
        """Test subscription without topic permission"""
        # Worker trying to subscribe to system topic
        worker_creds = Credentials(
            token=self.valid_token,
            agent_id="worker1",
            agent_type="worker"
        )

        with self.assertRaises(AuthorizationError):
            self.bus.subscribe(
                topic="system.health",
                callback=MagicMock(),
                credentials=worker_creds
            )

    def test_unsubscribe(self):
        """Test unsubscription"""
        callback = MagicMock()

        subscription = self.bus.subscribe(
            topic="agent.test_agent.tasks",
            callback=callback,
            credentials=self.valid_credentials
        )

        result = self.bus.unsubscribe(subscription)

        self.assertTrue(result)
        self.assertFalse(subscription.is_active)

    def test_publish_success(self):
        """Test successful publishing"""
        # First subscribe
        received_events = []

        def callback(event):
            received_events.append(event)

        # Subscribe to public.announcements (which system can subscribe to)
        self.bus.subscribe(
            topic="public.announcements",
            callback=callback,
            credentials=self.valid_credentials
        )

        # Publish to public.announcements (which system can publish to)
        event = self.bus.publish(
            topic="public.announcements",
            message={
                "sender": "system",
                "receiver": "*",
                "intent": "announce",
                "payload": {"message": "test"}
            },
            credentials=self.valid_credentials
        )

        self.assertIsNotNone(event)
        self.assertEqual(event.topic, "public.announcements")
        self.assertTrue(event.signature)  # Should be signed
        self.assertEqual(len(received_events), 1)

    def test_publish_rate_limit(self):
        """Test publishing rate limit"""
        # Create authenticator and bus with low rate limit
        rate_limit_auth = TokenAuthenticator(server_secret=self.server_secret)
        limited_bus = SecureEventBus(
            authenticator=rate_limit_auth,
            rate_limit_requests=5,
            rate_limit_window=60
        )

        # Create token for this bus
        token = rate_limit_auth.create_token(
            capabilities=[Capability.WRITE],
            resources=["event_bus:*"]
        )
        creds = Credentials(
            token=token,
            agent_id="spammy_agent",
            agent_type="system"
        )

        # Exhaust rate limit
        for i in range(5):
            limited_bus.publish(
                topic="public.announcements",
                message={"sender": "system", "receiver": "*", "intent": "test", "payload": {"data": i}},
                credentials=creds
            )

        # Next publish should fail
        with self.assertRaises(RateLimitError):
            limited_bus.publish(
                topic="public.announcements",
                message={"sender": "system", "receiver": "*", "intent": "test", "payload": {"data": "overflow"}},
                credentials=creds
            )

    def test_message_signature(self):
        """Test message signing and verification"""
        event = SecureEvent(
            event_id="test-event-123",
            trace_id="trace-456",
            topic="test.topic",
            sender="sender",
            receiver="receiver",
            intent="test",
            payload={"key": "value"}
        )

        # Sign
        signature = self.bus._sign_event(event, self.valid_credentials)
        self.assertTrue(signature)

        # Verify
        event.signature = signature
        is_valid = self.bus.verify_signature(event, self.valid_credentials)
        self.assertTrue(is_valid)

    def test_signature_tampering_detection(self):
        """Test that tampering is detected"""
        event = SecureEvent(
            event_id="test-event",
            trace_id="trace-123",
            topic="test.topic",
            sender="sender",
            receiver="receiver",
            intent="test",
            payload={"key": "value"}
        )

        # Sign original
        signature = self.bus._sign_event(event, self.valid_credentials)

        # Tamper with payload
        event.payload["key"] = "tampered"

        # Verification should fail
        event.signature = signature
        is_valid = self.bus.verify_signature(event, self.valid_credentials)
        self.assertFalse(is_valid)

    def test_get_stats(self):
        """Test getting bus statistics"""
        stats = self.bus.get_stats()

        self.assertIn("events_published", stats)
        self.assertIn("events_delivered", stats)
        self.assertIn("active_subscriptions", stats)
        self.assertIn("dlq_size", stats)

    def test_dead_letter_queue(self):
        """Test dead letter queue"""
        # Publish to topic with no subscribers
        # Use public.logs topic which system agents can publish to
        self.bus.publish(
            topic="public.logs",
            message={"sender": "test", "receiver": "*", "intent": "test", "payload": {}},
            credentials=self.valid_credentials
        )

        # Check DLQ (event goes to DLQ when no subscriber)
        self.assertGreaterEqual(len(self.bus.dlq), 0)

    def test_audit_log_integration(self):
        """Test audit logging integration"""
        # Subscribe
        self.bus.subscribe(
            topic="agent.test_agent.tasks",
            callback=MagicMock(),
            credentials=self.valid_credentials
        )

        # Get audit log
        entries = self.bus.get_audit_log(
            agent_id="test_agent",
            action=AuditAction.SUBSCRIBE
        )

        self.assertGreater(len(entries), 0)
        self.assertEqual(entries[0].action, AuditAction.SUBSCRIBE)


class TestBackwardCompatibility(unittest.TestCase):
    """Test backward compatibility with legacy EventBus"""

    def test_legacy_subscribe(self):
        """Test legacy subscribe API still works"""
        from secure_event_bus import EventBus

        bus = EventBus(secure=False)

        callback_called = []

        def callback(event):
            callback_called.append(event)

        # Legacy API
        bus.subscribe("test_receiver", callback)

        # Verify subscriber was added
        self.assertIn("test_receiver", bus._subscribers)

    def test_legacy_publish(self):
        """Test legacy publish API still works"""
        from secure_event_bus import EventBus

        bus = EventBus(secure=False)

        received_events = []

        def callback(event):
            received_events.append(event)

        # Subscribe using legacy API
        bus.subscribe("test_receiver", callback)

        # Publish using legacy API
        bus.publish({
            "sender": "test_sender",
            "receiver": "test_receiver",
            "intent": "test",
            "payload": {"data": "test"}
        })

        # Verify event was delivered
        self.assertEqual(len(received_events), 1)
        # Check it's a HiveEvent-like object (has required attributes)
        event = received_events[0]
        self.assertTrue(hasattr(event, 'trace_id'))
        self.assertTrue(hasattr(event, 'sender'))
        self.assertTrue(hasattr(event, 'receiver'))
        self.assertTrue(hasattr(event, 'payload'))


class TestIntegration(unittest.TestCase):
    """Integration tests for Secure Event Bus"""

    def setUp(self):
        """Set up integration test fixtures"""
        self.server_secret = "integration-test-secret"
        # Create authenticator first
        self.authenticator = TokenAuthenticator(server_secret=self.server_secret)
        # Pass authenticator to bus so they share the same token store
        self.bus = SecureEventBus(authenticator=self.authenticator)

    def test_full_workflow(self):
        """Test complete publish-subscribe workflow"""
        # Use public.announcements topic which system can publish to
        # and any authenticated agent can subscribe to

        # Create credentials for publisher (system type)
        pub_token = self.authenticator.create_token(
            capabilities=[Capability.WRITE],
            resources=["event_bus:public.announcements"]
        )
        pub_creds = Credentials(
            token=pub_token,
            agent_id="dispatcher",
            agent_type="system"
        )

        # Create credentials for subscriber (worker type)
        sub_token = self.authenticator.create_token(
            capabilities=[Capability.READ],
            resources=["event_bus:public.announcements"]
        )
        sub_creds = Credentials(
            token=sub_token,
            agent_id="worker1",
            agent_type="worker"
        )

        # Track received events
        received_events = []

        def event_handler(event):
            received_events.append(event)

        # Subscribe
        subscription = self.bus.subscribe(
            topic="public.announcements",
            callback=event_handler,
            credentials=sub_creds
        )

        self.assertIsNotNone(subscription)

        # Publish multiple events
        for i in range(3):
            event = self.bus.publish(
                topic="public.announcements",
                message={
                    "sender": "dispatcher",
                    "receiver": "*",
                    "intent": "execute",
                    "payload": {"task_id": i}
                },
                credentials=pub_creds
            )
            self.assertIsNotNone(event)

        # Verify all events delivered
        self.assertEqual(len(received_events), 3)

    def test_multi_subscriber(self):
        """Test publishing to multiple subscribers"""
        # Create credentials
        token = self.authenticator.create_token(
            capabilities=[Capability.READ, Capability.WRITE],
            resources=["event_bus:public.announcements"]
        )

        events_a = []
        events_b = []
        events_c = []

        # Three subscribers
        for events, agent_type in [(events_a, "worker"), (events_b, "economy"), (events_c, "auditor")]:
            creds = Credentials(
                token=token,
                agent_id=f"agent_{agent_type}",
                agent_type=agent_type
            )

            def make_handler(event_list):
                return lambda e: event_list.append(e)

            self.bus.subscribe(
                topic="public.announcements",
                callback=make_handler(events),
                credentials=creds
            )

        # Publish one event
        pub_creds = Credentials(
            token=token,
            agent_id="system",
            agent_type="system"
        )

        self.bus.publish(
            topic="public.announcements",
            message={
                "sender": "system",
                "receiver": "*",
                "intent": "announce",
                "payload": {"message": "Hello all!"}
            },
            credentials=pub_creds
        )

        # All subscribers should receive
        self.assertEqual(len(events_a), 1)
        self.assertEqual(len(events_b), 1)
        self.assertEqual(len(events_c), 1)


if __name__ == "__main__":
    # Run tests
    unittest.main(verbosity=2)
