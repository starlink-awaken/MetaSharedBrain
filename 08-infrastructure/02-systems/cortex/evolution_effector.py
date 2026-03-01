"""
Evolution Effector (Phase 15.1: Singular Mutation)
Location: 08-infrastructure/02-systems/cortex/evolution_effector.py
Description: The terminal effector that rewrites system source code based on consensus.

@semantic-binding-layer: EvolutionaryOpenness
@binding-type: instantiation
@binding-confidence: 1.0
"""

import shutil
import subprocess
from pathlib import Path


class EvolutionEffector:
    def __init__(self, root_dir: Path):
        self.root_dir = root_dir

    def apply_mutation(self, target_file: str, patch_logic: callable) -> bool:
        """Applies a functional mutation to a source file with validation."""
        full_path = self.root_dir / target_file
        if not full_path.exists():
            print(f"[Effector] Error: Target {target_file} not found.")
            return False

        print(f"[Effector] MUTATING: {target_file}")

        # 1. Backup
        backup_path = full_path.with_suffix(".py.bak")
        shutil.copy2(full_path, backup_path)

        try:
            content = full_path.read_text(encoding='utf-8')
            # 2. Mutate
            new_content = patch_logic(content)

            if new_content == content:
                print("  [Abort] No change detected.")
                return False

            full_path.write_text(new_content, encoding='utf-8')

            # 3. Validate (Syntax Check)
            result = subprocess.run([sys.executable, "-m", "py_compile", str(full_path)], capture_output=True)
            if result.returncode != 0:
                raise Exception(f"Syntax Error after mutation: {result.stderr.decode()}")

            print(f"  [Success] {target_file} mutated and verified.")
            return True
        except Exception as e:
            print(f"  [Rollback] Mutation Failed: {e}")
            shutil.move(backup_path, full_path)
            return False

import sys  # noqa: E402

if __name__ == "__main__":
    current_path = Path(__file__).resolve()
    root = current_path.parents[3]
    effector = EvolutionEffector(root)

    # Test mutation: Standardize logging prefix in Matrix
    def fix_logger(content):
        return content.replace('[Matrix] Module Import Error', '[Matrix-Core] Import Error')

    effector.apply_mutation("08-infrastructure/02-systems/matrix/matrix.py", fix_logger)
