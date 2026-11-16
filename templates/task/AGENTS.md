# AGENTS.md — 任务契约：{{TASK_TITLE}}

- slug：`{{TASK_SLUG}}`
- 创建：{{CREATED_DATE}}
- 状态：进行中
- 上级规则：`../../AGENTS.md`（与本文件冲突时，取更严格者）

> 先判断：这是**已有任务域的后续运行**吗？是则不要新建任务，写回原目录，
> 追加 `docs/NN-主题.md` 与 `CHANGELOG.md`。只有真正不同的领域才使用本模板新建。

## 目标

（一句话说明本任务要产出什么。）

## 范围与边界

- 允许：
- 禁止：
- 数据处置：<!-- 若为“仅分析”，明确写：只读，禁止删除/移动/修改用户数据 -->

## 交付物

- `persistent/`：
- `docs/`：

## 验收标准

1. 结论/交付物完整，数据可追溯。
2. `docs/INDEX.md`、`docs/CHANGELOG.md` 已更新。
3. 任务仓库 clean，`tmp/` 已清理。
4. `python scripts/check_workspace.py` 通过。

## 工作规则

- 每完成一个工作单元：更新 `docs/CHANGELOG.md` 并 `git commit`。
- 收尾运行 `../../scripts/save_all.py` 与 `../../scripts/check_workspace.py`。
- 不把密钥、cookie、密码、用户隐私数据写入仓库。
- 中间产物放 `tmp/`；最终交付与关键数据快照放 `persistent/`。
