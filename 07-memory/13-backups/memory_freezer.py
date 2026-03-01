"""
Memory Freezer (Phase 12: Permafrost Memory)
Location: 07-memory/11-backups/memory_freezer.py
Description: Creates immutable snapshots of the digital organism's soul.

@semantic-binding-layer: BootstrapVerification
@binding-type: orchestrator
@binding-confidence: 1.0
"""

import datetime
import json
import shutil
from pathlib import Path


class MemoryFreezer:
    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.vault_dir = self.root_dir / "07-memory/11-backups/vaults"
        self.db_source = self.root_dir / "07-memory/04-sqlite/memory.db"
        self.vault_dir.mkdir(parents=True, exist_ok=True)

    def freeze_soul(self) -> str:
        """Packages L-2, L0, and L4 states into a Permafrost Snapshot."""
        timestamp = datetime.datetime.now().strftime("%Y%m%d--%H%M")
        snapshot_id = f"soul-snapshot-{timestamp}"
        snapshot_path = self.vault_dir / snapshot_id
        snapshot_path.mkdir(exist_ok=True)

        print(f"[Freezer] Initiating Soul Freeze: {snapshot_id}")

        # 1. Capture L-2 (Ontology)
        shutil.copytree(self.root_dir / "00-origin", snapshot_path / "00-origin", dirs_exist_ok=True)

        # 2. Capture L0 (Laws)
        shutil.copytree(self.root_dir / "02-heaven", snapshot_path / "02-heaven", dirs_exist_ok=True)

        # 3. Capture L4 (Memory DB)
        if self.db_source.exists():
            shutil.copy2(self.db_source, snapshot_path / "memory.db")

        # 4. Seal with Metadata
        metadata = {
            "snapshot_id": snapshot_id,
            "timestamp": timestamp,
            "hash": "SHA256-PLACEHOLDER",
            "integrity_level": "PERMA_FROST"
        }
        with open(snapshot_path / "manifest.json", 'w') as f:
            json.dump(metadata, f, indent=2)

        print(f"[Freezer] Soul Frozen at: {snapshot_path}")
        return str(snapshot_path)

if __name__ == "__main__":
    current_path = Path(__file__).resolve()
    for parent in current_path.parents:
        if parent.name == "SharedBrain":
            root = parent
            break
    else:
        root = Path.cwd()

    freezer = MemoryFreezer(root)
    freezer.freeze_soul()
