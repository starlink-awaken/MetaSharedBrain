import os


class StructureGuard:
    """
    StructureGuard: Enforces the Ten Pillars directory structure.
    """

    PILLARS = [
        "00-origin",
        "01-philosophy",
        "02-heaven",
        "03-vision",
        "04-governance",
        "05-actors",
        "06-context",
        "07-memory",
        "08-infrastructure",
        "09-output",
        "10-support",
    ]

    def scan(self, root_dir: str) -> list[str]:
        issues = []
        print("[StructureGuard] Scanning root structure...")

        existing_dirs = os.listdir(root_dir)

        # Check for missing pillars
        for pillar in self.PILLARS:
            if pillar not in existing_dirs:
                issues.append(f"Missing Pillar: {pillar}")

        # Check for unknown top-level directories (Entropy)
        # We allow some standard files/dirs like README.md, .git, etc.
        ALLOWED = self.PILLARS + [
            ".git",
            ".gitignore",
            ".obsidian",
            ".sisyphus",
            ".claude",
            "README.md",
            "SOUL.md",
            "METAX.md",
            "CLAUDE.md",
            "AGENTS.md",
            "node_modules",
            "package.json",
            "package-lock.json",
            "tsconfig.json",
        ]

        for item in existing_dirs:
            if item not in ALLOWED and os.path.isdir(os.path.join(root_dir, item)):
                # Check if it's a hidden dir or something we should ignore
                if not item.startswith("."):
                    issues.append(f"Unknown Top-Level Directory: {item}")

        # SACRED LAYERS PROTECTION
        # Ensure 00-04 are never empty
        SACRED_LAYERS = ["00-origin", "01-philosophy", "02-heaven", "03-vision", "04-governance"]
        for layer in SACRED_LAYERS:
            layer_path = os.path.join(root_dir, layer)
            if os.path.exists(layer_path) and not os.listdir(layer_path):
                issues.append(f"CRITICAL: Sacred Layer {layer} is EMPTY!")

        return issues


if __name__ == "__main__":
    guard = StructureGuard()
    test_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
    results = guard.scan(test_dir)
    for res in results:
        print(res)
