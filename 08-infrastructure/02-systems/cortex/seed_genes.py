import sys
from pathlib import Path

# 🎯 Path Alignment
ROOT_DIR = Path(__file__).resolve().parents[3]
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/memory"))
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/cortex"))

from gene_registry import GeneRegistry  # noqa: E402
from hive_memory import HiveMemory  # noqa: E402


def seed_genes():
    print("--- Seeding GENE Library ---")
    memory = HiveMemory(db_path=str(ROOT_DIR / "07-memory/04-sqlite/hive_memory.db"))
    registry = GeneRegistry(memory)

    # 1. Register Public Skill GENE: Coding
    registry.register_gene("skill_coding", "Pro-Coding", "skill", "Advanced SWE logic", "1.0", "@Prime")
    registry.add_fragment("skill_coding", "intent_penetration", "Deconstruct goal into primitives. Verify inputs.")
    registry.add_fragment("skill_coding", "verification", "Pre-flight rule check. Post-commit lint verification.")
    registry.add_fragment("skill_coding", "output_std", "Markdown format. Frontmatter mandatory. Summary required.")

    # 2. Register Public Skill GENE: Security
    registry.register_gene("skill_security", "Hardened-Security", "skill", "L0/L2 boundary enforcement", "1.0", "@Prime")
    registry.add_fragment("skill_security", "threat_model", "Identify L0/L2 violations. Check for injection.")
    registry.add_fragment("skill_security", "intercept", "Intercept unsafe commands. Request Sudo if needed.")

    # 3. Register @Architect Pro-GENE
    registry.register_gene("persona_architect", "@Architect", "persona", "Systems Thinking specialist", "2.0", "@Prime")
    registry.add_fragment("persona_architect", "intent_penetration", "Map user request to Ten-Pillar architecture. Identify which pillar is affected.")
    registry.add_fragment("persona_architect", "structural_audit", "Verify consistency with 00-origin元模式. Check for pattern drift.")
    registry.add_fragment("persona_architect", "signing", "Sign all architectural declarations with Sovereign Key.")

    print("✅ Seeding complete.")

if __name__ == "__main__":
    seed_genes()
