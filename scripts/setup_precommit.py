#!/usr/bin/env python
"""Post-install hook to set up pre-commit hooks after uv sync.

This script installs git pre-commit hooks in the current repository. It is
idempotent and safe to run multiple times (e.g., across different git
worktrees).

If pre-commit is not installed (shouldn't happen, but just in case), this
script exits with a warning on stderr.
"""

import subprocess
import sys


def _in_git_repo() -> bool:
    """Return True if the cwd is inside a git working tree (including worktrees)."""
    result = subprocess.run(
        ["git", "rev-parse", "--git-dir"],
        check=False,
        capture_output=True,
        text=True,
    )
    return result.returncode == 0


def main() -> None:
    """Install pre-commit hooks if pre-commit is available."""
    # Use git itself to detect the repo — this correctly handles worktrees
    # where .git is a file (a gitdir pointer), not a directory.
    if not _in_git_repo():
        return

    try:
        # Run pre-commit install silently.
        # Idempotent: running multiple times across worktrees is safe.
        subprocess.run(
            ["pre-commit", "install"],
            check=True,
            capture_output=True,
            text=True,
        )
    except FileNotFoundError:
        # pre-commit not in PATH — probably uv sync --group dev hasn't been run yet.
        print(
            "warning: pre-commit not found. Run 'uv sync --group dev' first.",
            file=sys.stderr,
        )
    except subprocess.CalledProcessError:
        # pre-commit install failed; don't block uv sync
        pass


if __name__ == "__main__":
    main()
