"""
Judge (LCI Compliance Engine) 2.0
Location: 08-infrastructure/02-systems/matrix/judge.py
Description: Optimized logic for checking Law-Code Isomorphism.

@semantic-binding-layer: ConstraintPropagation
@binding-type: instantiation
@binding-confidence: 1.0
"""

import re
from pathlib import Path
from typing import Any

import yaml


class Judge:
    def __init__(self, root_dir: Path):
        self.root_dir = Path(root_dir)

    def check_rule(self, path: Path, rule: dict[str, Any]) -> list[str]:
        """
        Check if a file complies with a specific rule.

        @semantic-binding-layer: ConstraintPropagation
        @binding-type: validator
        @binding-confidence: 1.0
        """
        violations = []

        # Scope Check
        scope = rule.get("scope", "*")
        try:
            if not path.match(scope):
                return []
        except Exception:
            return []

        # Ignore Check
        for ignore_pattern in rule.get("ignore", []):
            try:
                if path.match(ignore_pattern) or any(part in str(path) for part in ignore_pattern.split('/')):
                    return []
            except Exception:
                continue

        constraint = rule.get("constraint", {})
        c_type = constraint.get("type")

        if c_type == "regex":
            pattern = constraint.get("pattern")
            target = path.name
            if rule.get("id") == "R1":
                # Handle special case for roles or numeric prefixes
                clean_name = re.sub(r"^\d+-", "", path.stem)
                if not re.match(pattern, clean_name):
                    violations.append(f"{rule['message']} (Found: {clean_name})")
            else:
                if not re.match(pattern, target):
                    violations.append(rule['message'])

        elif c_type == "content_regex":
            try:
                content = path.read_text(encoding="utf-8")
                if not re.search(constraint.get("pattern"), content):
                    violations.append(rule['message'])
            except Exception:
                pass

        elif c_type == "frontmatter":
            try:
                content = path.read_text(encoding="utf-8")
                match = re.match(r"^---\n(.*?)\n---", content, re.DOTALL)
                if not match:
                    violations.append("Missing YAML frontmatter")
                else:
                    # Robust YAML loading for @ symbols
                    try:
                        frontmatter = yaml.safe_load(match.group(1))
                    except yaml.YAMLError:
                        # Attempt cleaning if parser fails on @
                        cleaned_yaml = match.group(1).replace("@", "'@'").replace("''@", "'@")
                        frontmatter = yaml.safe_load(cleaned_yaml)

                    for field in constraint.get("required", []):
                        if field not in frontmatter:
                            violations.append(f"Missing metadata '{field}'")
            except Exception as e:
                violations.append(f"Frontmatter error: {str(e)}")

        elif c_type == "custom":
            func_name = constraint.get("function")
            if func_name == "check_hierarchy":
                violations.extend(self._check_hierarchy(path))

        return violations

    def _check_hierarchy(self, path: Path) -> list[str]:
        violations = []
        # IGNORE .venv and other system folders hardcoded for extreme noise reduction
        path_str = str(path)
        if any(x in path_str for x in [".venv/", ".git/", ".obsidian/", ".trash/", "node_modules/"]):
            return []

        try:
            relative_path = path.relative_to(self.root_dir)
        except ValueError:
            return []

        parts = relative_path.parts
        if not parts:
            return []

        top_level = parts[0]
        valid_pillars = {
            "00-origin", "01-philosophy", "02-heaven", "03-vision",
            "04-governance", "05-actors", "06-context", "07-memory",
            "08-infrastructure", "09-output", "10-support", "99-backup"
        }

        # Root files are allowed
        if len(parts) == 1 and path.is_file():
            return []

        if top_level not in valid_pillars:
            violations.append(f"Invalid top-level directory '{top_level}'")

        return violations
