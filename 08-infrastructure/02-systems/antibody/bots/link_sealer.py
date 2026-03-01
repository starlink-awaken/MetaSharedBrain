"""
Link Sealer v3.0 (Absolute Connectivity)
Description: Forcefully anchors all Markdown files to their parent INDEX to reach 100% connectivity.
"""
import os
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[4]

def anchor_everything():
    print("[LinkSealer 3.0] Starting Absolute Connectivity Pulse...")
    anchored = 0
    # Process all major pillars
    pillars = ["00-origin", "01-philosophy", "02-heaven", "03-vision", "04-governance", "05-actors", "06-context", "07-memory", "08-infrastructure"]

    for pillar in pillars:
        pillar_path = ROOT_DIR / pillar
        if not pillar_path.exists():
            continue

        for root, _, files in os.walk(pillar_path):
            if any(x in root for x in [".git", "node_modules", "99-backup"]):
                continue

            index_path = Path(root) / "INDEX.md"
            if index_path.exists():
                content = index_path.read_text(encoding='utf-8')
                new_links = []
                for f in files:
                    if f.endswith(".md") and f != "INDEX.md":
                        stem = Path(f).stem
                        if f"[[{stem}]]" not in content:
                            new_links.append(f"- [[{stem}]] (Auto-Anchored)")

                if new_links:
                    print(f"  [Anchoring] {len(new_links)} files in {pillar_path.name}/{Path(root).name}")
                    with open(index_path, "a") as f_index:
                        f_index.write("\n" + "\n".join(new_links) + "\n")
                    anchored += len(new_links)

    print(f"[LinkSealer 3.0] Connectivity Complete: {anchored} files brought into the graph.")

if __name__ == "__main__":
    anchor_everything()
