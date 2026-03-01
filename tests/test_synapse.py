import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parent.parent / "10-support/01-scripts/synapse_tool.py"


def load_synapse_module():
    if not MODULE_PATH.exists():
        raise FileNotFoundError(f"synapse_tool.py not found: {MODULE_PATH}")

    spec = importlib.util.spec_from_file_location("synapse_tool", str(MODULE_PATH))
    if spec is None or spec.loader is None:
        raise RuntimeError("failed to create module spec for synapse_tool.py")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class TestSynapseTool(unittest.TestCase):
    def setUp(self):
        self.module = load_synapse_module()
        self.tempdir = tempfile.TemporaryDirectory()
        self.root = Path(self.tempdir.name)
        self.manager = self.module.SynapseManager(root_dir=self.root)

    def tearDown(self):
        self.tempdir.cleanup()

    def write_text(self, rel_path: str, content: str) -> Path:
        target = self.root / rel_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return target

    def read_text(self, rel_path: str) -> str:
        return (self.root / rel_path).read_text(encoding="utf-8")

    def _replace_snapshot_body(self, rel_path: str, new_body: str) -> None:
        snapshot_path = self.root / rel_path
        content = snapshot_path.read_text(encoding="utf-8")
        parts = content.split("---", 2)
        self.assertGreaterEqual(len(parts), 3, "snapshot should contain frontmatter")
        updated = f"---{parts[1]}---\n{new_body}"
        snapshot_path.write_text(updated, encoding="utf-8")

    def test_bind_creates_synapse_metadata_and_index(self):
        self.write_text("source.md", "# Source\nvalue=1\n")

        result = self.manager.bind("source.md", "snapshots/source.snapshot.md", mode="Strict")
        self.assertEqual(result["mode"], "Strict")

        snapshot_content = self.read_text("snapshots/source.snapshot.md")
        self.assertIn("Synapse:", snapshot_content)
        self.assertIn('mode: "Strict"', snapshot_content)
        self.assertIn("hash:", snapshot_content)
        self.assertTrue(snapshot_content.endswith("# Source\nvalue=1\n"))

        check_result = self.manager.check("snapshots/source.snapshot.md")
        self.assertEqual(check_result["state"], "SYNCED")
        self.assertEqual(len(check_result["source_hash"]), 64)

        index_path = self.root / ".synapse/index.json"
        self.assertTrue(index_path.exists())

        index = json.loads(index_path.read_text(encoding="utf-8"))
        self.assertIn("bindings", index)
        self.assertIn("snapshots/source.snapshot.md", index["bindings"])

    def test_pull_syncs_source_to_snapshot(self):
        self.write_text("source.md", "line-1\n")
        self.manager.bind("source.md", "snapshot.md", mode="Loose")

        self.write_text("source.md", "line-1\nline-2\n")

        precheck = self.manager.check("snapshot.md")
        self.assertEqual(precheck["state"], "DRIFT")
        self.assertTrue(precheck["changed_source"])

        pull_result = self.manager.pull("snapshot.md")
        self.assertEqual(pull_result["state"], "SYNCED")

        snapshot_content = self.read_text("snapshot.md")
        self.assertTrue(snapshot_content.endswith("line-1\nline-2\n"))

        postcheck = self.manager.check("snapshot.md")
        self.assertEqual(postcheck["state"], "SYNCED")

    def test_push_requires_twoway_mode(self):
        self.write_text("source.md", "baseline\n")
        self.manager.bind("source.md", "snapshot.md", mode="Strict")
        self._replace_snapshot_body("snapshot.md", "edited\n")

        with self.assertRaises(self.module.SynapseError):
            self.manager.push("snapshot.md")

    def test_push_updates_source_in_twoway_mode(self):
        self.write_text("source.md", "v1\n")
        self.manager.bind("source.md", "snapshot.md", mode="TwoWay")
        self._replace_snapshot_body("snapshot.md", "v2-from-snapshot\n")

        push_result = self.manager.push("snapshot.md")
        self.assertEqual(push_result["state"], "SYNCED")

        source_content = self.read_text("source.md")
        self.assertEqual(source_content, "v2-from-snapshot\n")

        check_result = self.manager.check("snapshot.md")
        self.assertEqual(check_result["state"], "SYNCED")

    def test_conflict_is_fail_closed_for_pull_and_push(self):
        self.write_text("source.md", "base\n")
        self.manager.bind("source.md", "snapshot.md", mode="TwoWay")

        self.write_text("source.md", "source-edit\n")
        self._replace_snapshot_body("snapshot.md", "snapshot-edit\n")

        check_result = self.manager.check("snapshot.md")
        self.assertEqual(check_result["state"], "CONFLICT")
        self.assertTrue(check_result["changed_source"])
        self.assertTrue(check_result["changed_snapshot"])

        with self.assertRaises(self.module.SynapseError):
            self.manager.pull("snapshot.md")

        with self.assertRaises(self.module.SynapseError):
            self.manager.push("snapshot.md")

    def test_status_lists_all_bindings(self):
        self.write_text("a/source.md", "A\n")
        self.write_text("b/source.md", "B\n")

        self.manager.bind("a/source.md", "a/snapshot.md", mode="Strict")
        self.manager.bind("b/source.md", "b/snapshot.md", mode="Loose")

        self.write_text("b/source.md", "B-changed\n")

        status = self.manager.status()
        self.assertEqual(len(status), 2)

        by_snapshot = {entry["snapshot"]: entry for entry in status}
        self.assertEqual(by_snapshot["a/snapshot.md"]["state"], "SYNCED")
        self.assertEqual(by_snapshot["b/snapshot.md"]["state"], "DRIFT")

    def test_pull_requires_valid_synapse_block(self):
        self.write_text("plain.md", "no frontmatter\n")
        with self.assertRaises(self.module.SynapseError):
            self.manager.pull("plain.md")

    def test_bind_supports_absolute_and_root_relative_paths(self):
        source_path = self.write_text("abs/source.md", "ABS\n")
        absolute_source = str(source_path.resolve())

        self.manager.bind(absolute_source, "abs/snapshot.md", mode="Strict")
        result = self.manager.check("abs/snapshot.md")
        self.assertEqual(result["state"], "SYNCED")


if __name__ == "__main__":
    unittest.main()
