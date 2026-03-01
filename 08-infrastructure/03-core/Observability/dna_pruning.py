import os
import shutil
import sys
from pathlib import Path

# Add project root to path
ROOT_DIR = Path("/Volumes/Model/Workspace/SharedBrain")
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/matrix"))

try:
    from taste_scanner import TasteScanner

    scanner = TasteScanner()
except ImportError:
    print("CRITICAL: TasteScanner not found.")
    sys.exit(1)


def prune_dna():
    """
    RFC-012/013 Implementation: DNA Pruning.
    Uses TasteScanner to archive low-quality primitives in 10-support.
    """
    support_dir = ROOT_DIR / "10-support"
    archive_dir = ROOT_DIR / "09-output/02-archive/pruned_dna"
    os.makedirs(archive_dir, exist_ok=True)

    scripts = list(support_dir.glob("**/*.py"))
    print(f"🧹 [DNA_Pruning] Inspecting {len(scripts)} primitives...")

    pruned_count = 0
    total_reclaimed_lines = 0

    for script_path in scripts:
        try:
            with open(script_path) as f:
                content = f.read()

            results = scanner.evaluate_taste(content)
            score = results.get("taste_score", 0.5)

            if score < 0.25:
                rel_path = script_path.relative_to(ROOT_DIR)
                target_path = archive_dir / rel_path
                os.makedirs(target_path.parent, exist_ok=True)

                shutil.move(str(script_path), str(target_path))

                lines = len(content.splitlines())
                pruned_count += 1
                total_reclaimed_lines += lines

                if pruned_count % 10 == 0:
                    print(f"❄️ Archived: {rel_path} (Taste: {score})")

        except Exception:
            continue

    print("\n🏆 DNA Pruning Complete.")
    print(f"✅ Pruned: {pruned_count} files")
    print(f"✅ Reclaimed: {total_reclaimed_lines} lines of entropy")
    print(f"📦 Archive: {archive_dir}")


if __name__ == "__main__":
    prune_dna()
