#!/usr/bin/env python3
"""
Law Parser (LCI Engine)
Location: 08-infrastructure/02-systems/matrix/law_parser.py
Description: Extracts `yaml rule` blocks from Markdown files.
"""

import re
from pathlib import Path
from typing import Any

import yaml


class LawParser:
    """
    Law-Code Isomorphism Parser. Extracts constraints from L0 docs.

    @semantic-binding-layer: ConstraintPropagation
    @binding-type: instantiation
    @binding-confidence: 0.95
    """

    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.rules = []

    def parse_file(self, file_path: Path) -> list[dict[str, Any]]:
        """Extracts YAML rule blocks from a single Markdown file."""
        try:
            content = file_path.read_text(encoding="utf-8")
        except Exception as e:
            print(f"Error reading {file_path}: {e}")
            return []

        pattern = re.compile(r"```yaml rule\n(.*?)\n```", re.DOTALL)
        matches = pattern.findall(content)

        extracted_rules = []
        for match in matches:
            try:
                rule_data = yaml.safe_load(match)
                if rule_data:
                    rule_data["source_file"] = str(file_path.relative_to(self.root_dir))
                    extracted_rules.append(rule_data)
            except yaml.YAMLError as e:
                print(f"Error parsing YAML rule in {file_path}: {e}")

        return extracted_rules

    def scan_laws(self) -> list[dict[str, Any]]:
        """Scans the entire Heaven layer (L0) for rules."""
        heaven_dir = self.root_dir / "02-heaven"
        if not heaven_dir.exists():
            print(f"Heaven layer not found at {heaven_dir}")
            return []

        all_rules = []
        for file_path in heaven_dir.rglob("*.md"):
            rules = self.parse_file(file_path)
            all_rules.extend(rules)

        self.rules = all_rules
        return all_rules


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[4]
    parser = LawParser(root)
    rules = parser.scan_laws()
    print(f"Found {len(rules)} rules:")
    for r in rules:
        print(f"- [{r.get('id')}] {r.get('name')} (from {r.get('source_file')})")
