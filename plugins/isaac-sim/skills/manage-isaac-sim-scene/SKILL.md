---
name: manage-isaac-sim-scene
description: Inspect and edit Isaac Sim stages, USD composition, physics, materials, semantics and live runtime state.
---

# Isaac Sim

Default to Isaac Sim **6.2** for new work, launcher selection, examples, and API
documentation unless the user explicitly selects another version. Verify the live
version through `get_capabilities` before edits; do not infer it from adapter
generation, directory names, or earlier sessions. Report a mismatch and prefer the
user's 6.2 session. Preserve historical version evidence and compatibility code.

Use `isaac-sim-live` for the connected stage and `isaac-sim-docs` for version-specific
NVIDIA APIs when needed. Identify the intended root layer and edit target. Choose
semantic tools or host Python according to the operation.

Preserve composition, units, up axis, transforms, variants, bindings and instancing
unless the task changes them. Prefer narrow overrides to rewriting composed assets.
Resolve prim paths against the current stage. Keep asset paths relative to their
authoring layer and distinguish live state from saved layers.

Use text `.usda` for new human-maintained composition/configuration and binary `.usdc`
for large geometry. Preserve existing external entry contracts. Never text-patch
binary USD. Choose static, live and visual checks according to the result required.

Optional references for specific work (procedural checklists are adaptable):
- [MCP routing](references/mcp-routing.md)
- [USD stage/composition](references/usd-stage-workflow.md)
- [Semantic labels](references/semantic-labeling.md)
- [Materials and lighting](references/materials-and-lighting.md)
- [Host scripting](references/scripting-and-validation.md)
