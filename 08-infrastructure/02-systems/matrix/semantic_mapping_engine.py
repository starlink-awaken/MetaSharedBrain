import logging
import re
from pathlib import Path
from typing import Any

import yaml
from semantic_mapping_models import BindingType, MetaPattern, SemanticBinding, VerificationMethod

logger = logging.getLogger("SML")

class SemanticMappingEngine:
    def __init__(self, root_dir: Path | None = None):
        if not root_dir:
            current_path = Path(__file__).resolve()
            for parent in current_path.parents:
                if parent.name == "SharedBrain":
                    self.root_dir = parent
                    break
            else:
                self.root_dir = current_path.parents[3]
        else:
            self.root_dir = Path(root_dir)

        self.mapping_file = self.root_dir / "08-infrastructure/02-systems/matrix/semantic-mapping.yaml"
        self.meta_patterns: dict[str, MetaPattern] = {}
        self.impl_nodes: dict[str, Any] = {}
        self.bindings: list[SemanticBinding] = []
        self._loaded = False

    def load_mappings(self):
        if not self.mapping_file.exists():
            return
        with open(self.mapping_file) as f:
            data = yaml.safe_load(f) or {}

        # Load Patterns
        patterns_data = data.get("patterns", {})
        for pid, pdata in patterns_data.items():
            self.meta_patterns[pid] = MetaPattern(
                id=pid,
                name=pdata.get("name", pid),
                source_file=pdata.get("source_file", ""),
                layer=pdata.get("layer", "L-2"),
                definition=pdata.get("definition", "")
            )
            for b in pdata.get("bindings", []):
                # Map string to Enum (Upper case)
                b_type_str = b.get("binding_type", "instantiation").upper()

                self.bindings.append(SemanticBinding(
                    meta_pattern_id=pid,
                    impl_node_id=b.get("impl_node_id", ""),
                    binding_type=BindingType[b_type_str] if b_type_str in BindingType.__members__ else BindingType.INSTANTIATION,
                    confidence=float(b.get("confidence", 1.0)),
                    verification_method=VerificationMethod.CODE_ANALYSIS,
                    evidence=b.get("evidence", [])
                ))

        # Load Impl Nodes
        for _mid, mdata in data.get("implementation_nodes", {}).items():
            for node in mdata:
                # IMPORTANT: Normalize ID for lookup
                self.impl_nodes[node['id']] = node
        self._loaded = True

    def verify_in_code(self) -> dict[str, bool]:
        results = {}
        if not self._loaded:
            self.load_mappings()
        for node_id, node in self.impl_nodes.items():
            path = self.root_dir / node['file_path']
            if not path.exists():
                results[node_id] = False
                continue
            try:
                content = path.read_text(encoding="utf-8")
                bound_patterns = [b.meta_pattern_id for b in self.bindings if b.impl_node_id == node_id]

                verified = False
                for pid in bound_patterns:
                    # HEAL: Case-insensitive search for @semantic-binding-layer
                    if re.search(rf"@semantic-binding(-layer)?:\s*{re.escape(pid)}\b", content, re.IGNORECASE):
                        verified = True
                        break
                results[node_id] = verified
            except Exception:
                results[node_id] = False
        return results

    def inject_into_matrix(self, matrix_engine):
        if not self._loaded:
            self.load_mappings()
        v_results = self.verify_in_code()

        for pid, pattern in self.meta_patterns.items():
            p_bindings = [b for b in self.bindings if b.meta_pattern_id == pid]
            confs = []
            for b in p_bindings:
                is_v = v_results.get(b.impl_node_id, False)
                # DYNAMIC INJECTION: If code binding verified, use 1.0. Else 0.1.
                confs.append(b.confidence if is_v else 0.1)

            avg = sum(confs)/len(confs) if confs else 0.0

            # INJECT: Update the actual_state of the ConceptNode
            if pid not in matrix_engine.nodes:
                matrix_engine.add_node(pid, pattern.layer, "Meta-Pattern")

            matrix_engine.nodes[pid].actual_state = avg
            matrix_engine.nodes[pid].type = "Meta-Pattern"

            for b in p_bindings:
                if b.impl_node_id not in matrix_engine.nodes:
                    matrix_engine.add_node(b.impl_node_id, "L4", "Implementation")

                # FORCE ACTUAL STATE: If SML verified it, it is 1.0 (REALITY)
                is_v = v_results.get(b.impl_node_id, False)
                matrix_engine.nodes[b.impl_node_id].actual_state = 1.0 if is_v else 0.0

                b_type = b.binding_type.value if hasattr(b.binding_type, "value") else str(b.binding_type)
                matrix_engine.add_edge(pid, b.impl_node_id, f"implemented_by[{b_type}]", weight=b.confidence)

    def get_stats(self):
        return {"patterns_loaded": len(self.meta_patterns), "impl_nodes_loaded": len(self.impl_nodes), "bindings_total": len(self.bindings)}
