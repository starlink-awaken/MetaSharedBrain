import os
import sys
import unittest
from unittest.mock import MagicMock

# Add project root to path
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../"))
sys.path.append(ROOT_DIR)

# Import dependencies directly
import importlib.util  # noqa: E402

# Load SkillGenerator manually to avoid package naming issues with "08-infrastructure"
gen_spec = importlib.util.spec_from_file_location(
    "skillforge_generator",
    os.path.join(ROOT_DIR, "08-infrastructure/02-systems/skillforge/generator.py"),
)
skillforge_generator = importlib.util.module_from_spec(gen_spec)

# CRITICAL: Mock ModelRouter BEFORE exec_module to ensure it's available during import if needed
# but SkillGenerator imports it inside try-except and assigns to None if failed.
# We FORCE it into the module scope.
mock_router_class = MagicMock()
skillforge_generator.ModelRouter = mock_router_class

gen_spec.loader.exec_module(skillforge_generator)
SkillGenerator = skillforge_generator.SkillGenerator


class TestSkillForgeGenerator(unittest.TestCase):
    """
    Verify SkillForge Generator routing and fallbacks.
    """

    def setUp(self):
        # Reset the mock for each test
        self.mock_router_instance = MagicMock()
        mock_router_class.return_value = self.mock_router_instance

        self.generator = SkillGenerator(model_provider="hybrid")
        # Ensure the generator is using our mock instance
        self.generator.router = self.mock_router_instance

        def test_generate_skill_routes_to_l3(self):
            """
            Scenario: Generating a skill.
            Expected: Routed to L3 tier via ModelRouter.
            """
            print("\n[TEST] Verifying Skill Generation Routing...")
            # Return a valid JSON block to satisfy the robust parser
            self.mock_router_instance.route.return_value = (
                '```json\n{"markdown": "Mocked Content", "code": "pass", "name": "Test"}\n```'
            )

            pattern = {"name": "TestPattern", "type": "code"}
            result = self.generator.generate_skill(pattern)

            self.mock_router_instance.route.assert_called_with(unittest.mock.ANY, layer="L3")
            self.assertIn("Mocked Content", result["markdown"])
            print("✅ Skill routed to L3 successfully.")

        def test_fallback_on_router_error(self):
            """
            Scenario: ModelRouter raises an error.
            Expected: Falls back to dict.
            """
            print("\n[TEST] Verifying Fallback on Router Error...")
            self.mock_router_instance.route.side_effect = Exception("API Down")

            pattern = {"name": "TestPattern"}
            result = self.generator.generate_skill(pattern)

            self.assertIn("Fallback content", result["markdown"])
            print("✅ Graceful fallback verified.")


if __name__ == "__main__":
    unittest.main()
