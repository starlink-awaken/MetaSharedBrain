"""
SkillForge 2.0 (The Composer)
Location: 08-infrastructure/02-systems/skillforge/skillforge.py
Description: Orchestrates atomic skills and system structure evolution based on EGMP Protocols.

@semantic-binding-layer: EvolutionaryOpenness
@binding-type: instantiation
@binding-confidence: 1.0
"""

import datetime
import os
import sys
from pathlib import Path

# Add project root to path
current_path = Path(__file__).resolve()
for parent in current_path.parents:
    if parent.name == "SharedBrain":
        ROOT_DIR = parent
        break
else:
    ROOT_DIR = current_path.parents[3]

sys.path.append(str(ROOT_DIR))
sys.path.append(os.path.join(str(ROOT_DIR), "08-infrastructure/02-systems/cortex"))

try:
    from egmp import EGMPEngine
except ImportError:
    EGMPEngine = None

class SkillForge:
    def __init__(self, root_dir: str = str(ROOT_DIR)):
        self.root_dir = Path(root_dir)
        self.egmp = EGMPEngine(self.root_dir) if EGMPEngine else None

    def evolve_structure(self, layer_id: str):
        """
        Generates physical structure (INDEX.md) for a missing system layer.
        """
        print(f"[SkillForge] Evolving structure for layer: {layer_id}")

        # Mapping Layer IDs to physical directories
        layer_map = {
            "L-3": "00-origin/01-declarations",
            "L-2": "00-origin/02-meta-arch",
            "L-1": "01-philosophy",
            "L0": "02-heaven",
            "L1": "03-vision",
            "L2": "04-governance",
            "L3": "05-actors",
            "L4": "08-infrastructure"
        }

        target_dir = self.root_dir / layer_map.get(layer_id, "")
        if not target_dir.exists():
            target_dir.mkdir(parents=True, exist_ok=True)

        index_path = target_dir / "INDEX.md"
        if not index_path.exists():
            content = f"""---
Type: Index
Status: ACTIVE
Version: 1.0
Owner: @Prime
Created: {datetime.date.today().isoformat()}
Layer: L4
Constraint: REQUIRED
---

# {layer_id} System Index

## 0. 形式化摘要 ≝

```
{layer_id} ≝ {{ Placeholder for {layer_id} Logic }}
```

## 1. 简介
自动生成的 {layer_id} 层占位符。
"""
            index_path.write_text(content, encoding='utf-8')
            print(f"  [Created] {index_path}")
        else:
            print(f"  [Exists] {index_path}")

    def compose(self, protocol_id: str):
        if not self.egmp:
            return
        self.egmp.load_protocols()
        protocol = self.egmp.get_protocol(protocol_id)
        if not protocol:
            return
        print(f"[SkillForge] Composed from {protocol_id}")

if __name__ == "__main__":
    forge = SkillForge()
    # If run directly, list fractures? For now, test one.
    forge.evolve_structure("L-3")
