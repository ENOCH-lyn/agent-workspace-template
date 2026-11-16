#!/usr/bin/env python3
"""Commit every workspace repository that has pending changes.

Usage:
    python3 scripts/save_all.py
    python3 scripts/save_all.py --message "docs(data-migration): 补充回滚步骤"
"""

from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from _common import (
    configure_stdio,
    git,
    is_git_repo,
    pending_changes,
    workspace_root,
)


def repository_list(root: Path) -> list[Path]:
    repositories = [root]
    tasks_dir = root / "tasks"
    if tasks_dir.is_dir():
        for child in sorted(tasks_dir.iterdir()):
            if child.is_dir() and is_git_repo(child):
                repositories.append(child)
    return repositories


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Commit the root and every task repository.")
    parser.add_argument("--message", "-m", default="", help="commit message for every repository")
    args = parser.parse_args(argv)

    configure_stdio()
    root = workspace_root()
    if not is_git_repo(root):
        print(f"根目录不是 git 仓库: {root}", file=sys.stderr)
        return 1

    message = args.message.strip() or f"chore: 自动保存 {datetime.now():%Y-%m-%d %H:%M:%S}"
    committed = 0
    failures = 0

    for repo in repository_list(root):
        name = "root" if repo == root else repo.name
        try:
            git(repo, "add", "-A")
            pending = pending_changes(repo)
            if not pending:
                print(f"[clean ] {name}")
                continue
            git(repo, "commit", "-m", message)
            print(f"[commit] {name} ({len(pending)} files)")
            committed += 1
        except RuntimeError as error:
            failures += 1
            print(f"[failed] {name}: {error}", file=sys.stderr)

    print(f"done. committed repos: {committed}, failures: {failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
