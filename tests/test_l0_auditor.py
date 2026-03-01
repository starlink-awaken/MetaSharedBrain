import sys
from pathlib import Path

ROOT_DIR = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(ROOT_DIR / "08-infrastructure/02-systems/governance"))
sys.path.insert(0, str(ROOT_DIR / "08-infrastructure/02-systems/sovereign"))

from l0_auditor import L0Auditor  # noqa: E402


class MockEventBus:
    def __init__(self):
        self.published = []

    def publish(self, event):
        self.published.append(event)


def test_l0_auditor_violation(tmp_path):
    """Test that log_violation persists to DB and get_health_report reflects it."""
    db_path = str(tmp_path / "test_l0_audit.db")
    auditor = L0Auditor(db_path=db_path, root_dir=str(ROOT_DIR))

    # Initially zero violations
    report = auditor.get_health_report()
    assert report["status"] == "ACTIVE"
    assert report["violations_detected"] == 0

    # Log a violation
    auditor.log_violation(
        trace_id="test-trace-1",
        agent_id="@TestAgent",
        violation_type="UNAUTHORIZED_WRITE",
        action_taken="WARN",
        details="Attempted write to L0 layer",
    )

    # Health report should reflect the violation
    report = auditor.get_health_report()
    assert report["violations_detected"] == 1

    # Log a second violation
    auditor.log_violation(
        trace_id="test-trace-2",
        agent_id="@TestAgent",
        violation_type="SIGNATURE_MISSING",
        action_taken="WARN",
        details="No sovereign signature",
    )
    report = auditor.get_health_report()
    assert report["violations_detected"] == 2
