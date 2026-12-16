#!/usr/bin/env python
"""Post-install hook to set up pre-commit hooks after uv sync.

This script runs automatically after `uv sync` and installs git pre-commit
hooks in the current repository. It's idempotent and safe to run multiple
times (e.g., across different git worktrees).

If pre-commit is not installed (shouldn't happen, but just in case), this
script exits silently.
"""

import subprocess
from pathlib import Path


def main() -> None:
    """Install pre-commit hooks if pre-commit is available."""
    # Check if we're in a git repository
    repo_root = Path.cwd()
    git_dir = repo_root / ".git"
    if not git_dir.exists():
        # Not in a git repo, nothing to do
        return

    try:
        # Run pre-commit install silently
        # This is idempotent: running it multiple times is safe
        subprocess.run(
            ["pre-commit", "install"],
            check=True,
            capture_output=True,
            text=True,
        )
    except FileNotFoundError:
        # pre-commit not in PATH (shouldn't happen if added to dev deps)
        pass
    except subprocess.CalledProcessError:
        # pre-commit install failed; don't block uv sync
        pass


if __name__ == "__main__":
    main()
