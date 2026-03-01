"""
Perfect Pulse Bot
Description: Cleans up corrupted YAML headers and aligns final SML IDs.
"""
import os
import re
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[4]

def fix_corrupted_headers():
    print("[Pulse] Fixing corrupted YAML headers...")
    count = 0
    for root, _, files in os.walk(ROOT_DIR):
        if any(x in root for x in [".git", "node_modules", "99-backup"]):
            continue
        for file in files:
            if not file.endswith(".md"):
                continue
            path = Path(root) / file
            try:
                content = path.read_text(encoding='utf-8')
                # Pattern to catch multiple nested quotes or corrupted Owner tags
                if "Owner:" in content:
                    # Generic cleanup for nested '@' quotes
                    new_content = re.sub(r"Owner:\s*['\"]+@['\"]*(\w+)-?(\w+)?['\"]*", r"Owner: '@\1-\2'", content)
                    new_content = re.sub(r"Owner:\s*['\"]+@Prime['\"]*", r"Owner: '@Prime'", new_content)
                    new_content = new_content.replace("'@'Prime", "'@Prime'").replace("''@", "'@")

                    if new_content != content:
                        path.write_text(new_content, encoding='utf-8')
                        print(f"  [Fixed] Header in {path.relative_to(ROOT_DIR)}")
                        count += 1
            except Exception:
                continue
    print(f"[Pulse] Cleaned {count} headers.")

def align_sml_ids():
    print("[Pulse] Aligning SML IDs for RelationPrimitive...")
    sml_yaml = ROOT_DIR / "08-infrastructure/02-systems/matrix/semantic-mapping.yaml"
    if sml_yaml.exists():
        content = sml_yaml.read_text()
        # Ensure ID matches implementation_nodes exactly
        new_content = content.replace("matrix.py:Edge", "08-infrastructure/02-systems/matrix/matrix.py:Edge")
        if new_content != content:
            sml_yaml.write_text(new_content)
            print("  [Aligned] SML YAML IDs.")

if __name__ == "__main__":
    fix_corrupted_headers()
    align_sml_ids()
