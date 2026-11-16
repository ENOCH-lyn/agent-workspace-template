"""Shared helpers for the workspace maintenance scripts.

Only the Python standard library is used, so the scripts run on any machine
that has Python 3.9+ and git.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

# Repository-local identity. Override here if your team uses another name.
AGENT_NAME = "Workspace-Agent"
AGENT_EMAIL = "agent@localhost"


def workspace_root() -> Path:
    """Return the workspace root (the parent directory of ``scripts/``)."""
    return Path(__file__).resolve().parent.parent


def configure_stdio() -> None:
    """Keep Chinese output readable on Windows consoles and in pipes."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
        except (AttributeError, ValueError):
            pass


def git(repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    """Run a git command inside ``repo`` and return the completed process."""
    command = ["git", "-C", str(repo), "-c", "core.quotepath=false", *args]
    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if check and result.returncode != 0:
        detail = (result.stderr or result.stdout).strip()
        raise RuntimeError(f"git {' '.join(args)} failed in {repo}: {detail}")
    return result


def git_lines(repo: Path, *args: str) -> list[str]:
    """Run a git command and return its non-empty output lines."""
    result = git(repo, *args, check=False)
    if result.returncode != 0:
        return []
    return [line for line in result.stdout.splitlines() if line.strip()]


def is_git_repo(path: Path) -> bool:
    return (path / ".git").exists()


def tracked_files(repo: Path, *paths: str) -> list[str]:
    """Return tracked paths, optionally limited to given pathspecs."""
    if paths:
        return git_lines(repo, "ls-files", "--", *paths)
    return git_lines(repo, "ls-files")


def pending_changes(repo: Path) -> list[str]:
    return git_lines(repo, "status", "--porcelain")
