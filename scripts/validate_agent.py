from __future__ import annotations

import json
import py_compile
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins" / "isaac-sim"
SKILLS_DIR = PLUGIN / "skills"
SKILL = SKILLS_DIR / "manage-isaac-sim-scene"

EXPECTED_SKILLS = [
    "author-granular-particle-piles",
    "bake-physx-particle-state",
    "chunk-physx-particles",
    "configure-gpu-particle-collisions",
    "manage-isaac-sim-scene",
    "tune-physx-particle-performance",
]

REQUIRED = [
    ROOT / "AGENTS.md",
    ROOT / "README.md",
    ROOT / ".agents" / "plugins" / "marketplace.json",
    PLUGIN / ".codex-plugin" / "plugin.json",
    PLUGIN / "plugin.json",
    PLUGIN / "mcp_config.example.json",
    SKILL / "SKILL.md",
    SKILL / "agents" / "openai.yaml",
    SKILL / "references" / "mcp-routing.md",
    SKILL / "references" / "usd-stage-workflow.md",
    SKILL / "references" / "semantic-labeling.md",
    SKILL / "references" / "materials-and-lighting.md",
    SKILL / "references" / "scripting-and-validation.md",
]

ALLOWED_ANTIGRAVITY_FIELDS = {
    "name",
    "displayName",
    "version",
    "description",
    "author",
    "homepage",
    "repository",
    "disabled",
    "logo",
    "suggestedPrompts",
}

PERSONAL_PATH_PAT = re.compile(r"([A-Za-z]:[/\\](?:Users|Resources|Projects|isaac-sim)|/Users/|/home/)", re.I)


def main() -> None:
    errors: list[str] = []
    for path in REQUIRED:
        if not path.is_file():
            errors.append(f"Missing required file: {path.relative_to(ROOT)}")

    manifest = json.loads((PLUGIN / ".codex-plugin" / "plugin.json").read_text(encoding="utf-8"))
    if manifest.get("name") != "isaac-sim":
        errors.append("Codex plugin name must be isaac-sim")
    if not re.fullmatch(r"\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?", manifest.get("version", "")):
        errors.append("Plugin version is not semver-like")

    agy_manifest_path = PLUGIN / "plugin.json"
    if agy_manifest_path.is_file():
        agy_manifest = json.loads(agy_manifest_path.read_text(encoding="utf-8"))
        if agy_manifest.get("name") != "isaac-sim":
            errors.append("Antigravity plugin.json name must be isaac-sim")
        extra_fields = set(agy_manifest.keys()) - ALLOWED_ANTIGRAVITY_FIELDS
        if extra_fields:
            errors.append(f"Unsupported Antigravity plugin.json fields: {sorted(extra_fields)}")
        prompts = agy_manifest.get("suggestedPrompts", [])
        if not isinstance(prompts, list) or not all(isinstance(x, str) and x.strip() for x in prompts):
            errors.append("Antigravity plugin.json suggestedPrompts must be a list of non-empty strings")

    mcp_example_path = PLUGIN / "mcp_config.example.json"
    if mcp_example_path.is_file():
        mcp_text = mcp_example_path.read_text(encoding="utf-8")
        mcp_cfg = json.loads(mcp_text)
        servers = mcp_cfg.get("mcpServers", {})
        if "isaac-sim-live" not in servers:
            errors.append("mcp_config.example.json must define mcpServers.isaac-sim-live")
        if PERSONAL_PATH_PAT.search(mcp_text):
            errors.append("mcp_config.example.json must not contain hardcoded local paths")

    marketplace = json.loads((ROOT / ".agents" / "plugins" / "marketplace.json").read_text(encoding="utf-8"))
    if marketplace.get("name") != "isaac-sim-agent-local":
        errors.append("Marketplace name must be isaac-sim-agent-local")
    entries = marketplace.get("plugins", [])
    if len(entries) != 1 or entries[0].get("source", {}).get("path") != "./plugins/isaac-sim":
        errors.append("Marketplace must point to ./plugins/isaac-sim")

    for skill_name in EXPECTED_SKILLS:
        sdir = SKILLS_DIR / skill_name
        skill_md = sdir / "SKILL.md"
        openai_yaml = sdir / "agents" / "openai.yaml"
        if not skill_md.is_file():
            errors.append(f"Missing SKILL.md for {skill_name}")
            continue
        if not openai_yaml.is_file():
            errors.append(f"Missing agents/openai.yaml for {skill_name}")
        raw = skill_md.read_bytes()
        if b"\r\n" in raw:
            errors.append(f"SKILL.md must use LF endings: {skill_name}")
        skill_text = raw.decode("utf-8")
        if not re.match(rf"^---\nname: {re.escape(skill_name)}\ndescription: .+\n---\n", skill_text):
            errors.append(f"Skill frontmatter is malformed: {skill_name}")
        for match in re.findall(r"(?:references|scripts|assets)/[A-Za-z0-9_./-]+", skill_text):
            relative = match.rstrip(".,;:)`\"'")
            if not (sdir / relative).exists():
                errors.append(f"Broken Skill resource reference in {skill_name}: {relative}")
        for link in re.findall(r"\[[^\]]+\]\(([^)]+)\)", skill_text):
            if link.startswith(("http://", "https://", "#")):
                continue
            target = (sdir / link.split("#")[0]).resolve()
            if not target.exists():
                errors.append(f"Broken markdown link in {skill_name}: {link}")

    for py_path in sorted(PLUGIN.rglob("*.py")):
        if "__pycache__" in py_path.parts:
            continue
        try:
            py_compile.compile(str(py_path), doraise=True)
        except py_compile.PyCompileError as exc:
            errors.append(f"Python syntax error in {py_path.relative_to(ROOT)}: {exc}")

    for path in ROOT.rglob("*"):
        if path.is_file() and ".git" not in path.parts and "__pycache__" not in path.parts:
            try:
                source = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            if "[" + "TODO:" in source:
                errors.append(f"Unresolved scaffold TODO: {path.relative_to(ROOT)}")

    if errors:
        raise SystemExit("\n".join(f"ERROR: {error}" for error in errors))
    print(f"PASS: isaac-sim source validated ({len(REQUIRED)} required files, {len(EXPECTED_SKILLS)} skills)")


if __name__ == "__main__":
    main()
