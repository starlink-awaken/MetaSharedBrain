import os
import shutil


class SkillSandbox:
    """
    SkillSandbox: A safe environment to test generated skills.
    """

    def __init__(self, sandbox_dir: str = "/tmp/skillforge_sandbox"):
        self.sandbox_dir = sandbox_dir
        if not os.path.exists(self.sandbox_dir):
            os.makedirs(self.sandbox_dir)
        print(f"[SkillSandbox] Initialized at {self.sandbox_dir}")

    def test_skill(self, skill_data: dict[str, str]) -> bool:
        """
        Deploy skill to sandbox and run verification.
        """
        filename = skill_data.get("filename", "temp_skill.md")
        content = skill_data.get("markdown", "")

        file_path = os.path.join(self.sandbox_dir, filename)

        print(f"[SkillSandbox] Deploying {filename} to sandbox...")
        try:
            with open(file_path, "w") as f:
                f.write(content)

            # Verification 1: Check if file exists and is not empty
            if not os.path.exists(file_path) or os.path.getsize(file_path) == 0:
                print("[SkillSandbox] Verification Failed: File creation failed.")
                return False

            # Verification 2: Check Frontmatter (using LintFixer logic conceptually)
            if not content.startswith("---"):
                print("[SkillSandbox] Verification Failed: Missing Frontmatter.")
                return False

            print(f"[SkillSandbox] Verification Passed for {filename}.")
            return True

        except Exception as e:
            print(f"[SkillSandbox] Error: {e}")
            return False

    def cleanup(self):
        """Clean up the sandbox."""
        try:
            shutil.rmtree(self.sandbox_dir)
            print("[SkillSandbox] Cleanup complete.")
        except Exception as e:
            print(f"[SkillSandbox] Cleanup error: {e}")


if __name__ == "__main__":
    sandbox = SkillSandbox()
    success = sandbox.test_skill(
        {"filename": "test.md", "markdown": "---\nType: Skill\n---\n# Test\n"}
    )
    print(f"Test Success: {success}")
    sandbox.cleanup()
