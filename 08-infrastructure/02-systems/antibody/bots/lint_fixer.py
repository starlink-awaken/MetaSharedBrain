import os
import re

import yaml


class LintFixer:
    """
    LintFixer: Enforces DocumentStandard.md.
    Checks for:
    1. YAML Frontmatter existence and required fields.
    2. H1 Header existence.
    """

    REQUIRED_FIELDS = ["Type", "Status", "Owner", "Authority", "Created", "Layer", "Constraint"]

    def scan(self, root_dir: str) -> list[str]:
        issues = []
        print(f"[LintFixer] Scanning {root_dir}...")

        for root, _dirs, files in os.walk(root_dir):
            if "09-output/02-archive" in root:
                continue

            for file in files:
                if file.endswith(".md"):
                    file_path = os.path.join(root, file)
                    file_issues = self.check_file(file_path)
                    if file_issues:
                        issues.append(f"{file_path}: {', '.join(file_issues)}")

        return issues

    def check_file(self, file_path: str) -> list[str]:
        issues = []
        try:
            with open(file_path, encoding="utf-8") as f:
                content = f.read()

            # Check Frontmatter
            if not content.startswith("---"):
                issues.append("Missing Frontmatter")
            else:
                try:
                    # Extract frontmatter
                    parts = content.split("---", 2)
                    if len(parts) < 3:
                        issues.append("Malformed Frontmatter")
                    else:
                        fm_content = parts[1]
                        fm = yaml.safe_load(fm_content)
                        if not fm:
                            issues.append("Empty Frontmatter")
                        else:
                            for field in self.REQUIRED_FIELDS:
                                if field not in fm:
                                    issues.append(f"Missing field: {field}")
                except Exception as e:
                    issues.append(f"YAML Error: {str(e)}")

            # Check H1
            if not re.search(r"^#\s+.+$", content, re.MULTILINE):
                issues.append("Missing H1 Header")

        except Exception as e:
            issues.append(f"Read Error: {str(e)}")

        return issues


if __name__ == "__main__":
    # Test run
    fixer = LintFixer()
    # Scan a safe directory first
    test_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
    results = fixer.scan(test_dir)
    for res in results[:5]:  # Show first 5
        print(res)
