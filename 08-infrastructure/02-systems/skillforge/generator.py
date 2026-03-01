import json
import sys
from pathlib import Path
from typing import Any

# Add system path for cortex imports
ROOT_DIR = Path(__file__).resolve().parents[3]
sys.path.append(str(ROOT_DIR))

try:
    from infrastructure.systems.cortex.hybrid.router import ModelRouter
except ImportError:
    ModelRouter = None


class SkillGenerator:
    """
    SkillGenerator: The creative core of SkillForge.
    Uses an LLM (via API) to generate Skill definitions and code based on patterns.
    """

    def __init__(self, model_provider: str = "hybrid"):
        self.provider = model_provider
        self.router = ModelRouter() if (ModelRouter and model_provider == "hybrid") else None
        print(f"[SkillGenerator] Initialized with provider: {model_provider}")

    def generate_skill(self, pattern: dict[str, Any]) -> dict[str, str]:
        """
        Generate a skill based on a detected pattern.
        Returns a dict with 'markdown' and 'code' (if applicable).
        """
        print(f"[SkillGenerator] Generating skill from pattern: {pattern.get('name', 'Unknown')}")

        if self.provider == "hybrid" and self.router:
            prompt = (
                f"Generate a technical skill definition for the pattern: {json.dumps(pattern)}\n"
                f"Return valid JSON matching this schema: "
                f'{{"markdown": "# Title\\n...", "code": "python code...", "name": "{pattern.get("name")}"}}\n'
                f"IMPORTANT: Wrap the JSON in ```json and ``` blocks."
            )
            try:
                response = self.router.route(prompt, layer="L3")

                # Robust extraction for JSON block
                import re

                json_match = re.search(r"```json\s*(.*?)\s*```", response, re.DOTALL)
                if json_match:
                    structured_data = json.loads(json_match.group(1).strip())
                else:
                    # Attempt direct parse if block missing
                    structured_data = json.loads(response.strip())

                return {
                    "markdown": structured_data.get(
                        "markdown", f"## {pattern.get('name')}\n\n{response}"
                    ),
                    "code": structured_data.get("code", "# No code provided\npass"),
                    "name": structured_data.get("name", pattern.get("name")),
                }
            except Exception as e:
                print(
                    f"⚠️ [SkillGenerator] Structured generation failed: {e}. Falling back to default."
                )
                return {
                    "markdown": f"## {pattern.get('name')}\n\nFallback content.",
                    "code": "pass",
                }

        # Final Fallback
        return self._mock_generation(pattern)

    def _mock_generation(self, pattern: dict[str, Any]) -> dict[str, str]:
        """Fallback mock generation."""
        name = pattern.get("name", "UnknownSkill")
        return {
            "markdown": f"# {name}\n\nGenerated via Mock (Real logic implemented, but provider failed).",
            "code": f"def {name.lower()}():\n    print('Hello from {name}')\n",
            "name": name
        }

    def generate_playbook(self, goal: str, requirements: list = None) -> dict[str, str]:
        """
        Generate a playbook (YAML) for a given goal.
        """
        print(f"[SkillGenerator] Generating playbook for goal: {goal}")

        if self.provider == "hybrid" and self.router:
            prompt = (
                f"Generate a YAML playbook for the goal: {goal}\nRequirements: {requirements}\n"
                f"Format: YAML with name, description, steps (name, description, tool, method).\n"
                f"IMPORTANT: Wrap the YAML content in ```yaml and ``` blocks."
            )
            try:
                response = self.router.route(prompt, layer="L4")

                # Robust extraction using Regex for code blocks
                import re

                yaml_match = re.search(r"```(?:yaml)?\s*(.*?)\s*```", response, re.DOTALL)
                if yaml_match:
                    yaml_content = yaml_match.group(1).strip()
                else:
                    # Fallback to the whole response if no code block found
                    yaml_content = response.strip()

                # Validate YAML format
                try:
                    import yaml

                    yaml.safe_load(yaml_content)
                except Exception as ve:
                    print(f"⚠️ [SkillGenerator] Generated invalid YAML: {ve}")
                    # Return as is, let downstream handle or retry

                return {"yaml": yaml_content, "filename": f"{goal.lower().replace(' ', '-')}.yaml"}
            except Exception as e:
                print(f"⚠️ [SkillGenerator] Hybrid routing failed: {e}. Falling back to default.")
                return self._mock_playbook_generation(goal, requirements)

        # Final Fallback
        return self._mock_playbook_generation(goal, requirements)

    def _mock_playbook_generation(self, goal: str, requirements: list = None) -> dict[str, str]:
        name = goal.lower().replace(" ", "-")

        steps = []
        if "lint" in goal.lower() or "fix" in goal.lower():
            steps.append(
                {
                    "name": "lint-fix",
                    "tool": "antibody",
                    "method": "fix_lint",
                    "description": "Fix linting errors.",
                }
            )

        if "test" in goal.lower():
            steps.append(
                {
                    "name": "run-tests",
                    "tool": "pytest",
                    "method": "run",
                    "description": "Run test suite.",
                }
            )

        if not steps:
            steps.append(
                {
                    "name": "default-step",
                    "description": f"Action for {goal}",
                    "action": {"tool": "generic", "method": "execute"},
                }
            )

        yaml_content = f"""name: {name}
version: 1.0.0
type: generated
description: Auto-generated playbook for '{goal}'

steps:
"""
        for step in steps:
            yaml_content += f"  - name: {step['name']}\n"
            yaml_content += f"    description: {step['description']}\n"
            if "tool" in step:
                yaml_content += "    action:\n"
                yaml_content += f"      tool: {step['tool']}\n"
                yaml_content += f"      method: {step['method']}\n"

        return {"yaml": yaml_content, "filename": f"{name}.yaml"}


if __name__ == "__main__":
    gen = SkillGenerator()
    result = gen.generate_skill({"name": "TestSkill", "description": "A test pattern"})
    print(result["markdown"])
