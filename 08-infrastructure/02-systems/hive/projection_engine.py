"""
Projection Engine (Consciousness Synchronization)
Location: 08-infrastructure/02-systems/hive/projection_engine.py
Description: Synchronizes core configuration and state across distributed nodes.

@semantic-binding-layer: TriadicStructure
@binding-type: orchestrator
@binding-confidence: 1.0
"""

import json
import os
from pathlib import Path


class ProjectionEngine:
    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.sync_manifest = self.root_dir / "04-governance/03-standards/sync-manifest.json"
        self._init_manifest()

    def _init_manifest(self):
        if not self.sync_manifest.exists():
            default = {
                "critical_configs": [
                    "02-heaven/05-fabrication/file-rule.md",
                    "08-infrastructure/02-systems/matrix/semantic-mapping.yaml"
                ],
                "state_exports": [
                    "09-output/zeroclaw_physical_state.json"
                ]
            }
            self.sync_manifest.parent.mkdir(parents=True, exist_ok=True)
            self.sync_manifest.write_text(json.dumps(default, indent=2))

    def project_state(self, target_node_id: str):
        """Prepares a state package for another node."""
        print(f"[Projection] Preparing state projection for {target_node_id}...")
        with open(self.sync_manifest) as f:
            manifest = json.load(f)

        projection_bundle = {
            "node_id": target_node_id,
            "timestamp": os.popen("date").read().strip(),
            "payload": {}
        }

        for path_str in manifest["critical_configs"] + manifest["state_exports"]:
            path = self.root_dir / path_str
            if path.exists():
                projection_bundle["payload"][path_str] = path.read_text()

        export_path = self.root_dir / f"09-output/projections/to_{target_node_id}.json"
        export_path.parent.mkdir(parents=True, exist_ok=True)
        export_path.write_text(json.dumps(projection_bundle, indent=2))
        print(f"[Projection] Bundle sealed: {export_path}")

if __name__ == "__main__":
    current_path = Path(__file__).resolve()
    root = current_path.parents[3]
    pe = ProjectionEngine(root)
    pe.project_state("Node-Beta-Remote")
