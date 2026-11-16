#!/usr/bin/env python3
"""Create a reusable task domain from ``templates/task``.

Usage:
    python3 scripts/new_task.py data-migration --title "数据迁移评估"

The new task directory gets its own git repository and an initial commit so
the root repository never tracks task content.
"""

from __future__ import annotations

import argparse
import re
import shutil
import sys
from datetime import date
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from _common import AGENT_EMAIL, AGENT_NAME, configure_stdio, git, workspace_root

SLUG_PATTERN = re.compile(r"^[a-z0-9][a-z0-9-]{1,60}$")


def substitute(path: Path, slug: str, title: str, created: str) -> None:
    """Replace template placeholders in one text file, leaving binaries alone."""
    try:
        text = path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, IsADirectoryError):
        return
    rendered = (
        text.replace("{{TASK_SLUG}}", slug)
        .replace("{{TASK_TITLE}}", title)
        .replace("{{CREATED_DATE}}", created)
    )
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(rendered)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Create a task domain under tasks/<slug> with its own git repository."
    )
    parser.add_argument("slug", help="2-61 lowercase ASCII letters, digits or hyphens")
    parser.add_argument("--title", default="", help="human-readable title")
    parser.add_argument("--no-commit", action="store_true", help="create files without committing")
    args = parser.parse_args(argv)

    configure_stdio()
    slug = args.slug.strip()
    if not SLUG_PATTERN.match(slug):
        parser.error("slug 必须为 2-61 位小写 ASCII 字母/数字/连字符，例如 data-migration")

    root = workspace_root()
    template = root / "templates" / "task"
    destination = root / "tasks" / slug

    if not template.is_dir():
        print(f"模板不存在: {template}", file=sys.stderr)
        return 1
    if destination.exists():
        print(f"任务已存在: {destination}", file=sys.stderr)
        print("同一任务域的后续运行请追加 docs/NN-主题.md，不要重复新建。", file=sys.stderr)
        return 1

    title = args.title.strip() or slug
    created = date.today().isoformat()

    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(template, destination)
    for file in sorted(destination.rglob("*")):
        if file.is_file():
            substitute(file, slug, title, created)

    # ``git init -b`` needs git 2.28+; symbolic-ref works everywhere.
    git(destination, "init")
    git(destination, "symbolic-ref", "HEAD", "refs/heads/main")
    git(destination, "config", "user.name", AGENT_NAME)
    git(destination, "config", "user.email", AGENT_EMAIL)
    if sys.platform == "win32":
        git(destination, "config", "core.autocrlf", "true")

    if not args.no_commit:
        git(destination, "add", "-A")
        git(destination, "commit", "-m", f"chore(task): 初始化任务 {slug}")

    print(f"created: {destination}")
    print(f"next: 编辑 {destination / 'AGENTS.md'} 与 README.md，并把任务登记到根 README.md")
    print("注意：同一任务域的后续运行请写回原目录，不要重复新建。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
