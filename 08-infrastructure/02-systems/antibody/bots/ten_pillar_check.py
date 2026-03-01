#!/usr/bin/env python3
"""
Ten-Pillar Check System (Observer Mode)
Location: 08-infrastructure/02-systems/antibody/bots/ten_pillar_check.py
Description: Scans the SharedBrain for structural and semantic violations based on L0-L4 rules.
"""

import os
import re
import sys
from pathlib import Path
from typing import Any

import yaml

sys.path.append(str(Path(__file__).resolve().parents[2] / "matrix"))
try:
    from law_parser import LawParser
except ImportError:
    sys.path.append(
        str(Path(__file__).resolve().parents[4] / "08-infrastructure/02-systems/matrix")
    )
    from law_parser import LawParser

ROOT_DIR = Path(__file__).resolve().parents[4]
REPORT_DIR = ROOT_DIR / "09-output/01-reports"
IGNORE_DIRS = {
    ".git",
    ".obsidian",
    ".trash",
    "node_modules",
    "__pycache__",
    ".DS_Store",
    "06-context/30-areas/rfc/active/reviews",
    "09-output",
}
IGNORE_FILES = {
    ".DS_Store",
    ".gitignore",
    "package.json",
    "package-lock.json",
    "requirements.txt",
    "README.md",
    "LICENSE",
    "CLAUDE.md",
    "AGENTS.md",
    "SOUL.md",
    "METAX.md",
    "Makefile",
    "CONTRIBUTING.md",
    "CODE_OF_CONDUCT.md",
    "SECURITY.md",
}


def check_rule(path: Path, rule: dict[str, Any]) -> list[str]:
    violations = []

    if not path.match(rule.get("scope", "*")):
        return []

    for ignore_pattern in rule.get("ignore", []):
        if path.match(ignore_pattern):
            return []

    constraint = rule.get("constraint", {})
    c_type = constraint.get("type")

    if c_type == "regex":
        pattern = constraint.get("pattern")
        target = path.name
        if rule.get("id") == "R1":
            clean_name = re.sub(r"^\d+-", "", path.stem if path.is_file() else path.name)
            if not re.match(pattern, clean_name):
                violations.append(f"{rule['id']}: {rule['message']} (Found: {clean_name})")
        else:
            if not re.match(pattern, target):
                violations.append(f"{rule['id']}: {rule['message']}")

    elif c_type == "content_regex":
        try:
            content = path.read_text(encoding="utf-8")
            if not re.search(constraint.get("pattern"), content):
                violations.append(f"{rule['id']}: {rule['message']}")
        except Exception:
            pass

    elif c_type == "frontmatter":
        try:
            content = path.read_text(encoding="utf-8")
            match = re.match(r"^---\n(.*?)\n---", content, re.DOTALL)
            if not match:
                violations.append(f"{rule['id']}: Missing YAML frontmatter")
            else:
                frontmatter = yaml.safe_load(match.group(1))
                for field in constraint.get("required", []):
                    if field not in frontmatter:
                        violations.append(f"{rule['id']}: Missing metadata '{field}'")
        except Exception as e:
            violations.append(f"{rule['id']}: Frontmatter error: {str(e)}")

    elif c_type == "custom":
        func_name = constraint.get("function")
        if func_name == "check_hierarchy":
            violations.extend(check_hierarchy(path))

    return violations


def check_hierarchy(path: Path) -> list[str]:
    violations = []
    relative_path = path.relative_to(ROOT_DIR)
    parts = relative_path.parts

    if not parts:
        return []

    top_level = parts[0]

    valid_pillars = {
        "00-origin",
        "01-philosophy",
        "02-heaven",
        "03-vision",
        "04-governance",
        "05-actors",
        "06-context",
        "07-memory",
        "08-infrastructure",
        "09-output",
        "10-support",
    }

    if len(parts) == 1 and path.is_file():
        return []

    if top_level not in valid_pillars:
        violations.append(f"R3: Invalid top-level directory '{top_level}'")

    return violations


def scan_brain():
    print(f"Starting Dynamic Ten-Pillar Check on {ROOT_DIR}...")

    parser = LawParser(ROOT_DIR)
    rules = parser.scan_laws()
    print(f"Loaded {len(rules)} dynamic rules from L0 Heaven Layer.")

    all_violations = {}

    for root, dirs, files in os.walk(ROOT_DIR):
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]

        for file in files:
            if file in IGNORE_FILES:
                continue

            file_path = Path(root) / file

            if file.startswith("."):
                continue

            file_violations = []

            for rule in rules:
                file_violations.extend(check_rule(file_path, rule))

            if file_violations:
                all_violations[str(file_path.relative_to(ROOT_DIR))] = file_violations

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    report_path = REPORT_DIR / "pillar-check.log"

    with open(report_path, "w") as f:
        f.write("Ten-Pillar Check Report (Dynamic Mode)\n")
        f.write(f"Date: {os.popen('date').read().strip()}\n")
        f.write(f"Rules Loaded: {len(rules)}\n")
        f.write(f"Total Violations: {len(all_violations)}\n")
        f.write("-" * 40 + "\n")

        for fpath, vlist in all_violations.items():
            f.write(f"\nFile: {fpath}\n")
            for v in vlist:
                f.write(f"  - {v}\n")

    print(f"Scan complete. Found {len(all_violations)} files with violations.")
    print(f"Report saved to: {report_path}")

    if all_violations:
        print("\nTop 5 Violations:")
        for _i, (fpath, vlist) in enumerate(list(all_violations.items())[:5]):
            print(f"{fpath}: {vlist}")


if __name__ == "__main__":
    scan_brain()


if __name__ == "__main__":
    scan_brain()
