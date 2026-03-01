import os
import re
import sys
from pathlib import Path
from typing import Any

# Add project root to path
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
sys.path.append(ROOT_DIR)

# Import Reflex
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../reflex")))
try:
    from reflex import reflex
except ImportError:
    print("Warning: Reflex module not found. Antibody running in standalone mode.")
    reflex = None

# Import Bots
sys.path.append(os.path.join(os.path.dirname(__file__), "bots"))
try:
    from compliance_officer import ComplianceOfficer
    from lint_fixer import LintFixer
    from red_teamer import RedTeamer
    from structure_guard import StructureGuard
except ImportError:
    print("Warning: Bots not found.")
    LintFixer = StructureGuard = ComplianceOfficer = RedTeamer = None

# LinkFixer is not yet implemented; set to None so run_link_fixer guard works
link_fixer = None


class Antibody:
    """
    Antibody: The Immune System of SharedBrain.
    Listens for MAINTENANCE events and dispatches fixer bots.
    """

    def __init__(self):
        self.reflex = reflex
        self.lint_fixer = LintFixer() if LintFixer else None
        self.structure_guard = StructureGuard() if StructureGuard else None
        self.compliance_officer = ComplianceOfficer() if ComplianceOfficer else None
        self.red_teamer = RedTeamer() if RedTeamer else None

        if self.reflex:
            self.reflex.on("MAINTENANCE", self.on_maintenance)
            print("[Antibody] Listening for MAINTENANCE events.")

    def on_maintenance(self, payload: dict[str, Any]):
        print(f"[Antibody] Received MAINTENANCE event: {payload}")
        self.run_link_fixer()
        self.run_lint_fixer()
        self.run_structure_guard()
        self.run_compliance_scan()
        self.run_security_audit()
        self.run_db_garbage_collection()

    def run_db_garbage_collection(self):
        print("[Antibody] Running DB Garbage Collection (Antibody 3.0)...")
        import shutil

        db_dir = Path(ROOT_DIR) / "07-memory/04-sqlite"
        backup_dir = Path(ROOT_DIR) / "99-backup/auto-gc"
        backup_dir.mkdir(parents=True, exist_ok=True)

        for db_file in db_dir.glob("*.db"):
            if re.search(r"-\d+\.db$", db_file.name):
                print(f"  [GC] Archiving redundant instance: {db_file.name}")
                try:
                    shutil.move(str(db_file), str(backup_dir / db_file.name))
                except Exception as e:
                    print(f"  [!] GC Failed for {db_file.name}: {e}")

    def run_compliance_scan(self):
        print("[Antibody] Deploying ComplianceOfficer...")
        if self.compliance_officer:
            issues = self.compliance_officer.scan()
            self.compliance_officer.fix(issues, dry_run=False)

    def run_security_audit(self):
        print("[Antibody] Deploying Security Audit (Antibody 2.0)...")
        if self.compliance_officer:
            sec_issues = self.compliance_officer.heretic_scan()
            for issue in sec_issues:
                print(f"  [!] SECURITY VULNERABILITY: {issue['file']} -> {issue['detail']}")

        if self.red_teamer:
            self.red_teamer.stress_test()

    def run_link_fixer(self):
        print("[Antibody] Deploying LinkFixer bot...")
        if not link_fixer:
            print("[Antibody] LinkFixer not available.")
            return

        print("[Antibody] LinkFixer: Scanning for broken links...")
        count = 0
        scan_path = Path(ROOT_DIR)

        # Scan all markdown files
        for file_path in scan_path.rglob("*.md"):
            # Skip archive, cache, and .agent by default
            path_str = str(file_path)
            if any(
                p in path_str for p in ["09-output/02-archive", ".agent", "node_modules", ".git"]
            ):
                continue

            # Use link_fixer to process (dry run by default for safety in MVP)

            # To apply changes, we would pass apply=True
            # For now, let's just report what would be fixed
            if link_fixer.process_file(file_path, apply=False):
                print(f"[Antibody] LinkFixer: Found issues in {file_path.relative_to(ROOT_DIR)}")
                count += 1

        if count == 0:
            print("[Antibody] LinkFixer: System is healthy. No broken links found.")
        else:
            print(f"[Antibody] LinkFixer: Found {count} files with broken links.")

    def run_lint_fixer(self):
        print("[Antibody] Deploying LintFixer bot...")
        if not self.lint_fixer:
            print("[Antibody] LintFixer not available.")
            return

        issues = self.lint_fixer.scan(ROOT_DIR)
        if not issues:
            print("[Antibody] LintFixer: System is healthy.")
        else:
            print(f"[Antibody] LintFixer: Found {len(issues)} issues.")
            for issue in issues[:5]:  # Limit output
                print(f"  - {issue}")

    def run_structure_guard(self):
        print("[Antibody] Deploying StructureGuard bot...")
        if not self.structure_guard:
            print("[Antibody] StructureGuard not available.")
            return

        issues = self.structure_guard.scan(ROOT_DIR)
        if not issues:
            print("[Antibody] StructureGuard: System is healthy.")
        else:
            print(f"[Antibody] StructureGuard: Found {len(issues)} issues.")
            for issue in issues:
                print(f"  - {issue}")


if __name__ == "__main__":
    antibody = Antibody()
    # Keep alive to listen
    import time

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pass
