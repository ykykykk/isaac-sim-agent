# Isaac Sim Plugin

这是从 BMW 3D 工程的统一场景 Skill 中抽离出的独立 Codex Agent 产品。它把 Isaac Sim 与 USD 专属能力封装为 `isaac-sim` 插件，同时让具体场景层、prim、纹理和工程脚本留在各自项目中。

## 三层结构

| 层 | 位置 | 责任 |
| --- | --- | --- |
| 权威源码 | 本仓库 | 插件、Skill、Isaac/Usd 参考资料、验证和版本历史 |
| 项目接入 | 消费工程 | 项目 `AGENTS.md`、场景地图、入口层、prim/材质/纹理约定 |
| 派生安装态 | Codex 插件缓存 | 由本仓库 marketplace 安装，不直接编辑 |

源码根 `AGENTS.md` 只管插件维护，根 `scripts/` 与 `tests/` 是开发辅助，
不会作为消费项目的运行入口。可复用的运行脚本若以后需要增加，应放在可安装
Skill 内并从 `SKILL.md` 路由。项目专属的 taxonomy、prim 清单、灯光参数、
迁移映射及数据集配置由消费项目维护；场景私有脚本和资产私有脚本跟随各自所有者。

## 能力

- 连接并核对用户可见的 Isaac Sim 会话与当前 USD stage；
- 检查 layer、defaultPrim、payload/reference/sublayer、prim path 和组合错误；
- 修改并回读材质、纹理、灯光、变换和属性；
- 依据多视角、包围盒、材质和重复空间结构识别不透明 DCC 对象，并按消费项目的本地 taxonomy 契约添加标签、验证 Replicator/Ground Truth 消费边界；
- 在 Isaac Sim 宿主中运行 `omni.*`/`pxr` 自动化，并保持显式 seed；
- 用控制台、stage 回读、`usdchecker`、引用检查和视觉证据验证结果。

## 本地安装

运行依赖为 [Tim0320/IsaacSim-MCP](https://github.com/Tim0320/IsaacSim-MCP)，
Codex 注册名为 `isaac-sim-live`。MCP 服务独立安装，使用 stdio 与 Codex 通信，
再经本机 TCP `8766` 连接 Isaac 的 `isaac.sim.mcp_extension`。
安装与启动以该仓库的 Windows 指南为准；本插件的
`skills/manage-isaac-sim-scene/references/mcp-routing.md`（位于 `plugins/isaac-sim/`）维护任务调用规则。

在 PowerShell 7 中执行：

```powershell
codex plugin marketplace add 'F:\Resources\Projects\CodexPlugins\isaac-sim'
codex plugin add 'isaac-sim@isaac-sim-agent-local'
```

安装后新建 Codex 任务，用 Isaac Sim、USD stage、prim、payload、材质或灯光请求触发 `manage-isaac-sim-scene`。旧任务不能作为新安装发现的充分证明。

## 更新

1. 只修改本仓库源码。
2. 按用户检查策略，只做避免安装格式或引用错误的最小检查；单元测试和完整验收按需执行。
3. 若改动可安装包，使用系统 `plugin-creator` 更新 cachebuster 并重新安装
   `isaac-sim@isaac-sim-agent-local`；仅修改源码维护说明无需重装。
4. 新任务读取更新后的 Skill 元数据；源码/缓存比较与触发测试仅在明确要求时执行。

## Codex plugin source and installation

`AGENTS.md` governs this repository's maintenance. Runtime behavior is loaded from
`plugins/isaac-sim/skills/`, not from the source-root AGENTS.md in other projects.
Each consumer project stays independent.

```powershell
codex plugin marketplace add 'F:\Resources\Projects\CodexPlugins\isaac-sim'
codex plugin add 'isaac-sim@isaac-sim-agent-local'
```

After installation, start a new Codex task to pick up the installed Skill metadata.
Read only the Skill and references relevant to the task. Native applications and
MCP dependencies must be available separately; installing Skills does not prove a
live connection or grant additional permissions.
