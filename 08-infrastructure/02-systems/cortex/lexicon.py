"""
Concept Lexicon (The Reverse Engine)
Location: 08-infrastructure/02-systems/cortex/lexicon.py
Description: Parses 00-origin to build an in-memory graph of Concepts and Relations.
"""

import os
import re
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Concept:
    id: str
    layer: str
    path: str
    relations: set[str] = field(default_factory=set)


class ConceptLexicon:
    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.concepts: dict[str, Concept] = {}
        self.origin_path = self.root_dir / "00-origin"

    def build(self):
        """
        Scan 00-origin and build the concept graph.
        """
        print("[Lexicon] Building Concept Graph from 00-origin...")

        if not self.origin_path.exists():
            print(f"[Lexicon] Error: {self.origin_path} not found.")
            return

        for root, _, files in os.walk(self.origin_path):
            for file in files:
                if not file.endswith(".md"):
                    continue

                path = Path(root) / file
                self._parse_file(path)

        print(f"[Lexicon] Loaded {len(self.concepts)} concepts.")

    def _parse_file(self, path: Path):
        try:
            content = path.read_text(encoding="utf-8")

            # Concept ID: Filename without extension (e.g., "HierarchyEmergence")
            concept_id = path.stem
            if concept_id.startswith("-"):  # Handle "-patterns.md"
                concept_id = concept_id.lstrip("-")

            # Layer: Subdirectory name (e.g., "02-meta-arch")
            layer = path.parent.name

            concept = Concept(id=concept_id, layer=layer, path=str(path))

            # Extract Relations: [[WikiLinks]]
            # Regex matches [[Target]] or [[Target|Label]]
            matches = re.findall(r"\[\[(.*?)(?:\|.*?)?\]\]", content)
            for match in matches:
                # Normalize relation ID
                rel_id = match.strip()
                concept.relations.add(rel_id)

            # Extract Headers as Sub-Concepts?
            # For now, let's keep it simple: File = Concept.
            # But if file is "-patterns.md", we might want to extract headers.
            if path.name == "-patterns.md":
                self._extract_sub_concepts(content, layer, path)

            self.concepts[concept_id] = concept

        except Exception as e:
            print(f"[Lexicon] Error parsing {path.name}: {e}")

    def _extract_sub_concepts(self, content: str, layer: str, path: Path):
        """
        Extract H2 headers as concepts from pattern files.
        """
        # Match "## PatternName"
        matches = re.findall(r"^##\s+([a-zA-Z0-9_]+)", content, re.MULTILINE)
        for match in matches:
            sub_id = match.strip()
            self.concepts[sub_id] = Concept(
                id=sub_id,
                layer=layer,
                path=str(path),
                relations={path.stem.lstrip("-")},  # Relate to parent file
            )

    def get_concept(self, concept_id: str) -> Concept:
        return self.concepts.get(concept_id)

    def list_concepts(self) -> list[str]:
        return list(self.concepts.keys())


if __name__ == "__main__":
    # Correct root path calculation:
    # This file is in 08-infrastructure/02-systems/cortex/
    # Root is ../../../..
    current_file = Path(__file__).resolve()

    root = current_file.parents[3]

    lexicon = ConceptLexicon(root)
    lexicon.build()

    print("\n[Lexicon] Sample Concepts:")
    for cid in list(lexicon.concepts.keys())[:5]:
        c = lexicon.get_concept(cid)
        print(f"- {c.id} (Layer: {c.layer}, Relations: {len(c.relations)})")
