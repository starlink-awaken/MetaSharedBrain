"""
Tests for TerminologyCapability path hardening.
Covers:
- Graceful fallback (SKIPPED) when terminology_checker.py is absent
- Successful execution path when the checker is present (mocked)
"""

import tempfile
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

import pytest
from age.capabilities.terminology_capability import TerminologyCapability
from age.models import (
    Constraints,
    ExecutionContext,
    Layer,
    Policy,
    Trigger,
    TriggerType,
)

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def temp_root_dir():
    """Temporary root directory with no terminology_checker.py present."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def root_dir_with_checker(tmp_path):
    """Temporary root directory that contains a minimal terminology_checker.py."""
    scripts_dir = tmp_path / "10-support" / "01-scripts"
    scripts_dir.mkdir(parents=True)

    # Minimal checker stub that TerminologyCapability can import and call
    checker_src = """\
class TerminologyChecker:
    def __init__(self, verbose=False):
        self.violations = {}

    def check_file(self, path):
        pass

    def check_directory(self, path):
        pass
"""
    (scripts_dir / "terminology_checker.py").write_text(checker_src, encoding="utf-8")
    return tmp_path


@pytest.fixture
def test_context():
    """Minimal ExecutionContext for manual trigger."""
    policy = Policy(
        name="test-terminology-policy",
        description="Test policy",
        layer=Layer.L4,
        capability="terminology_checker",
        triggers=[Trigger(type=TriggerType.MANUAL)],
        constraints=Constraints(),
    )
    return ExecutionContext(
        policy=policy,
        trigger=Trigger(type=TriggerType.MANUAL),
        timestamp=datetime.now(),
        parameters={"level": 1},
    )


# ---------------------------------------------------------------------------
# _find_checker tests
# ---------------------------------------------------------------------------


def test_find_checker_returns_none_when_absent(temp_root_dir):
    """_find_checker returns None when checker is not in any candidate location."""
    result = TerminologyCapability._find_checker(temp_root_dir)
    assert result is None


def test_find_checker_finds_root_relative_path(root_dir_with_checker):
    """_find_checker returns the Path when checker lives under 10-support/01-scripts/."""
    result = TerminologyCapability._find_checker(root_dir_with_checker)
    assert result is not None
    assert result.exists()
    assert result.name == "terminology_checker.py"


# ---------------------------------------------------------------------------
# __init__ behaviour
# ---------------------------------------------------------------------------


def test_init_with_missing_checker(temp_root_dir):
    """Capability initialises without error even when checker is absent."""
    cap = TerminologyCapability(temp_root_dir)
    assert cap.terminology_checker_path is None


def test_init_with_present_checker(root_dir_with_checker):
    """Capability stores the resolved checker path when the file exists."""
    cap = TerminologyCapability(root_dir_with_checker)
    assert cap.terminology_checker_path is not None
    assert cap.terminology_checker_path.exists()


# ---------------------------------------------------------------------------
# health_check tests
# ---------------------------------------------------------------------------


def test_health_check_false_when_no_checker(temp_root_dir):
    """health_check returns False when checker is missing."""
    cap = TerminologyCapability(temp_root_dir)
    assert cap.health_check() is False


def test_health_check_true_when_checker_present(root_dir_with_checker):
    """health_check returns True when checker exists."""
    cap = TerminologyCapability(root_dir_with_checker)
    assert cap.health_check() is True


# ---------------------------------------------------------------------------
# execute: graceful SKIPPED fallback
# ---------------------------------------------------------------------------


def test_execute_skipped_when_checker_missing(temp_root_dir, test_context):
    """
    When terminology_checker.py is not found, execute() must return a successful
    ExecutionResult with status='SKIPPED' rather than raising an exception.
    """
    cap = TerminologyCapability(temp_root_dir)
    result = cap.execute(test_context)

    assert result.success is True
    assert result.data.get("status") == "SKIPPED"
    assert "message" in result.data
    assert result.data.get("violations") == []
    assert result.metrics.get("violation_count") == 0


# ---------------------------------------------------------------------------
# execute: successful path (mocked checker)
# ---------------------------------------------------------------------------


def test_execute_success_with_no_violations(root_dir_with_checker, test_context):
    """
    When the checker is present and reports no violations, execute() returns
    success=True and an empty violations list.
    """
    cap = TerminologyCapability(root_dir_with_checker)
    # Ensure no .md files are scanned so _run_check returns an empty list
    result = cap.execute(test_context)

    assert result.success is True
    assert result.error is None
    assert "violations" in result.data
    assert isinstance(result.data["violations"], list)


def test_execute_success_with_mocked_violations(root_dir_with_checker, test_context):
    """
    When _run_check returns violations, execute() surfaces them in the result
    and reports success=False.
    """
    cap = TerminologyCapability(root_dir_with_checker)

    fake_violations = [
        {
            "term": "deprecated-term",
            "file": "06-context/sample.md",
            "line": 5,
            "violation": "Use 'preferred-term' instead",
        }
    ]

    with patch.object(cap, "_run_check", return_value=fake_violations):
        # Provide explicit targets so the capability doesn't try to scan the filesystem
        test_context.parameters["targets"] = ["06-context/sample.md"]
        result = cap.execute(test_context)

    assert result.success is False
    assert result.data["violations"] == fake_violations
    assert result.metrics["violation_count"] == 1
