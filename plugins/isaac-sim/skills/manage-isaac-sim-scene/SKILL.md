---
name: manage-isaac-sim-scene
description: Inspect, edit, and validate live Isaac Sim USD stages with an MCP-first workflow. Use for Isaac Sim scenes, USD/USDA/USDC layers, stage and prim inspection, defaultPrim, payload/reference/sublayer composition, semantic labels and taxonomies, transforms, materials, textures, normal maps, lights, rendering, omni.usd or pxr automation, deterministic randomization, broken asset paths, and Isaac Sim runtime troubleshooting; do not use for Houdini, Blender, or generic USD text work that does not involve an Isaac Sim stage.
---

# Manage Isaac Sim scenes

Treat the connected user-visible Isaac Sim stage and its composed prims as authoritative. Keep source layers portable, prefer narrow overrides, and distinguish live execution, stage read-back, USD validation, visual proof, and saved persistence.

Use the external **Tim0320/IsaacSim-MCP** server, registered as `isaac-sim-live`.
Read `references/mcp-routing.md` for its tools, discovery and upstream manuals.

## Checking mode

By default, inspect only enough live state to identify and edit the correct target. After the change,
stop without broad prim read-back, console review, `usdchecker`, reference traversal, screenshots,
renders, reopening, or visual acceptance. Perform only the smallest format, target, relationship,
save, or error-directed check needed to catch an obvious failure or avoid destructive, data-loss,
serious configuration, or security risk. When the user explicitly asks to inspect, check, validate,
test, audit, confirm, or recheck, perform comprehensive task-appropriate live, USD, persistence, and
visual checking instead.

## Execute the live workflow

1. Read the consuming project's `AGENTS.md` and any project map it names. Use project-defined entry layers, prim roots, units, axes, and save policy; do not infer them from filenames.
2. Read `references/mcp-routing.md`, check the Isaac Sim MCP connection, and confirm the connected application and current root layer are the user's intended visible session.
3. Record only the target layer identity, edit target, and requested deliverable needed to avoid editing the wrong stage or layer.
4. Inspect only the target prims, attributes, relationships, and composition state required for the requested change.
5. Make the smallest change through the live stage. Prefer an override or sublayer over rewriting a large composed asset, and use host code only when a narrower semantic operation is unavailable.
6. In default mode, stop after the mutation succeeds; perform at most the smallest applicable key-object, relationship, save, or error-directed check.
7. In explicit checking mode, query relevant changed state, console output, composition, references, USD validity, persistence, and visual result as required by the request.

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

The checks in this section run only after an explicit user checking request. Read relevant changed live state back and inspect `get_isaac_logs` with `clear=false`, using command IDs when available. When applicable, run `usdchecker` and verify referenced assets relative to their authoring layers. For visual changes, confirm the requested camera, scale, axes, geometry, materials, textures, and lighting in a viewport image or render. If the host is unavailable, separate static checks from unperformed live, visual, and persistence validation.

Report the selected source and edit target, changed layers/prims/attributes/files, saved result, checks actually performed, and any remaining user action. Never claim unperformed live, USD, persistence, or visual checking passed.

## Execution environment

Use PowerShell 7+ and UTF-8 for Windows helper scripts. Follow the current user filesystem policy for destructive changes. Project entry layers, prim paths, texture layouts, units, coordinates and save policy must come from the current project/stage, never from example values.
