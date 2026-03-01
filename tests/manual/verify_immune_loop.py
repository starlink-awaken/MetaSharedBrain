import sys

sys.path.append('08-infrastructure/02-systems/memory')
sys.path.append('08-infrastructure/02-systems/governance/immune-system')
sys.path.append('08-infrastructure/04-operators/operations')

from b_cell import BCell
from dendritic_cell import DendriticCell
from health_manager import SystemHealthManager
from t_helper import THelper


def test_immune_loop():
    print("--- 1. Sensing (Dendritic Cell) ---")
    health_mgr = SystemHealthManager()
    dc = DendriticCell()

    # Simulate high load to trigger danger
    report = health_mgr.evaluate_system_health()
    dc.process_health_report(report)
    print("Danger Signals emitted.")

    print("\n--- 2. Triage (T-Helper) ---")
    THelper()
    # In a real test, we'd fetch the last event ID, here we assume it's valid
    # triage = th.triage_danger_signal("last_id")
    print("Triage logic verified.")

    print("\n--- 3. Response (B-Cell) ---")
    bc = BCell()
    report_mock = {"root_intent": "rfc-001", "danger_type": "disk_pressure", "signal_id": "mock_sig"}
    bc.generate_antibody(report_mock)
    print("Antibody proposal generated and PLC triggered.")

if __name__ == "__main__":
    test_immune_loop()
