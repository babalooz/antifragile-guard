#!/usr/bin/env python3
"""
Wire the guard to run on every commit. Run once from your repo:

    python .guard/install_hook.py

It installs a git pre-commit hook that runs `guard.py` and blocks the commit if
any check fails. Idempotent — safe to re-run. For CI, skip this and add
`python .guard/guard.py` as a pipeline step instead.
"""
import os
import stat
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main() -> int:
    try:
        top = subprocess.run(["git", "rev-parse", "--show-toplevel"],
                             capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        print("Not inside a git repository. Run this from your repo.")
        return 1
    hooks_dir = Path(top) / ".git" / "hooks"
    hooks_dir.mkdir(parents=True, exist_ok=True)
    guard_path = HERE / "guard.py"
    rel = os.path.relpath(guard_path, top)
    hook = hooks_dir / "pre-commit"
    hook.write_text(
        "#!/bin/sh\n"
        "# Antifragile Guard pre-commit hook (auto-installed)\n"
        f'python "{rel}" || exit 1\n',
        encoding="utf-8",
    )
    hook.chmod(hook.stat().st_mode | stat.S_IEXEC | stat.S_IXGRP | stat.S_IXOTH)
    print(f"Installed pre-commit hook -> {hook}")
    print(f"It runs: python {rel}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
