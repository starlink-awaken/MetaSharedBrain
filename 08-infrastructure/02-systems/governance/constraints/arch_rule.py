from pathlib import Path


class ArchitectureRuleEngine:
    def __init__(self, root_dir: str):
        self.root_dir = Path(root_dir)

    def validate_dependency(self, source_layer: str, target_layer: str) -> bool:
        # Strict downward dependency: L(n) -> L(n+1)
        # Layers: L-3, L-2, L-1, L0, L1, L2, L3, L4
        layers = ["L-3", "L-2", "L-1", "L0", "L1", "L2", "L3", "L4"]
        try:
            s_idx = layers.index(source_layer)
            t_idx = layers.index(target_layer)
            return t_idx >= s_idx
        except ValueError:
            return False
