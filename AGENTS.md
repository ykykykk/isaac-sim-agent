# Isaac Sim Agent 源码规则

## 源码边界

- 本仓库是 `isaac-sim-agent` 的唯一权威可编辑源码；Codex 安装缓存和工程内接入文件均为派生状态。
- 工程 USD、纹理、仿真数据、渲染、脚本实例和项目事实不属于本仓库；由消费工程独立维护。
- 修改顺序固定为：修改源码、验证、更新 cachebuster、重装、比对安装副本、在新任务验证发现与触发。
- 不直接编辑 `C:\Users\22287\.codex\plugins\cache\` 下的安装缓存。

## 执行与恢复

- Windows 命令使用 PowerShell 7+ (`pwsh.exe`)，不得使用 `powershell.exe`。
- 所有文件删除只能调用 `C:\Users\22287\.codex\hooks\send_to_recycle_bin.ps1`；测试临时目录也不例外。

## 能力边界

- Skill 提供可复用的 Isaac Sim MCP、USD stage/prim/composition、材质、灯光、宿主脚本和验证工作流。
- 工程入口层、prim 路径、材质路径、纹理布局、坐标、单位和保存策略必须从消费工程与当前 stage 读取，不能由示例推断。
- `.usd` 在确认文本头之前按二进制处理；`.usdc` 不得用文本补丁改写。
- 任何完成声明都必须区分静态检查、Isaac 实时回读、控制台状态、USD 验证、视觉证据和保存结果。

## 验证

- 运行 `python -X utf8 scripts/validate_agent.py`。
- 运行 `python -B -m unittest discover -s tests -v`。
- 运行插件清单验证和 Skill 官方快速验证。
- 安装后比较源码与缓存中的插件文件，并在新任务验证 Skill 发现与触发。
- Git 交付必须具备可解析 `HEAD`、`main` 分支、干净状态和有效 Worktree 列表。

