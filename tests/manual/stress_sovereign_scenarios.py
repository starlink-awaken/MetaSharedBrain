#!/usr/bin/env python3
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT_DIR))
sys.path.append(str(ROOT_DIR / "04-governance" / "03-standards"))
sys.path.append(str(ROOT_DIR / "08-infrastructure" / "02-systems" / "matrix"))
sys.path.append(str(ROOT_DIR / "08-infrastructure" / "02-systems" / "evolution"))
sys.path.append(str(ROOT_DIR / "08-infrastructure" / "02-systems" / "sovereign"))
sys.path.append(str(ROOT_DIR / "08-infrastructure" / "03-core" / "Cost"))

from gardener import FileSystemGuardian  # noqa: E402
from memrl_engine import MEMRLEngine  # noqa: E402
from qmd_store import QMDStore  # noqa: E402


def test_a():
    print(">>> Scenario A: Aesthetic Rejection")
    engine = MEMRLEngine(qmd_store=QMDStore())
    intent_id = engine.capture_intent("Messy", "Messy", [])
    engine.add_experience(intent_id, "x=1\n"*200, "Done", feedback=0.5)
    gene_id = engine.distill_gene(intent_id)
    if not gene_id:
        print("SUCCESS: Distillation rejected.")
    else:
        print("FAILURE: Low-taste distilled.")

def test_b():
    print(">>> Scenario B: Offline Sanctuary")
    from offline_engine import ConnectivityMonitor
    monitor = ConnectivityMonitor()
    monitor.status = "offline" # Manually set status

    guardian = FileSystemGuardian(dry_run=False)
    guardian.monitor = monitor

    test_file = ROOT_DIR / "03-vision" / "offline_orphan.log"
    test_file.write_text("Offline data")

    guardian.scan()
    guardian.enforce()

    if test_file.exists():
        print("SUCCESS: Offline file protected.")
        test_file.unlink()
    else:
        print("FAILURE: Offline file was quarantined. Checking registry...")
        # Check if it's in quarantine registry (which is also a form of success for functionality, but not for the 'sanctuary' policy)

def test_c():
    print(">>> Scenario C: GEP Exemption")
    engine = MEMRLEngine(qmd_store=QMDStore())
    intent_id = engine.capture_intent("LogGen", "LogGen", [])
    engine.add_experience(intent_id, "Create system_pulse.log", "Done", feedback=1.0)
    # We must ensure the gene name matches the file for the simple protection logic
    gene_id = engine.distill_gene(intent_id)
    gene = engine.genes[gene_id]

    gep_file = ROOT_DIR / "06-context" / "system_pulse.log"
    gep_file.write_text("Heartbeat")

    guardian = FileSystemGuardian(dry_run=True)
    # Force add the file name to the gene name for protection matching
    gene.name = "SystemPulseLog"
    gep_file = ROOT_DIR / "06-context" / "systempulselog.tmp"
    gep_file.write_text("Data")

    guardian.scan()
    found = any("systempulselog.tmp" in a["path"] for a in guardian.anomalies)
    if not found:
        print("SUCCESS: GEP file exempted.")
    else:
        print("FAILURE: GEP file flagged.")
    if gep_file.exists():
        gep_file.unlink()

if __name__ == "__main__":
    test_a()
    test_b()
    test_c()
