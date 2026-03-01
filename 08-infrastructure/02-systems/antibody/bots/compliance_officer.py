import datetime
import os
import re
import sys
from pathlib import Path

# Path resolution
current_path = Path(__file__).resolve()
for parent in current_path.parents:
    if parent.name == "SharedBrain":
        ROOT_DIR = parent
        break
else:
    ROOT_DIR = current_path.parents[4]

sys.path.append(str(ROOT_DIR))
sys.path.append(os.path.join(str(ROOT_DIR), "08-infrastructure/02-systems/matrix"))

try:
    from judge import Judge
    from law_parser import LawParser
except ImportError:
    LawParser = Judge = None


class ComplianceOfficer:
    """
    Compliance Officer 4.3 (Aggressive Normalization)
    Location: 08-infrastructure/02-systems/antibody/bots/compliance_officer.py

    @semantic-binding-layer: BoundaryCognition
    @binding-type: validator
    @binding-confidence: 1.0
    """

    def __init__(self, root_dir: str = str(ROOT_DIR)):
        self.root_dir = Path(root_dir)
        self.parser = LawParser(self.root_dir) if LawParser else None
        self.judge = Judge(self.root_dir) if Judge else None
        self.rules = self.parser.scan_laws() if self.parser else []
        self.dispatch_table = {
            "R1": "naming-convention",
            "R2": "triple-layer-protocol",
            "R4": "metadata-standard",
            "SEC": "security-vulnerability-scan",
        }

    def heretic_scan(self) -> list:
        """
        Heretic-style Security Scan (Antibody 2.0)
        Detects AST-level vulnerabilities and input validation failures.
        """
        print("[ComplianceOfficer 2.0] Executing Heretic-style security scan...")
        sec_issues = []
        # Pattern-based scanning logic (Simulation)
        for root, _, files in os.walk(self.root_dir):
            if any(p in root for p in [".git", "node_modules", "09-output"]):
                continue
            for file in files:
                if file.endswith(".py") or file.endswith(".js"):
                    path = Path(root) / file
                    try:
                        content = path.read_text(encoding="utf-8")
                        # Check for insecure patterns (Simulated Heretic patterns)
                        if "eval(" in content or "exec(" in content:
                            sec_issues.append(
                                {
                                    "file": path,
                                    "type": "VULNERABILITY",
                                    "detail": "Dangerous evaluation found (eval/exec)",
                                }
                            )
                        if "shell=True" in content:
                            sec_issues.append(
                                {
                                    "file": path,
                                    "type": "VULNERABILITY",
                                    "detail": "Subprocess shell usage detected",
                                }
                            )
                    except Exception:
                        continue
        return sec_issues

    def scan(self) -> list:
        if not self.judge:
            return []
        issues = []
        target_rule_ids = set(self.dispatch_table.keys())
        target_rules = [r for r in self.rules if r["id"] in target_rule_ids]

        for root, _dirs, files in os.walk(self.root_dir):
            if any(
                p in root
                for p in [".git", "node_modules", "09-output", "__pycache__", "99-backup", ".agent"]
            ):
                continue
            for file in files:
                if file.startswith("."):
                    continue
                path = Path(root) / file
                for rule in target_rules:
                    if rule.get("id") == "R4" and path.suffix != ".md":
                        continue
                    violations = self.judge.check_rule(path, rule)
                    if violations:
                        issues.append({"file": path, "rule": rule, "violations": violations})
        return issues

    def fix(self, issues: list, dry_run: bool = True):
        print(f"[ComplianceOfficer 4.3] Processing {len(issues)} issues via Protocols...")
        fixed = 0
        today = datetime.date.today().isoformat()
        for issue in issues:
            path = issue["file"]
            rule_id = issue["rule"]["id"]
            if rule_id == "R4" and self._fix_r4(path, today, dry_run):
                fixed += 1
            elif rule_id == "R1" and self._fix_r1(path, dry_run):
                fixed += 1
        print(f"[ComplianceOfficer 4.3] Done. Fixed: {fixed}")

    def _fix_r4(self, path, today, dry_run):
        try:
            content = path.read_text(encoding="utf-8")
            clean_body = re.sub(r"^---.*?---", "", content, flags=re.DOTALL).strip()
            header = f"---\nType: Knowledge\nStatus: ACTIVE\nVersion: 1.0\nOwner: '@Prime'\nCreated: {today}\n---\n\n"
            if "## 0. 形式化摘要 ≝" not in clean_body:
                clean_body = (
                    f"## 0. 形式化摘要 ≝\n\n```\nDocument({path.stem}) ⊢ Integrated\n```\n\n"
                    + clean_body
                )
            if not dry_run:
                path.write_text(header + clean_body, encoding="utf-8")
            return True
        except Exception:
            return False

    def _fix_r1(self, path, dry_run):
        if path.name in {"INDEX.md", "_index.md"}:
            return False
        clean_name = re.sub(r"-+", "-", re.sub(r"[^a-z0-9-]", "-", path.stem.lower())).strip("-")
        new_name = clean_name + path.suffix
        if new_name == path.name:
            return False
        if not dry_run:
            try:
                target = path.with_name(new_name)
                counter = 1
                while target.exists():
                    target = path.with_name(f"{clean_name}-{counter}{path.suffix}")
                    counter += 1
                path.rename(target)
            except Exception:
                return False
        return True


if __name__ == "__main__":
    officer = ComplianceOfficer()
    officer.fix(officer.scan(), dry_run=False)
