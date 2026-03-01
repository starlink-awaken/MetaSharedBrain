"""
Tests for PolicyGovernor — safety-boundary enforcement.
"""

from __future__ import annotations

from datetime import timedelta
from unittest.mock import MagicMock

import pytest
from age.governor import SEALED_PATHS, SOFT_MODE_LAYERS, PolicyGovernor
from age.models import (
    Actions,
    Constraints,
    GovernorAction,
    GovernorDecision,
    Layer,
    Policy,
    Priority,
    ResourceLimits,
    Trigger,
    TriggerType,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_policy(
    name: str = "test-policy",
    layer: Layer = Layer.L4,
    trigger_pattern: str | None = None,
    trigger_type: TriggerType = TriggerType.PULSE,
    interval: int = 3,
) -> Policy:
    """Build a minimal Policy for tests."""
    if trigger_pattern is not None:
        trigger = Trigger(type=TriggerType.EVENT, pattern=trigger_pattern)
    else:
        trigger = Trigger(type=trigger_type, interval=interval)

    return Policy(
        name=name,
        description="Test policy",
        layer=layer,
        capability="test_capability",
        triggers=[trigger],
        constraints=Constraints(
            max_duration=timedelta(seconds=300),
            priority=Priority.MEDIUM,
            resource_limits=ResourceLimits(cpu_percent=1, memory_mb=10),
        ),
        actions=Actions(),
    )


# ---------------------------------------------------------------------------
# GovernorDecision dataclass
# ---------------------------------------------------------------------------


class TestGovernorDecision:
    def test_fields_present(self):
        """GovernorDecision must expose policy_id, action, reason, timestamp."""
        from datetime import datetime, timezone

        d = GovernorDecision(
            policy_id="my-policy",
            action=GovernorAction.ALLOW,
            reason="all good",
            timestamp=datetime.now(tz=timezone.utc),
        )
        assert d.policy_id == "my-policy"
        assert d.action == GovernorAction.ALLOW
        assert d.reason == "all good"
        assert d.metadata == {}

    def test_metadata_field(self):
        from datetime import datetime, timezone

        d = GovernorDecision(
            policy_id="p",
            action=GovernorAction.REJECT,
            reason="sealed",
            timestamp=datetime.now(tz=timezone.utc),
            metadata={"sealed_path": "01-philosophy/"},
        )
        assert d.metadata["sealed_path"] == "01-philosophy/"


# ---------------------------------------------------------------------------
# PolicyGovernor.evaluate — ALLOW
# ---------------------------------------------------------------------------


class TestGovernorAllow:
    def test_regular_l4_policy_is_allowed(self):
        """A standard L4 policy with no sealed-path trigger is ALLOW."""
        gov = PolicyGovernor()
        policy = _make_policy(layer=Layer.L4)
        decision = gov.evaluate(policy)
        assert decision.action == GovernorAction.ALLOW
        assert decision.policy_id == "test-policy"

    def test_l2_policy_is_allowed(self):
        """L2 governance policies are allowed (not sealed)."""
        gov = PolicyGovernor()
        policy = _make_policy(layer=Layer.L2)
        decision = gov.evaluate(policy)
        assert decision.action == GovernorAction.ALLOW

    def test_event_trigger_non_sealed_path_allowed(self):
        """Event trigger on a normal path passes through."""
        gov = PolicyGovernor()
        policy = _make_policy(trigger_pattern="file.edited:04-governance/*.md")
        decision = gov.evaluate(policy)
        assert decision.action == GovernorAction.ALLOW


# ---------------------------------------------------------------------------
# PolicyGovernor.evaluate — SOFT_MODE
# ---------------------------------------------------------------------------


class TestGovernorSoftMode:
    def test_l0_policy_is_soft_mode(self):
        """A policy with layer=L0 is downgraded to SOFT_MODE."""
        gov = PolicyGovernor()
        policy = _make_policy(layer=Layer.L0)
        decision = gov.evaluate(policy)
        assert decision.action == GovernorAction.SOFT_MODE

    def test_soft_mode_reason_mentions_layer(self):
        """SOFT_MODE reason must reference the layer value."""
        gov = PolicyGovernor()
        policy = _make_policy(layer=Layer.L0)
        decision = gov.evaluate(policy)
        assert "L0" in decision.reason

    def test_soft_mode_metadata_contains_layer(self):
        gov = PolicyGovernor()
        policy = _make_policy(layer=Layer.L0)
        decision = gov.evaluate(policy)
        assert decision.metadata.get("layer") == "L0"

    def test_custom_soft_mode_layer_set(self):
        """Custom soft_mode_layers are respected."""
        gov = PolicyGovernor(soft_mode_layers=frozenset({Layer.L2}))
        policy = _make_policy(layer=Layer.L2)
        decision = gov.evaluate(policy)
        assert decision.action == GovernorAction.SOFT_MODE


# ---------------------------------------------------------------------------
# PolicyGovernor.evaluate — REJECT
# ---------------------------------------------------------------------------


class TestGovernorReject:
    @pytest.mark.parametrize("sealed_path", list(SEALED_PATHS))
    def test_trigger_pattern_with_sealed_path_is_rejected(self, sealed_path: str):
        """Any trigger pattern containing a sealed path prefix is REJECTED."""
        gov = PolicyGovernor()
        pattern = f"file.edited:{sealed_path}some-file.md"
        policy = _make_policy(trigger_pattern=pattern)
        decision = gov.evaluate(policy)
        assert decision.action == GovernorAction.REJECT

    def test_reject_reason_names_the_sealed_path(self):
        gov = PolicyGovernor()
        policy = _make_policy(trigger_pattern="file.edited:02-heaven/soul.md")
        decision = gov.evaluate(policy)
        assert "02-heaven/" in decision.reason

    def test_reject_metadata_contains_sealed_path(self):
        gov = PolicyGovernor()
        policy = _make_policy(trigger_pattern="file.edited:01-philosophy/core.md")
        decision = gov.evaluate(policy)
        assert decision.metadata.get("sealed_path") == "01-philosophy/"

    def test_reject_takes_precedence_over_soft_mode(self):
        """A policy that is both L0 and targets a sealed path should be REJECTED."""
        gov = PolicyGovernor()
        policy = _make_policy(
            layer=Layer.L0,
            trigger_pattern="file.edited:02-heaven/rules.md",
        )
        decision = gov.evaluate(policy)
        assert decision.action == GovernorAction.REJECT

    def test_custom_sealed_paths_respected(self):
        """Governor respects injected sealed_paths override."""
        gov = PolicyGovernor(sealed_paths=("custom-sealed/",))
        policy = _make_policy(trigger_pattern="file.edited:custom-sealed/config.yaml")
        decision = gov.evaluate(policy)
        assert decision.action == GovernorAction.REJECT

    def test_standard_sealed_paths_not_active_when_overridden(self):
        """When sealed_paths is overridden, defaults no longer apply."""
        gov = PolicyGovernor(sealed_paths=("custom-sealed/",))
        # 02-heaven/ is NOT in the custom set → should ALLOW (L4)
        policy = _make_policy(trigger_pattern="file.edited:02-heaven/something.md")
        decision = gov.evaluate(policy)
        assert decision.action == GovernorAction.ALLOW


# ---------------------------------------------------------------------------
# PolicyGovernor — injection / configurability
# ---------------------------------------------------------------------------


class TestGovernorInjection:
    def test_default_governor_uses_sealed_paths_constant(self):
        gov = PolicyGovernor()
        assert gov.sealed_paths == SEALED_PATHS

    def test_default_governor_uses_soft_mode_layers_constant(self):
        gov = PolicyGovernor()
        assert gov.soft_mode_layers == SOFT_MODE_LAYERS

    def test_governor_is_injectable_into_age_engine(self, tmp_path):
        """AGEEngine accepts a custom governor instance."""
        from age.age_engine import AGEEngine

        custom_gov = PolicyGovernor(sealed_paths=())  # no sealed paths
        engine = AGEEngine(root_dir=tmp_path, governor=custom_gov)
        assert engine.governor is custom_gov

    def test_age_engine_defaults_to_real_governor(self, tmp_path):
        """AGEEngine creates a default PolicyGovernor when none injected."""
        from age.age_engine import AGEEngine

        engine = AGEEngine(root_dir=tmp_path)
        assert isinstance(engine.governor, PolicyGovernor)


# ---------------------------------------------------------------------------
# PolicyGovernor — audit logging
# ---------------------------------------------------------------------------


class TestGovernorAuditLogging:
    def test_reject_logs_warning(self, caplog):
        import logging

        gov = PolicyGovernor()
        policy = _make_policy(trigger_pattern="file.edited:01-philosophy/x.md")
        with caplog.at_level(logging.WARNING, logger="age.governor"):
            gov.evaluate(policy)
        assert any("REJECT" in r.message for r in caplog.records)

    def test_soft_mode_logs_info(self, caplog):
        import logging

        gov = PolicyGovernor()
        policy = _make_policy(layer=Layer.L0)
        with caplog.at_level(logging.INFO, logger="age.governor"):
            gov.evaluate(policy)
        assert any("SOFT_MODE" in r.message for r in caplog.records)

    def test_allow_logs_debug(self, caplog):
        import logging

        gov = PolicyGovernor()
        policy = _make_policy(layer=Layer.L4)
        with caplog.at_level(logging.DEBUG, logger="age.governor"):
            gov.evaluate(policy)
        assert any("ALLOW" in r.message for r in caplog.records)


# ---------------------------------------------------------------------------
# AGEEngine._govern_policies integration
# ---------------------------------------------------------------------------


class TestAGEEngineGovernorIntegration:
    """Verify AGEEngine gates trigger_* methods through the governor."""

    def _make_engine(self, tmp_path, governor):
        from age.age_engine import AGEEngine

        return AGEEngine(root_dir=tmp_path, governor=governor)

    def test_trigger_manual_blocked_for_rejected_policy(self, tmp_path):
        """trigger_manual returns None when governor REJECTs the policy."""
        from age.age_engine import AGEEngine

        gov = PolicyGovernor()
        engine = AGEEngine(root_dir=tmp_path, governor=gov)

        # Inject a policy with a sealed-path trigger into the policy engine
        sealed_policy = _make_policy(
            name="sealed-pol",
            trigger_pattern="file.edited:01-philosophy/x.md",
        )
        engine.policy_engine.policies["sealed-pol"] = sealed_policy

        result = engine.trigger_manual("sealed-pol")
        assert result is None

    def test_trigger_manual_allowed_for_normal_policy(self, tmp_path):
        """trigger_manual returns an execution ID for ALLOW policies."""
        from age.age_engine import AGEEngine

        gov = PolicyGovernor()
        engine = AGEEngine(root_dir=tmp_path, governor=gov)

        normal_policy = _make_policy(name="normal-pol", layer=Layer.L4)
        engine.policy_engine.policies["normal-pol"] = normal_policy

        # Scheduler.schedule is the internal mechanism — mock it to avoid threads
        engine.scheduler.schedule = MagicMock(return_value=["exec-001"])

        result = engine.trigger_manual("normal-pol")
        assert result == "exec-001"
        engine.scheduler.schedule.assert_called_once()

    def test_govern_policies_filters_correctly(self, tmp_path):
        """_govern_policies returns only ALLOW policies."""
        from age.age_engine import AGEEngine

        gov = PolicyGovernor()
        engine = AGEEngine(root_dir=tmp_path, governor=gov)

        good = _make_policy(name="good", layer=Layer.L4)
        soft = _make_policy(name="soft", layer=Layer.L0)
        rejected = _make_policy(
            name="bad", trigger_pattern="file.edited:02-heaven/core.md"
        )

        allowed = engine._govern_policies([good, soft, rejected])
        assert len(allowed) == 1
        assert allowed[0].name == "good"
