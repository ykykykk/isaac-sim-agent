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
        self.assertTrue((skill / "references/materials-and-lighting.md").is_file())


if __name__ == "__main__":
    unittest.main()

