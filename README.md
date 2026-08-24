# Isaac Sim Agent

这是从 BMW 3D 工程的统一场景 Skill 中抽离出的独立 Codex Agent 产品。它把 Isaac Sim 与 USD 专属能力封装为 `isaac-sim-agent` 插件，同时让具体场景层、prim、纹理和工程脚本留在各自项目中。

## 三层结构

| 层 | 位置 | 责任 |
| --- | --- | --- |
| 权威源码 | 本仓库 | 插件、Skill、Isaac/Usd 参考资料、验证和版本历史 |
| 项目接入 | 消费工程 | 项目 `AGENTS.md`、场景地图、入口层、prim/材质/纹理约定 |
| 派生安装态 | Codex 插件缓存 | 由本仓库 marketplace 安装，不直接编辑 |

## 能力

- 连接并核对用户可见的 Isaac Sim 会话与当前 USD stage；
- 检查 layer、defaultPrim、payload/reference/sublayer、prim path 和组合错误；
- 修改并回读材质、纹理、灯光、变换和属性；
- 依据多视角、包围盒、材质和重复空间结构识别不透明 DCC 对象，并按消费项目的本地 taxonomy 契约添加标签、验证 Replicator/Ground Truth 消费边界；
- 在 Isaac Sim 宿主中运行 `omni.*`/`pxr` 自动化，并保持显式 seed；
- 用控制台、stage 回读、`usdchecker`、引用检查和视觉证据验证结果。

## 本地安装

在 PowerShell 7 中执行：

```powershell
codex plugin marketplace add 'F:\Resources\Projects\Agents\isaac-sim-agent'
codex plugin add 'isaac-sim-agent@isaac-sim-agent-local'
```

安装后新建 Codex 任务，用 Isaac Sim、USD stage、prim、payload、材质或灯光请求触发 `manage-isaac-sim-scene`。旧任务不能作为新安装发现的充分证明。

## 更新

1. 只修改本仓库源码。
2. 运行 `python -X utf8 scripts/validate_agent.py` 与单元测试。
3. 使用系统 `plugin-creator` 更新插件 cachebuster。
4. 重新安装 `isaac-sim-agent@isaac-sim-agent-local`。
5. 比较源码与安装缓存，并在新任务验证触发。
