from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins" / "isaac-sim-agent"
SKILL = PLUGIN / "skills" / "manage-isaac-sim-scene"

REQUIRED = [
    ROOT / "AGENTS.md",
    ROOT / "README.md",
    ROOT / ".agents" / "plugins" / "marketplace.json",
    PLUGIN / ".codex-plugin" / "plugin.json",
    SKILL / "SKILL.md",
    SKILL / "agents" / "openai.yaml",
    SKILL / "references" / "mcp-routing.md",
    SKILL / "references" / "usd-stage-workflow.md",
    SKILL / "references" / "semantic-labeling.md",
    SKILL / "references" / "materials-and-lighting.md",
    SKILL / "references" / "scripting-and-validation.md",
]


def main() -> None:
    errors: list[str] = []
    for path in REQUIRED:
        if not path.is_file():
            errors.append(f"Missing required file: {path.relative_to(ROOT)}")

    manifest = json.loads((PLUGIN / ".codex-plugin" / "plugin.json").read_text(encoding="utf-8"))
    if manifest.get("name") != "isaac-sim-agent":
        errors.append("Plugin name must be isaac-sim-agent")
    if not re.fullmatch(r"\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?", manifest.get("version", "")):
        errors.append("Plugin version is not semver-like")

    marketplace = json.loads((ROOT / ".agents" / "plugins" / "marketplace.json").read_text(encoding="utf-8"))
    if marketplace.get("name") != "isaac-sim-agent-local":
        errors.append("Marketplace name must be isaac-sim-agent-local")
    entries = marketplace.get("plugins", [])
    if len(entries) != 1 or entries[0].get("source", {}).get("path") != "./plugins/isaac-sim-agent":
        errors.append("Marketplace must point to ./plugins/isaac-sim-agent")

    skill_text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    if not re.match(r"^---\nname: manage-isaac-sim-scene\ndescription: .+\n---\n", skill_text):
        errors.append("Skill frontmatter is malformed")
    for match in re.findall(r"references/[A-Za-z0-9_./-]+", skill_text):
        relative = match.rstrip(".,;:)`")
        if not (SKILL / relative).exists():
            errors.append(f"Broken Skill resource reference: {relative}")

    for path in ROOT.rglob("*"):
        if path.is_file() and ".git" not in path.parts:
            try:
                source = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            if "[" + "TODO:" in source:
                errors.append(f"Unresolved scaffold TODO: {path.relative_to(ROOT)}")

    if errors:
        raise SystemExit("\n".join(f"ERROR: {error}" for error in errors))
    print(f"PASS: isaac-sim-agent source validated ({len(REQUIRED)} required files)")


if __name__ == "__main__":
    main()
