import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class SourceLayoutTests(unittest.TestCase):
    def test_marketplace_and_plugin_names_match(self) -> None:
        marketplace = json.loads((ROOT / ".agents/plugins/marketplace.json").read_text(encoding="utf-8"))
        plugin = json.loads((ROOT / "plugins/isaac-sim-agent/.codex-plugin/plugin.json").read_text(encoding="utf-8"))
        self.assertEqual("isaac-sim-agent-local", marketplace["name"])
        self.assertEqual("isaac-sim-agent", plugin["name"])
        self.assertEqual("./plugins/isaac-sim-agent", marketplace["plugins"][0]["source"]["path"])

    def test_skill_has_routed_references(self) -> None:
        skill = ROOT / "plugins/isaac-sim-agent/skills/manage-isaac-sim-scene"
        self.assertTrue((skill / "SKILL.md").is_file())
        self.assertTrue((skill / "references/mcp-routing.md").is_file())
        self.assertTrue((skill / "references/usd-stage-workflow.md").is_file())
        self.assertTrue((skill / "references/semantic-labeling.md").is_file())
        self.assertTrue((skill / "references/materials-and-lighting.md").is_file())

    def test_semantic_labeling_reference_preserves_project_boundary(self) -> None:
        path = ROOT / "plugins/isaac-sim-agent/skills/manage-isaac-sim-scene/references/semantic-labeling.md"
        text = path.read_text(encoding="utf-8")
        self.assertIn("project-local taxonomy contract", text)
        self.assertIn("wrapper", text)
        self.assertIn("Replicator", text)
        self.assertIn("Ground Truth", text)
        self.assertIn("opaque DCC names", text)
        self.assertIn("world-space bounds", text)
        self.assertIn("wait_for_result()", text)
        self.assertIn("stronger layer", text)
        self.assertIn("/Replicator/SDGPipeline", text)
        self.assertIn("created only by the current verification", text)
        self.assertIn("pre-existing or user-owned Replicator graph", text)
        self.assertIn("source-asset hash", text)
        self.assertIn("asks to keep the current runtime state", text)


if __name__ == "__main__":
    unittest.main()
