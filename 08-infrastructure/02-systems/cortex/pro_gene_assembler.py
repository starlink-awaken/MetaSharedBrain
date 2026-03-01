import time
from pathlib import Path

from gene_registry import GeneRegistry


class ProGeneAssembler:
    """
    Dynamic Pro-GENE Assembler (RFC-012).
    Assembles high-density prompts using a 70/30 Hybrid Incubation model.
    """

    def __init__(self, memory, root_dir: Path):
        self.memory = memory
        self.root_dir = root_dir
        self.registry = GeneRegistry(memory)

        # Add metabolism path for DNA residual retrieval
        import sys
        sys.path.append(str(self.root_dir / "08-infrastructure/02-systems/cortex"))
        try:
            from metabolism import EmotionalMetabolism
            self.metabolism = EmotionalMetabolism(memory=self.memory, root_dir=self.root_dir)
        except ImportError:
            self.metabolism = None

    def assemble_prompt(self, role_id: str, skills: list[str]) -> str:
        """
        Main assembly pipeline.
        1. Load Public Skills (70%)
        2. Load DNA Residuals (30%)
        3. Compress and Format
        """
        print(f"[Pro-GENE] Assembling dynamic prompt for {role_id}...")

        # 1. Load Public Skills
        skill_payload = {}
        for skill_id in skills:
            skill_payload.update(self.registry.get_gene_content(skill_id))

        # 2. Load DNA Residuals
        residuals = []
        if self.metabolism:
            lineage = self.metabolism.get_lineage(role_id, limit=3)
            for r in lineage:
                residuals.extend(r.get('traits', []))

        # 3. Format Output
        prompt_parts = [
            f"# Pro-GENE ID: {role_id}_{int(time.time())}",
            "## [CORE_LOGIC]"
        ]

        for key, content in skill_payload.items():
            # Symbolic compression (Placeholder for actual compression algorithm)
            prompt_parts.append(f"<{key.upper()}>: {content}")

        if residuals:
            prompt_parts.append("## [DNA_RESIDUALS]")
            prompt_parts.append(f"INHERITED_TRAITS: {list(set(residuals))}")

        prompt_parts.append("## [EXECUTION_PROTOCOL]")
        prompt_parts.append("1. PENETRATE intent. 2. VERIFY axioms. 3. STANDARDIZE output.")

        return "\n".join(prompt_parts)

if __name__ == "__main__":
    # Test stub
    print("Pro-GENE Assembler Initialized.")
