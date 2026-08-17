# Isaac Sim MCP routing

## Live sequence

1. Start with `mcp__isaacsim_mcp__check_isaac_connection` and confirm the connected application is the user's visible Isaac Sim session.
2. Use `execute_isaac_code` for narrow `omni.usd` and `pxr` inspection or edits that must run inside Isaac Sim.
3. Before mutation, return the current stage root-layer identifier, edit target, default prim, target prim paths, existing attributes, transforms, composition arcs, and material bindings needed by the task.
4. Make the smallest idempotent edit and keep project paths or values in explicit inputs.
5. Query the same stage state again and call `get_isaac_console_errors_warnings`.
6. Capture a viewport image or render when geometry, materials, lighting, or appearance changed.
7. Save only after read-back matches the requested result and no new relevant console errors remain.

## Fallback

Use Isaac Sim's supported command-line or standalone Python environment only when the live host is unavailable, the MCP connection cannot be restored, the operation is intentionally batch-oriented, or MCP lacks the capability. Never run `omni.*` project scripts in stock Python. Record the failed connection/capability check, fallback environment, and remaining live or visual validation gap.

