"""
EGMP Protocol Engine (The Methodology Engine)
Location: 08-infrastructure/02-systems/cortex/egmp.py
Description: Parses EGMP RFCs into executable protocol objects.
"""

import os
import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml


@dataclass
class Protocol:
    id: str
    name: str
    path: Path
    status: str
    triggers: list[str] = field(default_factory=list)
    mechanisms: list[str] = field(default_factory=list)
    outputs: list[str] = field(default_factory=list)

class EGMPEngine:
    """
    EGMP Protocol Engine. Executes methodology from RFCs.

    @semantic-binding-layer: EvolutionaryOpenness
    @binding-type: instantiation
    @binding-confidence: 0.95
    """

    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.protocols: dict[str, Protocol] = {}
        # Default path for active protocols
        self.rfc_path = self.root_dir / "06-context/30-areas/rfc/active"

    def load_protocols(self):
        """
        Scan active RFCs and load EGMP protocols.
        """
        print("[EGMP] Loading Protocols...")

        if not self.rfc_path.exists():
            print(f"[EGMP] Warning: RFC path {self.rfc_path} not found.")
            return

        count = 0
        for root, _, files in os.walk(self.rfc_path):
            for file in files:
                if not file.endswith(".md") or not file.startswith("rfc--"):
                    continue

                path = Path(root) / file
                protocol = self._parse_protocol(path)
                if protocol:
                    self.protocols[protocol.id] = protocol
                    count += 1

        print(f"[EGMP] Loaded {count} protocols.")

    def _parse_protocol(self, path: Path) -> Protocol | None:
        try:
            content = path.read_text(encoding="utf-8")

            # Extract Frontmatter
            match = re.match(r"^---\n(.*?)\n---", content, re.DOTALL)
            if not match:
                return None

            frontmatter = yaml.safe_load(match.group(1))
            pid = frontmatter.get("ID", path.stem)
            status = frontmatter.get("Status", "UNKNOWN")

            # Extract Title
            title_match = re.search(r"^#\s+(.*)", content, re.MULTILINE)
            name = title_match.group(1) if title_match else path.stem

            protocol = Protocol(id=pid, name=name, path=path, status=status)

            # Extract Triggers (Section 2.1 or similar)
            # Heuristic: Look for "触发条件" or "Trigger"
            trigger_section = re.search(r"##\s+.*(?:触发条件|Trigger).*?\n((?:- .*?\n)+)", content, re.IGNORECASE | re.DOTALL)
            if trigger_section:
                triggers = re.findall(r"-\s+(.*)", trigger_section.group(1))
                protocol.triggers = [t.strip() for t in triggers]

            # Extract Mechanisms (Section 2)
            mech_section = re.search(r"##\s+.*(?:机制|Mechanism).*?\n((?:- .*?\n)+)", content, re.IGNORECASE | re.DOTALL)
            if mech_section:
                mechs = re.findall(r"-\s+(.*)", mech_section.group(1))
                protocol.mechanisms = [m.strip() for m in mechs]

            # Extract Outputs (Section 2.2)
            out_section = re.search(r"##\s+.*(?:产出物|Output).*?\n((?:- .*?\n)+)", content, re.IGNORECASE | re.DOTALL)
            if out_section:
                outs = re.findall(r"-\s+(.*)", out_section.group(1))
                protocol.outputs = [o.strip() for o in outs]

            return protocol

        except Exception as e:
            print(f"[EGMP] Error parsing {path.name}: {e}")
            return None

    def get_protocol(self, pid: str) -> Protocol | None:
        return self.protocols.get(pid)

    def list_protocols(self) -> list[str]:
        return list(self.protocols.keys())

if __name__ == "__main__":
    # Test run
    # Correct root path calculation:
    # This file is in 08-infrastructure/02-systems/cortex/
    # Root is ../../../..
    current_file = Path(__file__).resolve()
    root = current_file.parents[3]

    engine = EGMPEngine(root)
    engine.load_protocols()

    print("\n[EGMP] Sample Protocols:")
    for pid in list(engine.protocols.keys())[:5]:
        p = engine.get_protocol(pid)
        print(f"- {p.id}: {p.name}")
        print(f"  Triggers: {p.triggers}")
        print(f"  Outputs: {p.outputs}")
