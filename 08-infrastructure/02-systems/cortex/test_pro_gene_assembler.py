import unittest
from pathlib import Path

from pro_gene_assembler import ProGeneAssembler


# Mock Memory
class MockMemory:
    def execute_read(self, query, params=()):
        if "gene_fragments" in query:
            return [{"fragment_key": "test_key", "content": "test_content"}]
        if "role_residuals" in query:
            return [{"trait": json.dumps({"traits": ["TestTrait"]})}]
        return []
    def execute_write(self, query, params=()):
        pass

import json  # noqa: E402


class TestProGeneAssembler(unittest.TestCase):
    def setUp(self):
        self.memory = MockMemory()
        self.root_dir = Path(".")
        self.assembler = ProGeneAssembler(self.memory, self.root_dir)

    def test_assemble_prompt_basic(self):
        prompt = self.assembler.assemble_prompt("@TestRole", ["skill_coding"])
        self.assertIn("Pro-GENE ID: @TestRole", prompt)
        self.assertIn("<TEST_KEY>: test_content", prompt)
        self.assertIn("INHERITED_TRAITS", prompt)

if __name__ == "__main__":
    unittest.main()
