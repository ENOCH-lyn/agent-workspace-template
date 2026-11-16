# Agent Workspace Template

一套给 AI agent 长期使用的工作区骨架：规则写在仓库里，任务按领域隔离，文档可追溯，git 由 agent 自己维护。

适用于 Claude Code、Codex、Cursor、自建 agent 等任何会读写本地文件、执行命令的编码 agent。
不绑定具体运行时，也不依赖任何云服务。

## 解决什么问题

把工作交给 agent 时，常见的问题不是“模型不够强”，而是：

- 上次的结论散落在聊天记录里，下次还要重问一遍；
- 一个任务一个目录，半年后几十个 `cleanup-2026-xx` 无法复用；
- agent 改完文件不提交，出错时无法回到上一个可用状态；
- agent 在“仅分析”的请求里顺手删了东西；
- 密钥被写进文档或提交历史。

这套模板用四条硬规则应对：**授权边界**、**一域一目录**、**文档分层**、**小步提交**。

## 设计原则

| 原则 | 落地方式 |
|---|---|
| 隔离 | 一个可复用领域一个 `tasks/<slug>/`，各自独立 git 仓库，根仓库不跟踪任务内容 |
| 可追溯 | 每次运行追加 `docs/NN-主题.md`；数字必须能追到 `persistent/` 或 `tmp/` 的原始输出 |
| 自维护 | agent 每完成一个单元就更新文档并提交，收尾跑两个脚本，人类不介入 |
| 可进化 | 规则、脚本、扩展的每次改动写入 `docs/library/evolution-log.md` |

## 目录结构

```
.
├─ AGENTS.md              # 最高优先级规则：授权边界、任务域、git、收尾流程
├─ README.md              # 本文件：工作区地图与任务索引
├─ LICENSE
├─ docs/                  # 共享文档库（规则、方法论、可复用经验）
│  ├─ INDEX.md            # 总索引；新增文档必须登记
│  ├─ WORKSPACE-LAYOUT.md # 目录结构与根/任务仓库边界
│  ├─ GIT-WORKFLOW.md     # 提交规范、远端授权、安全红线
│  ├─ DOCUMENTATION-POLICY.md
│  ├─ EXTENDING.md        # 脚本/插件/自进化流程
│  ├─ MEMORY-PROTOCOL.md  # 可选的记忆层约定
│  ├─ ADAPTING.md         # 接入不同 agent 运行时
│  └─ library/            # 跨任务可复用知识
├─ scripts/               # Python 3，无第三方依赖
│  ├─ new_task.py         # 新建任务域（禁止手工复制模板）
│  ├─ save_all.py         # 提交根仓库 + 全部任务仓库
│  └─ check_workspace.py  # 结构/清洁度自检
├─ templates/task/        # 任务模板（含独立 .gitignore/docs/tmp/persistent）
├─ secrets/               # 本地凭据（整目录忽略，仅 README 可入库）
└─ tasks/                 # 每个任务域一个独立 git 仓库
   └─ .gitkeep
```

## 5 分钟上手

```bash
# 1. 复制模板（不要把 .git 一起带走）
git clone <this-repo> my-workspace && cd my-workspace
rm -rf .git && git init -b main

# 2. 设仓库级身份，不碰全局配置
git config user.name  "Workspace-Agent"
git config user.email "agent@localhost"

# 3. 建第一个任务域
python3 scripts/new_task.py data-migration --title "数据迁移评估"

# 4. 收尾
python3 scripts/save_all.py
python3 scripts/check_workspace.py
```

Windows 上用 `python` 代替 `python3`。脚本只依赖 Python 3.9+ 标准库和 git。

在 GitHub 上把本仓库设为 **Template repository** 后，页面会出现 “Use this template” 按钮，
比手动 clone 更干净（不会带入提交历史）。

## 日常流程

1. **判断领域**：这是已有任务域的后续运行，还是新领域？前者写回原目录，后者才新建。
2. **工作**：过程写进 `tasks/<slug>/docs/NN-主题.md`，原始输出放 `tmp/`，最终交付放 `persistent/`。
3. **提交**：每完成一个可验证单元就提交，别攒。
4. **收尾**：更新 `CHANGELOG.md` → 清理 `tmp/` → `save_all.py` → `check_workspace.py` → 汇报。

`check_workspace.py` 会检查：仓库是否干净、任务是否被误跟踪、`tmp/` 是否有残留、
`docs/INDEX.md` 是否漏登记、是否有 >20 MB 的跟踪文件、任务目录是否缺标准结构。

## 规则放在哪

| 层级 | 位置 | 内容 |
|---|---|---|
| 契约 | 根 `AGENTS.md`、任务 `AGENTS.md` | 边界、强制流程、验收标准 |
| 规范 | 根 `docs/*.md` | 布局、git、文档、扩展流程 |
| 知识 | 根 `docs/library/` | 跨任务复用的经验、环境事实、工具技巧 |
| 过程 | `tasks/<slug>/docs/` | 该任务的过程、结论、数据解释 |
| 交付 | `tasks/<slug>/persistent/` | 最终报告、数据快照、复现材料 |

`AGENTS.md` 是多家 agent 工具共同识别的约定文件名。若你的运行时只认别的入口文件，
见 [`docs/ADAPTING.md`](docs/ADAPTING.md)。

## 安全边界

- 凭据永不入库；需要本地保存时只放 `secrets/`，且每次新增后用 `git check-ignore -v` 自证被忽略。
- 默认只在本地提交。推送需要用户当轮明确授权，远端默认私有，token 只经环境变量注入。
- 这是**流程约束**，不是沙箱。真正的隔离要靠运行时的权限模型、容器或专用账号。

## 维护脚本

| 脚本 | 作用 | 常用参数 |
|---|---|---|
| `new_task.py` | 从 `templates/task/` 生成任务域、初始化独立仓库并首次提交 | `--title`、`--no-commit` |
| `save_all.py` | 遍历根仓库与所有任务仓库，有改动就提交 | `--message` |
| `check_workspace.py` | 结构、登记、清洁度、大文件检查；有问题返回 1 | — |

三个脚本都可以在 CI 里跑，仓库自带一个最小 GitHub Actions 工作流。

## 边界说明

- 模板只约束 agent 的**行为流程**；它不能阻止一个已经获得执行权限的 agent 越权。
- 本地 git 是版本历史，不是备份；重要数据仍需异地备份。
- 规则越细，agent 的自主空间越小。默认这套是按“人类不介入日常维护”设计的；
  如果你的场景需要人工审批每个提交，删掉 `AGENTS.md` 第 5 节里的自动提交要求。

## License

MIT，见 [LICENSE](LICENSE)。
