"""
Ontology Extractor 2.0 (Reverse Modeling Hub)
Location: 08-infrastructure/02-systems/cortex/ontology_extractor.py
Description: Scans L4 codebases to discover L-2 architectural patterns.
"""

import os
import re
from pathlib import Path


class OntologyExtractor:
    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.search_dirs = [
            self.root_dir / "08-infrastructure/02-systems",
            self.root_dir / "05-actors"
        ]

    def extract_system_ontology(self) -> dict[str, list[str]]:
        """
        Scans all code for semantic bindings.
        Returns: { 'PatternID': ['file_path_1', 'file_path_2'] }
        """
        ontology = {}
        for sdir in self.search_dirs:
            if not sdir.exists():
                continue
            for root, _, files in os.walk(sdir):
                for file in files:
                    if file.endswith((".py", ".sh", ".js")):
                        path = Path(root) / file
                        found = self._extract_from_file(path)
                        for pattern in found:
                            if pattern not in ontology:
                                ontology[pattern] = []
                            ontology[pattern].append(str(path.relative_to(self.root_dir)))
        return ontology

    def _extract_from_file(self, file_path: Path) -> list[str]:
        try:
            content = file_path.read_text(encoding='utf-8')
            # Match @semantic-binding-layer: PatternName
            patterns = re.findall(r"@semantic-binding(?:-layer)?:\s*(\w+)", content)
            return list(set(patterns))
        except Exception:
            return []

if __name__ == "__main__":
    # Test
    current_path = Path(__file__).resolve()
    root = current_path.parents[3]
    extractor = OntologyExtractor(root)
    print(f"[Reverse] Discovered Ontology: {extractor.extract_system_ontology()}")
