from pathlib import Path

# Layer index mapping: L-n has lower index, Ln has higher index
# Access rule: actor_layer <= target_layer allows access
# (Higher layers can access lower layers, lower layers need permission for higher)
LAYER_MAP = {
    "00-origin": -2,      # L-2: Genesis-locked
    "01-philosophy": -1,   # L-1: Axiom-locked
    "02-heaven": 0,       # L0: Sealed
    "03-vision": 1,       # L1: Strategic
    "04-governance": 2,   # L2: Governed
    "05-actors": 3,       # L3: Operational
    "06-context": 3,      # L3: Operational
    # 07+, 08+, 09+, 10+, 99+ default to L4 (Open)
}


class FileRuleEngine:
    def __init__(self, root_dir: str):
        self.root_dir = Path(root_dir)

    def _get_layer_from_path(self, filepath: str) -> int | None:
        """
        Map filepath to layer index.

        Returns:
            Layer index: L-2=-2, L-1=-1, L0=0, L1=1, L2=2, L3=3, L4=4
            None if filepath is not in the layer mapping
        """
        # Check prefixes in order (most specific first)
        for prefix, layer_idx in LAYER_MAP.items():
            if filepath.startswith(prefix):
                return layer_idx
        # Default to L4 (Open) for unmapped paths like 07+, 08+, etc.
        return 4

    def validate_access(self, filepath: str, actor_layer: int) -> bool:
        """
        Validate if actor at given layer can access the filepath.

        Access rule: actor_layer <= target_layer allows access
        - Higher layer (smaller index) can access lower layer (larger index)
        - Example: L0 (0) can access L1-L4, L2 (2) can access L3-L4
        """
        target_layer = self._get_layer_from_path(filepath)

        # Actor can access if their layer index <= target layer index
        return actor_layer <= target_layer

    def validate_integrity(self, filepath: str) -> bool:
        path = Path(filepath)
        if path.name.startswith(".") and path.name not in [".layermap.yaml", ".gitignore"]:
            return False
        return True
