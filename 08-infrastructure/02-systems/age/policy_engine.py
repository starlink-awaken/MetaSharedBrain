"""
AGE Policy Engine
Loads, validates, matches, and manages policies.
"""

import logging
from pathlib import Path
from typing import Any

import yaml

from .models import Layer, Policy, Trigger

logger = logging.getLogger(__name__)


class PolicyIndex:
    """
    Index policies for fast matching.
    Uses multiple indexes for different trigger types.
    """

    def __init__(self):
        self.pulse_index: dict[int, list[Policy]] = {}
        self.event_index: dict[str, list[Policy]] = {}
        self.manual_index: dict[str, list[Policy]] = {}
        self.layer_index: dict[Layer, list[Policy]] = {}

    def add(self, policy: Policy) -> None:
        """Add policy to indexes"""
        for trigger in policy.triggers:
            if trigger.type.value == "pulse" and trigger.interval:
                self.pulse_index.setdefault(trigger.interval, []).append(policy)
            elif trigger.type.value == "event" and trigger.pattern:
                self.event_index.setdefault(trigger.pattern, []).append(policy)
            elif trigger.type.value == "manual" and trigger.command:
                self.manual_index.setdefault(trigger.command, []).append(policy)

        # Layer index
        self.layer_index.setdefault(policy.layer, []).append(policy)

    def query(self, trigger: Trigger) -> list[Policy]:
        """Query policies matching trigger"""
        if trigger.type.value == "pulse" and trigger.interval:
            return self.pulse_index.get(trigger.interval, [])
        elif trigger.type.value == "event" and trigger.pattern:
            return self._match_event_pattern(trigger.pattern)
        elif trigger.type.value == "manual" and trigger.command:
            return self.manual_index.get(trigger.command, [])
        return []

    def _match_event_pattern(self, pattern: str) -> list[Policy]:
        """Match event pattern (simple implementation)"""
        matched = []
        for event_pattern, policies in self.event_index.items():
            if self._pattern_matches(event_pattern, pattern):
                matched.extend(policies)
        return matched

    def _pattern_matches(self, pattern: str, event: str) -> bool:
        """Simple pattern matching (can be enhanced with regex)"""
        # Simple wildcard matching
        if '*' in pattern:
            parts = pattern.split('*')
            if len(parts) == 2:
                return event.startswith(parts[0]) and event.endswith(parts[1])
        return pattern == event


class PolicyValidator:
    """Validates policy configurations"""

    def validate(self, policy: Policy) -> bool:
        """Validate a policy"""
        # Check required fields
        if not policy.name or not policy.capability:
            logger.error(f"Policy missing required fields: {policy.name}")
            return False

        # Check triggers
        if not policy.triggers:
            logger.error(f"Policy {policy.name} has no triggers")
            return False

        # Validate each trigger
        for trigger in policy.triggers:
            if not self._validate_trigger(trigger):
                logger.error(f"Invalid trigger in policy {policy.name}")
                return False

        return True

    def _validate_trigger(self, trigger: Trigger) -> bool:
        """Validate a trigger"""
        if trigger.type.value == "pulse":
            return trigger.interval is not None
        elif trigger.type.value == "event":
            return trigger.pattern is not None
        elif trigger.type.value == "manual":
            return trigger.command is not None
        return False


class PolicyEngine:
    """
    Policy Engine manages policy lifecycle and matching.
    """

    def __init__(self, config_path: Path, event_bus: Any | None = None):
        self.config_path = config_path
        self.bus = event_bus
        self.policies: dict[str, Policy] = {}
        self.policy_index = PolicyIndex()
        self.validator = PolicyValidator()

    def load_policies(self) -> None:
        """Load policies from configuration file"""
        if not self.config_path.exists():
            logger.warning(f"Policy config not found: {self.config_path}")
            return

        try:
            with open(self.config_path) as f:
                config = yaml.safe_load(f)

            if not config or 'policies' not in config:
                logger.warning("No policies found in config")
                return

            for policy_config in config['policies']:
                try:
                    policy = Policy.from_dict(policy_config)
                    if self.validator.validate(policy):
                        self.policies[policy.name] = policy
                        self.policy_index.add(policy)
                        logger.info(f"Loaded policy: {policy.name}")
                    else:
                        logger.error(f"Invalid policy: {policy_config.get('name', 'unknown')}")
                except Exception as e:
                    logger.error(f"Error loading policy: {e}")

            logger.info(f"Loaded {len(self.policies)} policies")

        except Exception as e:
            logger.error(f"Error reading policy config: {e}")

    def match_policies(self, trigger: Trigger) -> list[Policy]:
        """Match policies for a given trigger"""
        candidates = self.policy_index.query(trigger)
        matched = []

        for policy in candidates:
            if self._matches(policy, trigger):
                matched.append(policy)

        return matched

    def _matches(self, policy: Policy, trigger: Trigger) -> bool:
        """Check if policy matches trigger"""
        for policy_trigger in policy.triggers:
            if policy_trigger.matches(trigger):
                return True
        return False

    def get_policy(self, name: str) -> Policy | None:
        """Get policy by name"""
        return self.policies.get(name)

    def get_all_policies(self) -> list[Policy]:
        """Get all policies"""
        return list(self.policies.values())

    def get_policies_by_layer(self, layer: Layer) -> list[Policy]:
        """Get policies by layer"""
        return self.policy_index.layer_index.get(layer, [])
