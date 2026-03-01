"""
LinearRAG Core Engine
Location: 08-infrastructure/02-systems/memory/linear_rag_core.py
Description: Implements Tri-Graph indexing and semantic propagation.

@semantic-binding-layer: EvolutionaryOpenness
@binding-type: instantiation
@binding-confidence: 0.85
"""

import copy
import re
from pathlib import Path


class LinearRAG:
    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.entity_map: dict[str, set[str]] = {}  # Entity -> Set[FilePaths]
        self.tri_graph: dict[str, set[str]] = {}   # Entity -> Set[co-occurring entities]
        self._indexed = False

    def extract_entities(self, text: str) -> set[str]:
        """Lightweight entity extraction using pattern matching."""
        entities = set(re.findall(r"\[\[(.*?)(?:\|.*?)?\]\]", text))
        named_entities = set(re.findall(r"\b[A-Z][a-z]{2,}\b", text))
        # Also extract RFC-NNN patterns
        rfc_refs = set(re.findall(r"\bRFC-\d{3,}\b", text))
        return entities.union(named_entities).union(rfc_refs)

    def index_fragment(self, file_path: str, content: str):
        """Indexes a document fragment into the Tri-Graph."""
        entities = self.extract_entities(content)
        for ent in entities:
            if ent not in self.entity_map:
                self.entity_map[ent] = set()
            self.entity_map[ent].add(file_path)

        # Build co-occurrence graph: entities sharing the same document are connected
        entity_list = list(entities)
        for i, a in enumerate(entity_list):
            if a not in self.tri_graph:
                self.tri_graph[a] = set()
            for b in entity_list[i + 1:]:
                self.tri_graph[a].add(b)
                if b not in self.tri_graph:
                    self.tri_graph[b] = set()
                self.tri_graph[b].add(a)

    def build_index(self, search_dirs: list[Path] | None = None):
        """
        Index all markdown and QMD files in the knowledge base.
        Call once before spread_activation for best results.
        """
        if search_dirs is None:
            search_dirs = [
                self.root_dir / "07-memory/05-knowledge",
                self.root_dir / "07-memory/07-memrl",
                self.root_dir / "07-memory/11-qmd",
            ]

        for d in search_dirs:
            if not d.exists():
                continue
            for ext in ("*.md", "*.qmd"):
                for p in d.rglob(ext):
                    try:
                        self.index_fragment(str(p), p.read_text(encoding="utf-8"))
                    except Exception:
                        pass
        self._indexed = True

    def spread_activation(self, seed_entities: set[str], depth: int = 2) -> set[str]:
        """
        Spreading Activation: propagate from seed entities through the co-occurrence
        graph up to `depth` hops. Weight decays by 0.6x per hop.

        Returns the full set of activated entity names (seeds + discovered).
        """
        if not self._indexed:
            self.build_index()

        activated = copy.deepcopy(seed_entities)
        frontier = set(seed_entities)

        for hop in range(depth):
            next_frontier: set[str] = set()
            decay = 0.6 ** (hop + 1)  # 0.6 → 0.36 → ...
            if decay < 0.1:  # stop if signal too weak
                break

            for entity in frontier:
                neighbors = self.tri_graph.get(entity, set())
                for neighbor in neighbors:
                    if neighbor not in activated:
                        activated.add(neighbor)
                        next_frontier.add(neighbor)

            frontier = next_frontier
            if not frontier:
                break

        return activated

    def get_related_files(self, seed_entities: set[str], depth: int = 1) -> dict[str, float]:
        """
        Returns a dict of {file_path: relevance_score} for all files
        reachable from seed entities within `depth` hops.
        Score = 1.0 for direct match, 0.6^hop for indirect.
        """
        if not self._indexed:
            self.build_index()

        file_scores: dict[str, float] = {}

        # Direct matches (hop 0)
        for ent in seed_entities:
            for fp in self.entity_map.get(ent, set()):
                file_scores[fp] = max(file_scores.get(fp, 0.0), 1.0)

        # Expanded matches (hop 1..depth)
        all_activated = self.spread_activation(seed_entities, depth)
        indirect = all_activated - seed_entities
        for ent in indirect:
            for fp in self.entity_map.get(ent, set()):
                if fp not in file_scores:
                    file_scores[fp] = 0.6  # indirect hit

        return dict(sorted(file_scores.items(), key=lambda x: x[1], reverse=True))
