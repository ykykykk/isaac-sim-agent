# Isaac Sim Plugin

这是从统一 3D 场景 Skill 中抽离出的独立 Agent 插件，兼容 **Antigravity** 与 **Codex**。它把 Isaac Sim、USD 与 GPU PhysX 粒子专属能力封装为 `isaac-sim` 插件，同时让具体场景层、prim、纹理和工程脚本留在各自项目中。

## 三层结构

| 层 | 位置 | 责任 |
| --- | --- | --- |
| 权威源码 | 本仓库 | 插件、Skill、Isaac/USD 参考资料、验证和版本历史 |
| 项目接入 | 消费工程 | 项目 `AGENTS.md`、场景地图、入口层、prim/材质/纹理约定 |
| 派生安装态 | Antigravity 插件目录 / Codex 插件缓存 | 由本仓库安装或复制，不直接编辑 |

源码根 `AGENTS.md` 只管插件维护，根 `scripts/` 与 `tests/` 是开发辅助，
不会作为消费项目的运行入口。可复用的运行脚本放在可安装 Skill 内并从 `SKILL.md`
路由。项目专属的 taxonomy、prim 清单、灯光参数、迁移映射及数据集配置由消费项目维护；
场景私有脚本和资产私有脚本跟随各自所有者。

## 内置 Skills（共 6 个）

- `manage-isaac-sim-scene`：连接并核对 Isaac Sim 会话与 USD stage，维护 layer、defaultPrim、payload/reference/sublayer、语义标签、材质、纹理、灯光、`omni.*`/`pxr` 自动化及状态验证；
- `author-granular-particle-piles`：生成或重塑 GPU PhysX 颗粒料堆（体积、粒径、交错堆叠与可视化 Points）；
- `configure-gpu-particle-collisions`：排查并配置 GPU PhysX 颗粒与地面、料斗、挖斗、车轮等碰撞体的接触；
- `tune-physx-particle-performance`：分离摩擦、粘附、物理精度与帧率，调优颗粒堆性能与小石块行为；
- `chunk-physx-particles`：按空间分块拆分 PhysX Points 颗粒堆，配置静态代理、活跃粒子预算或接触/预热激活；
- `bake-physx-particle-state`：抓取当前可见 PhysX 颗粒状态并烘焙为下一次零速度初始状态。

## Antigravity 安装

配套实时 MCP 服务：[ykykykk/IsaacSim-MCP](https://github.com/ykykykk/IsaacSim-MCP)（基于 [Tim0320/IsaacSim-MCP](https://github.com/Tim0320/IsaacSim-MCP)，默认 `thin` profile，21 个精简工具；默认目标版本为 Isaac Sim `6.2`，安装路径由环境变量或客户端配置中的 `<ISAAC_SIM_ROOT>` 解析）。

1. 将本仓库 `plugins/isaac-sim/` 复制到 `~/.gemini/config/plugins/isaac-sim/`：
   ```powershell
   Copy-Item -Recurse '<REPO_DIR>\plugins\isaac-sim' "$env:USERPROFILE\.gemini\config\plugins\isaac-sim"
   ```
2. 将 `mcp_config.example.json` 复制为 `~/.gemini/config/plugins/isaac-sim/mcp_config.json`，并将 `<PATH_TO_ISAACSIM_MCP_REPO>`、`<USER_HOME>`、`<LOCAL_APPDATA>` 替换为本机路径。
3. 下次对话起自动加载 6 个 Isaac Sim Skills 与 `isaac-sim-live` MCP。

## Codex 本地安装

新任务默认使用 **Isaac Sim 6.2**（本地路径由 `<ISAAC_SIM_ROOT>` 或客户端配置提供），除非用户明确指定其他版本；实时连接的版本必须通过 MCP 核对，历史版本与历史验证记录不因默认版本更新而改写。

官方 Extension / API / Example / Settings 检索使用
[NVIDIA Isaac Sim MCP](https://github.com/NVIDIA-Omniverse/kit-usd-agents/tree/main/source/mcp/isaacsim_mcp)，
注册名为 `isaac-sim-docs`。实时场景操作使用
[ykykykk/IsaacSim-MCP](https://github.com/ykykykk/IsaacSim-MCP)（基于 [Tim0320/IsaacSim-MCP](https://github.com/Tim0320/IsaacSim-MCP)），注册名为
`isaac-sim-live`；它以 stdio 与客户端通信，再经本机默认 TCP 端口 `8766`（可通过 `ISAAC_MCP_PORT` 覆盖）连接 Isaac 的
`isaac.sim.mcp_extension`。
安装与启动以该仓库的 Windows 指南为准；本插件的
`skills/manage-isaac-sim-scene/references/mcp-routing.md`（位于 `plugins/isaac-sim/`）维护任务调用规则。

在 PowerShell 7 中执行：

```powershell
codex plugin marketplace add '<REPO_DIR>'
codex plugin add 'isaac-sim@isaac-sim-agent-local'
```

安装后新建 Codex 任务，用 Isaac Sim、USD stage、prim、payload、材质、灯光或 GPU 颗粒请求触发对应 Skill。旧任务不能作为新安装发现的充分证明。

## 更新

1. 只修改本仓库源码。
2. 按用户检查策略，只做避免安装格式或引用错误的最小检查；单元测试和完整验收按需执行。
3. 若改动可安装包，使用系统 `plugin-creator` 更新 cachebuster 并重新安装
   `isaac-sim@isaac-sim-agent-local`（或同步到 `~/.gemini/config/plugins/isaac-sim/`）；仅修改源码维护说明无需重装。
4. 新任务读取更新后的 Skill 元数据；源码/缓存比较与触发测试仅在明确要求时执行。

## Dual-host plugin source and installation

`AGENTS.md` governs this repository's maintenance. Runtime behavior is loaded from
`plugins/isaac-sim/skills/`, not from the source-root AGENTS.md in other projects.
Each consumer project stays independent.

- **Antigravity**: Copy `plugins/isaac-sim/` to `~/.gemini/config/plugins/isaac-sim/` and create `mcp_config.json` from `mcp_config.example.json` pointing to [ykykykk/IsaacSim-MCP](https://github.com/ykykykk/IsaacSim-MCP) (`thin` profile, 21 tools).
- **Codex**:
  ```powershell
  codex plugin marketplace add '<REPO_DIR>'
  codex plugin add 'isaac-sim@isaac-sim-agent-local'
  ```

After installation, start a new task to pick up the installed Skill metadata.
Read only the Skill and references relevant to the task. Native applications and
MCP dependencies must be available separately; installing Skills does not prove a
live connection or grant additional permissions.
