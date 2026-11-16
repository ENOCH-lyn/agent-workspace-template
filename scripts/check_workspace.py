#!/usr/bin/env python3
"""Validate workspace structure and cleanliness.

Exits with status 1 when any issue is found. Suitable for local use and CI.

Usage:
    python3 scripts/check_workspace.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from _common import (
    configure_stdio,
    is_git_repo,
    pending_changes,
    tracked_files,
    workspace_root,
)

MAX_TRACKED_BYTES = 20 * 1024 * 1024

ROOT_REQUIRED = [
    "AGENTS.md",
    "README.md",
    "docs/INDEX.md",
    "scripts/new_task.py",
    "scripts/save_all.py",
    "scripts/check_workspace.py",
    "templates/task/AGENTS.md",
    "templates/task/README.md",
    "templates/task/.gitignore",
    "templates/task/docs/INDEX.md",
    "templates/task/docs/CHANGELOG.md",
    "templates/task/docs/01-任务说明.md",
]

TASK_REQUIRED = [
    "AGENTS.md",
    "README.md",
    ".gitignore",
    "docs/INDEX.md",
    "docs/CHANGELOG.md",
    "persistent",
    "tmp",
    ".git",
]


def check_index(docs_dir: Path, label: str, issues: list[str], recursive: bool) -> None:
    index = docs_dir / "INDEX.md"
    if not index.is_file():
        issues.append(f"缺少 {label}")
        return
    text = index.read_text(encoding="utf-8", errors="replace")
    candidates = sorted(docs_dir.rglob("*.md") if recursive else docs_dir.glob("*.md"))
    for file in candidates:
        if file.name == "INDEX.md":
            continue
        relative = file.relative_to(docs_dir).as_posix()
        if file.name not in text and relative not in text:
            issues.append(f"{label} 未登记 {relative}")


def check_size(repo: Path, name: str, issues: list[str]) -> None:
    for relative in tracked_files(repo):
        full = repo / relative
        if not full.is_file():
            continue
        size = full.stat().st_size
        if size > MAX_TRACKED_BYTES:
            issues.append(f"[{name}] 跟踪文件超过 20MB: {relative} ({size / 1024 / 1024:.1f} MB)")


def main() -> int:
    configure_stdio()
    root = workspace_root()
    issues: list[str] = []

    if not is_git_repo(root):
        issues.append("根目录不是 git 仓库")
    else:
        pending = pending_changes(root)
        if pending:
            issues.append(f"根仓库未提交: {len(pending)} 项")

        tracked_tasks = [p for p in tracked_files(root, "tasks/") if not p.endswith(".gitkeep")]
        if tracked_tasks:
            issues.append("根仓库不应跟踪任务文件: " + ", ".join(tracked_tasks))

        tracked_secrets = [p for p in tracked_files(root, "secrets/") if p != "secrets/README.md"]
        if tracked_secrets:
            issues.append("secrets/ 凭据被提交: " + ", ".join(tracked_secrets))

        check_size(root, "root", issues)

    for relative in ROOT_REQUIRED:
        if not (root / relative).exists():
            issues.append(f"缺少 {relative}")

    docs_dir = root / "docs"
    if docs_dir.is_dir():
        check_index(docs_dir, "根 docs/INDEX.md", issues, recursive=True)

    tasks_dir = root / "tasks"
    task_dirs = sorted(p for p in tasks_dir.iterdir() if p.is_dir()) if tasks_dir.is_dir() else []

    for task in task_dirs:
        name = task.name
        for relative in TASK_REQUIRED:
            if not (task / relative).exists():
                issues.append(f"[{name}] 缺少 {relative}")
        if not is_git_repo(task):
            continue

        pending = pending_changes(task)
        if pending:
            issues.append(f"[{name}] 未提交: {len(pending)} 项")

        tracked_tmp = [p for p in tracked_files(task, "tmp/") if not p.endswith(".gitkeep")]
        if tracked_tmp:
            issues.append(f"[{name}] tmp/ 被提交: " + ", ".join(tracked_tmp))

        if (task / "docs").is_dir():
            check_index(task / "docs", f"[{name}] docs/INDEX.md", issues, recursive=False)

        check_size(task, name, issues)

    if not issues:
        print("Workspace OK: 结构完整，仓库 clean。")
        return 0

    print(f"发现 {len(issues)} 个问题：")
    for issue in issues:
        print(f" - {issue}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
