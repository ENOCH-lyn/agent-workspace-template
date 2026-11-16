# 接入不同的 agent 运行时

模板本身只依赖文件与 git，任何能读写本地文件的 agent 都能用。差别主要在**入口文件**和**工具权限**。

## 入口文件

`AGENTS.md` 是多家工具共同识别的约定文件名。若你的运行时只认别的名字，用指针文件而不是复制内容，
避免两份规则漂移：

| 运行时 | 做法 |
|---|---|
| 识别 `AGENTS.md` | 直接使用 |
| Claude Code | 新建 `CLAUDE.md`，内容一行：`See AGENTS.md. It is the authoritative contract.` |
| Cursor | `.cursor/rules/workspace.mdc` 里写 `@AGENTS.md` 引用，或同样放指针 |
| 其他 | 在系统提示或项目配置里指向 `AGENTS.md` |

任务域同理：根 `AGENTS.md` 指向 `tasks/<slug>/AGENTS.md`，不要在每个入口文件里重复规则。

## 工具权限

模板第 0 节的授权边界是**行为约束**，不是权限系统。真正落地要配合运行时能力：

- 只读任务：用运行时的只读模式或沙箱；
- 删除/清理：运行时关闭自动批准，或要求人工确认；
- 网络：默认关闭，按任务临时放开；
- 凭据：只从环境变量或 `secrets/`（未入库）读取。

如果运行时没有沙箱，至少做到：agent 的专用账号对工作区外目录无写权限。

## 记忆服务（可选）

运行时支持 MCP 时，在项目配置里挂一个记忆服务即可，例如：

```json
{
  "mcpServers": {
    "memory": {
      "command": "<your-memory-server>",
      "args": ["--db", "<path-outside-workspace>"],
      "env": { "MEMORY_TOKEN": "${MEMORY_TOKEN}" }
    }
  }
}
```

要求：

- 数据库、模型等状态放在工作区之外，避免被 `git add`；
- token 走环境变量，不写进这个配置文件；
- 多个 agent 共用时，确认并发写与锁的行为；
- 没有记忆服务也能用，见 `MEMORY-PROTOCOL.md` 的降级一节。

## 脚本与平台

- 三个脚本是纯 Python 3.9+，无第三方依赖，Windows/macOS/Linux 通用。
- Windows 用 `python`，其他平台用 `python3`（或虚拟环境里的 `python`）。
- CI 里跑 `python scripts/check_workspace.py` 即可获得结构回归。

## 多机与同步

- 工作区可以放进任何同步目录，但**不要**让两个 agent 同时写同一个任务仓库。
- 跨机器共享结论时，优先同步 `docs/library/` 与任务 `persistent/`，不要把整个 `tasks/` 目录双向合并。
- 需要多机协作时，给每个任务仓库单独建远端，比同步整个工作区干净。

## 裁剪

不是每个项目都需要全部规则。常见的裁剪：

| 用不上 | 删除或停用 |
|---|---|
| 不需要记忆层 | 删除 `docs/MEMORY-PROTOCOL.md` 与 `AGENTS.md` 第 11 节 |
| 不需要本地凭据 | 删除 `secrets/` 与 `.gitignore` 对应行 |
| 不需要自动提交 | 删除第 5 节的自动提交要求，改为每轮人工确认 |
| 单人临时用 | 保留 `AGENTS.md` 与 `templates/task/`，其余可删 |

裁剪后同步改 `README.md` 的目录树与 `docs/INDEX.md`，并跑一次 `check_workspace.py`。
