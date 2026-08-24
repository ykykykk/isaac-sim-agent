---
name: manage-isaac-sim-scene
description: Inspect, edit, and validate live Isaac Sim USD stages with an MCP-first workflow. Use for Isaac Sim scenes, USD/USDA/USDC layers, stage and prim inspection, defaultPrim, payload/reference/sublayer composition, semantic labels and taxonomies, transforms, materials, textures, normal maps, lights, rendering, omni.usd or pxr automation, deterministic randomization, broken asset paths, and Isaac Sim runtime troubleshooting; do not use for Houdini, Blender, or generic USD text work that does not involve an Isaac Sim stage.
---

# Manage Isaac Sim scenes

Treat the connected user-visible Isaac Sim stage and its composed prims as authoritative. Keep source layers portable, prefer narrow overrides, and distinguish live execution, stage read-back, USD validation, visual proof, and saved persistence.

## Execute the live workflow

1. Read the consuming project's `AGENTS.md` and any project map it names. Use project-defined entry layers, prim roots, units, axes, and save policy; do not infer them from filenames.
2. Read `references/mcp-routing.md`, check the Isaac Sim MCP connection, and confirm the connected application and current root layer are the user's intended visible session.
3. Record the target layer's path, format, size, timestamp, layer dependencies, edit target, nearby variants, and requested deliverable before mutation.
4. Inspect the stage root/session layers, layer stack, `defaultPrim`, target prims, composition arcs, transforms, material bindings, attributes, and current console errors.
5. Make the smallest change through the live stage. Prefer an override or sublayer over rewriting a large composed asset, and use host code only when a narrower semantic operation is unavailable.
6. Query the same prims, attributes, bindings, composition, and console state again. Capture a viewport or render when appearance changed.
7. Run available USD and reference checks, save only the verified intended layer or derived stage, and report every validation level not performed.

Use direct text editing only for confirmed text sources such as `.usda`, Python, Markdown, JSON, or TOML. Treat `.usd` as binary until its header proves otherwise, and never patch `.usdc` bytes.

## Route detailed work

- For layer stacks, `defaultPrim`, payload/reference/sublayer diagnosis, prim targets, edit targets, overrides, relative paths, and composition validation, read `references/usd-stage-workflow.md`.
- For visual taxonomy derivation, opaque DCC names, semantic roots, taxonomy ownership, component versus object labels, batch authoring, Replicator query checks, and Ground Truth proof boundaries, read `references/semantic-labeling.md`.
- For material bindings, OmniPBR/MDL/MaterialX/USD Preview distinctions, texture resolution, normal-map orientation, and live lights, read `references/materials-and-lighting.md`.
- For `omni.*`/`pxr` host scripts, explicit seeds, idempotence, safe saving, and evidence levels, read `references/scripting-and-validation.md`.

## Preserve scene invariants

- Preserve units, up axis, time codes, frame rate, prim paths, transforms, variants, material bindings, instance relationships, and layer strength unless the task explicitly changes them.
- Resolve every hard-coded prim path against the current stage before mutation.
- Keep references and texture paths relative to the layer that authors them.
- Do not silently flatten composition, replace an unavailable renderer or shader, break instancing, or retarget a payload to a merely convenient prim.
- Give all randomization an explicit seed and return or record realized parameters.

## Validate and report

Read changed live state back and inspect `get_isaac_console_errors_warnings`. When tooling is available, run `usdchecker` and verify every referenced asset exists relative to its authoring layer. For visual changes, confirm the intended camera, scale, axes, geometry, materials, textures, and lighting in a viewport image or render. If the host is unavailable, separate static checks from unperformed live, visual, and persistence validation.

Report the selected source and edit target, MCP connection and stage identity, changed layers/prims/attributes/files, composition and console evidence, USD checks, visual proof, saved result, and any remaining user action. A successful script call, existing layer, or authored prim is not proof that the composed and rendered result is correct.
