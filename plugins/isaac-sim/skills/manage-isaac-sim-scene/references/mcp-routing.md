# Isaac Sim MCP routing

## Dependency and authority

For Isaac Sim extension, API, code-example, instruction, or setting discovery, use
NVIDIA's official [Isaac Sim MCP](https://github.com/NVIDIA-Omniverse/kit-usd-agents/tree/main/source/mcp/isaacsim_mcp),
registered as `isaac-sim-docs`. Default to Isaac Sim `6.2` for new work (resolve
the local installation root from your environment or client configuration). Set `MCP_ISAACSIM_VERSION` to
`6.2` by default, or to another version explicitly selected by the user. Verify the
connected runtime with `get_capabilities`; older runtime results must not be
represented as 6.2 validation. Prefer its five documentation tools before
repository search or general web search:

- `get_isaac_sim_instructions`
- `search_isaac_sim_extensions`
- `get_isaac_sim_extension_details`
- `search_isaac_sim_code_examples`
- `search_isaac_sim_settings`

This route is documentation-only and does not prove or modify live stage state.

Use [ykykykk/IsaacSim-MCP](https://github.com/ykykykk/IsaacSim-MCP) (based on
[Tim0320/IsaacSim-MCP](https://github.com/Tim0320/IsaacSim-MCP)),
registered in the client as `isaac-sim-live`. The external Python MCP server uses stdio;
the Isaac extension `isaac.sim.mcp_extension` receives local TCP commands on default port `8766` (overridable via `ISAAC_MCP_PORT`).
Resolve installation paths from the current client's configuration.

Upstream maintains installation, launcher settings, schemas and capabilities:

- [Windows installation](https://github.com/Tim0320/IsaacSim-MCP/blob/main/docs/getting-started/INSTALLATION_WINDOWS.md)
- [Tool inventory](https://github.com/Tim0320/IsaacSim-MCP/blob/main/docs/reference/TOOL_INVENTORY.md)
- [Tool profiles](https://github.com/Tim0320/IsaacSim-MCP/blob/main/docs/reference/TOOL_PROFILES.md)
- [Response schema](https://github.com/Tim0320/IsaacSim-MCP/blob/main/docs/reference/RESPONSE_SCHEMA.md)

The client configuration selects the tool profile. On this machine, `isaac-sim-live`
defaults to the `thin` profile (21 curated tools across `core,scene,physics,mpm`)
with `ISAAC_MCP_TOOL_PROFILE=thin` (set `consolidated`, `legacy`, or `full` to
restore broader tool surfaces). Discover actual tool names/schema from the live
server instead of assuming counts or constructing names from memory.

### Active `thin` surface (21 tools)

- **Capabilities & diagnostics**: `get_capabilities`, `get_runtime_status`,
  `get_scene_info`, `query_prim`, `get_isaac_logs`, `get_simulation_state`,
  `get_physics_state`
- **Timeline, stage & transactions**: `control_timeline`, `step_simulation`,
  `open_stage`, `save_stage_as`, `undo_stage_transaction`
- **Batch, scripting, jobs & artifacts**: `apply_stage_batch`, `execute_script`,
  `reload_script`, `start_job`, `job_control`, `read_artifact`
- **MPM domain**: `get_mpm_status`, `update_mpm_config`, `request_mpm_rebuild`

## Task workflow

1. For version-specific implementation questions, query `isaac-sim-docs` first and
   keep results scoped to the installed Isaac Sim version.
2. For live work, call `get_capabilities`, then `get_scene_info`. Confirm the runtime version,
   backend and intended current stage before editing. Tool registration alone does
   not prove a live connection or support for a particular operation.
3. Inspect prims and hierarchy via `query_prim`. Use `apply_stage_batch` for atomic
   `sublayer`, `composition_arc`, `variant`, `semantic`, and `attribute` edits
   (each operation dict is keyed by `"operation"`, e.g. `"set_semantics"` or
   `"set_attribute"`, and `preview=true` by default returns a `plan_id` to
   validate before applying). Read the actual schema for required arguments.
4. Use `execute_script` (and `reload_script` for reusable controllers) when `thin`
   named tools or `apply_stage_batch` do not cover the authorized operation (e.g.
   creating lights/materials/action graphs/sensors/physics joints via `pxr` /
   `omni.*`). It accepts `code`, optional `cwd`, `timeout_s`, `max_output_bytes` and
   `allow_background`. Respect extension script policy (check `get_capabilities` in
   `thin` profile, or `get_script_policy` in `consolidated`/`full` profiles); keep
   background scheduling disabled by default. If dedicated tools are explicitly
   needed, switch `ISAAC_MCP_TOOL_PROFILE` to `consolidated` or `full`.
5. Preserve the user's edit target, save policy, prim paths and project inputs.
   Inspect structured success/error and job state; an accepted job is not completion.
   A connection loss during a write is an uncertain outcome: inspect current state
   before any retry rather than blindly repeating the mutation.
6. In default checking mode, stop after the requested operation and the smallest
   check necessary to prevent an obvious failure or data loss. Broad read-back,
   log audits, screenshots, renders and reopening require the user's checking request.
7. For requested verification, query affected state and use `get_isaac_logs`
   (`clear=false`, bounded `count`, `filter_command_id` when available).
   `since_last_play` scopes by timeline Play, not by the previous script invocation.
   Use `capture_camera_output` when `ISAAC_MCP_TOOL_PROFILE` is `consolidated` or `full`
   (or an authorized host script in `thin` profile) for requested camera evidence, with
   `return_mode="image"` when supported by the active schema.
   Save only as authorized; `save_stage_as` is the named derived-stage route.

## Connection and recovery

When live calls fail, use `get_runtime_status` to inspect MCP-side runtime state.
Check the configured executable and extension listener. The upstream Windows launcher
`scripts/run_isaac_sim.ps1 -IsaacSimRoot <installed-root>` loads the extension;
its supervised variant provides bounded crash recovery when that mode is desired.
Starting/restarting a host must preserve existing user sessions and unsaved work.

After client configuration changes, restart MCP discovery or open a new Codex task.
If runtime remains unavailable, report that separately from successful MCP startup.
Use the supported Isaac CLI for an authorized batch/fallback operation where suitable;
never treat stock Python or documentation search as a live stage connection.
