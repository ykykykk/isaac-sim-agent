# Isaac Sim MCP routing

## Dependency and authority

Use [Tim0320/IsaacSim-MCP](https://github.com/Tim0320/IsaacSim-MCP),
registered in the client as `isaac-sim-live`. The external Python MCP server uses stdio;
the Isaac extension `isaac.sim.mcp_extension` receives local TCP commands on port 8766.
Resolve installation paths from the current client's configuration.

Upstream maintains installation, launcher settings, schemas and capabilities:

- [Windows installation](https://github.com/Tim0320/IsaacSim-MCP/blob/main/docs/getting-started/INSTALLATION_WINDOWS.md)
- [Tool inventory](https://github.com/Tim0320/IsaacSim-MCP/blob/main/docs/reference/TOOL_INVENTORY.md)
- [Tool profiles](https://github.com/Tim0320/IsaacSim-MCP/blob/main/docs/reference/TOOL_PROFILES.md)
- [Response schema](https://github.com/Tim0320/IsaacSim-MCP/blob/main/docs/reference/RESPONSE_SCHEMA.md)

The client configuration selects the tool profile. This integration uses upstream's
`legacy` profile; discover actual tool names/schema instead of assuming the count
or constructing a namespace from memory. If the profile changes, refresh client
tool discovery and follow the upstream mapping.

## Task workflow

1. Call `get_capabilities`, then `get_scene_info`. Confirm the runtime version,
   backend and intended current stage before editing. Tool registration alone does
   not prove a live connection or support for a particular operation.
2. Use narrow named tools: `list_prims` / `get_prim_info`,
   `get_stage_composition`, `get_typed_attribute` / `set_typed_attribute`,
   `get_semantic_labels` / `set_semantic_labels`, material and lighting tools.
   Read the actual schema for required arguments.
3. Use `execute_script` only when named tools do not cover the authorized operation.
   It accepts `code`, optional `cwd`, `timeout_s`, `max_output_bytes` and
   `allow_background`. Respect `get_script_policy`; keep background scheduling
   disabled by default and run `omni.*` / `pxr` code inside Isaac.
4. Preserve the user's edit target, save policy, prim paths and project inputs.
   Inspect structured success/error and job state; an accepted job is not completion.
   A connection loss during a write is an uncertain outcome: inspect current state
   before any retry rather than blindly repeating the mutation.
5. In default checking mode, stop after the requested operation and the smallest
   check necessary to prevent an obvious failure or data loss. Broad read-back,
   log audits, screenshots, renders and reopening require the user's checking request.
6. For requested verification, query affected state and use `get_isaac_logs`
   (`clear=false`, bounded `count`, `filter_command_id` when available).
   `since_last_play` scopes by timeline Play, not by the previous script invocation.
   Use `capture_camera_output` for requested camera evidence, with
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
