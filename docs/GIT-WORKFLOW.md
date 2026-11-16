# Git 工作流（agent 全自动维护）

## 基本设定

- 默认只用本地仓库；不主动添加远端、不主动 push。
- 仓库级身份（不修改全局配置）：

```bash
git config user.name  "Workspace-Agent"
git config user.email "agent@localhost"
```

- 默认分支 `main`。
- Windows 上如遇到换行符告警，可在仓库级设 `git config core.autocrlf true`；换行策略由 `.gitattributes` 统一。

## 提交时机

| 事件 | 是否提交 |
|---|---|
| 新建任务 | 立即（`new_task.py` 自动） |
| 完成一个文档/脚本/数据单元 | 立即 |
| 修复一个错误 | 立即 |
| 仅运行只读扫描、暂无结论 | 可先提交原始输出摘要 |
| 每轮对话结束 | **必须**，工作区 clean |
| 大批改动（>5 个文件） | 拆成多个逻辑提交 |

禁止“先改一天、最后一起提交”。宁可不完美，也要小步提交。

## 提交信息格式

```
<type>(<scope>): <摘要>

<可选正文：动机、数据来源、影响范围>
```

- `type`：`feat` 新能力 / `fix` 修复 / `docs` 文档 / `chore` 维护 / `refactor` 重构 / `analysis` 分析结论
- `scope`：任务 slug 或模块名，如 `data-migration`、`workspace`、`plugin-xxx`
- 示例：`analysis(data-migration): 完成表依赖关系拆解`

摘要用团队主要语言写即可；scope 与 slug 保持 ASCII，方便脚本与日志检索。

## 日常命令

```bash
# 查看所有仓库状态并提交
python3 scripts/save_all.py
python3 scripts/save_all.py --message "docs(data-migration): 补充回滚步骤"

# 检查结构、未提交改动、超大文件
python3 scripts/check_workspace.py
```

## 远端与推送授权

本地提交是默认状态。需要推送到远端时：

1. 用户必须在**当轮**明确授权（“推到我的私有仓库”）。
2. 在任务 `docs/CHANGELOG.md` 记录授权来源与时间。
3. 远端默认**私有**；用户明确要求公开时才建公开仓库。
4. token 只经进程环境变量注入，禁止落盘：

```bash
# 一次性注入，不写进 .git/config
export GIT_CONFIG_COUNT=1
export GIT_CONFIG_KEY_0=http.extraheader
export GIT_CONFIG_VALUE_0="AUTHORIZATION: basic $(printf 'x-access-token:%s' "$GITHUB_TOKEN" | base64 -w0)"
git push -u origin main
```

5. 推送前扫描历史：

```bash
git log --all -S'<敏感串>' --oneline
git log --all -p | grep -nE '(ghp_|github_pat_|sk-[A-Za-z0-9]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)'
```

有命中先 `git bundle` 备份，再清理历史（`git filter-repo`），`gc --prune=now` 后重新核验。

6. 推送后核验远端可见性与文件清单（`gh repo view --json visibility`、`gh api .../contents`）。

## 安全红线

- 不 `amend` / `rebase` / 强推已提交历史（唯一例外：清除已泄露密钥，且先备份）。
- 不提交 `tmp/`、缓存、下载副本、密钥、>20 MB 二进制。
- 不把用户隐私数据（浏览器 cookie、密码库、私钥）复制进仓库。
- 仓库损坏时先备份 `.git`，再新建仓库并保留旧目录，不直接删历史。

## 常见问题

- **`git status` 很慢**：任务仓库独立，通常只影响单个目录；根仓库已排除 `tasks/*`。
- **误提交大文件**：立即 `git rm --cached <file>` 并追加 `.gitignore`，提交说明中记录；不重写历史。
- **换行符告警**：由 `.gitattributes` 统一，忽略即可。
- **子仓库被当成 gitlink**：任务 `.gitignore` 加上 `repo/`，子仓库单独提交。
- **`detected dubious ownership`**：只对当前仓库加 `git config --global --add safe.directory <path>`，不要全局放宽。
