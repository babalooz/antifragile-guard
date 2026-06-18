#!/usr/bin/env python3
"""
Antifragile Guard — your codebase's immune system.

Every bug you fix becomes a permanent, automated antibody. The guard runs on
every commit (or in CI), executes a registry of checks derived from past bugs,
and BLOCKS the commit if any regression reappears. Over time the codebase gets
HARDER to break — that's antifragility.

Usage:
    python guard.py            run all checks; exit 1 if any fail (pre-commit/CI)
    python guard.py list       list registered checks + remembered bugs
    python guard.py remember   interactively record a bug -> its preventing check

Define your project's checks in `checks.py` next to this file (the skill helps
you write them). Each check is a function decorated with @check that raises
GuardFailure on a problem. No third-party dependencies — standard library only.
"""
from __future__ import annotations
import importlib.util
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

HERE = Path(__file__).resolve().parent
BUG_MEMORY = HERE / "bug_memory.json"


class GuardFailure(Exception):
    """Raise inside a check to signal a problem. The message is shown to the user."""


@dataclass
class _Registry:
    checks: dict[str, Callable] = field(default_factory=dict)

    def add(self, fn: Callable, name: str | None = None) -> Callable:
        self.checks[name or fn.__name__] = fn
        return fn


_REGISTRY = _Registry()


def check(fn: Callable | None = None, *, name: str | None = None):
    """Decorator: register a guard check. The function takes no args and raises
    GuardFailure(msg) when something is wrong."""
    if fn is None:
        return lambda f: _REGISTRY.add(f, name)
    return _REGISTRY.add(fn, name)


# ── Built-in checks (generic — every project benefits) ───────────────────────
@check(name="no_staged_secrets")
def _no_staged_secrets():
    """Block obvious secrets from entering a commit."""
    import re
    import subprocess
    try:
        staged = subprocess.run(
            ["git", "diff", "--cached", "-U0"], capture_output=True, text=True
        ).stdout
    except Exception:
        return  # not a git repo / git unavailable — skip silently
    patterns = [
        (r"(?i)aws_secret_access_key\s*[:=]\s*\S+", "AWS secret key"),
        (r"\bsk-[A-Za-z0-9]{20,}\b", "API key (sk-...)"),
        (r"-----BEGIN (?:RSA |EC )?PRIVATE KEY-----", "private key"),
        (r"(?i)(?:password|passwd|secret|token)\s*[:=]\s*['\"][^'\"]{8,}['\"]", "hardcoded credential"),
    ]
    for line in staged.splitlines():
        if not line.startswith("+") or line.startswith("+++"):
            continue
        for pat, label in patterns:
            if re.search(pat, line):
                raise GuardFailure(f"possible {label} in staged diff: {line[1:90].strip()}")


def load_bug_memory() -> dict:
    if BUG_MEMORY.exists():
        return json.loads(BUG_MEMORY.read_text(encoding="utf-8"))
    return {"bugs": []}


def _load_project_checks() -> None:
    """Import checks.py next to this file (if present) to register custom checks.

    Critical: when guard.py runs as __main__, a `from guard import check` inside
    checks.py would re-import this file as a SEPARATE module with its own (empty)
    registry — so custom checks would silently never register. We bind the name
    "guard" to the running module first, so checks.py decorates THIS registry.
    """
    sys.modules.setdefault("guard", sys.modules[__name__])
    p = HERE / "checks.py"
    if not p.exists():
        return
    spec = importlib.util.spec_from_file_location("guard_checks", p)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["guard_checks"] = mod
    assert spec and spec.loader
    spec.loader.exec_module(mod)


def run_guard() -> bool:
    _load_project_checks()
    mem = load_bug_memory()
    failures: list[str] = []
    for name, fn in _REGISTRY.checks.items():
        try:
            fn()
        except GuardFailure as e:
            failures.append(f"  x [{name}] {e}")
        except Exception as e:  # a crashing check is itself a failure
            failures.append(f"  x [{name}] check crashed: {type(e).__name__}: {e}")
    print(f"Antifragile Guard: {len(_REGISTRY.checks)} checks, "
          f"{len(mem.get('bugs', []))} remembered bugs")
    if failures:
        print("\n".join(failures))
        print(f"\nFAIL: {len(failures)} guard failure(s). Commit blocked.")
        return False
    print("  OK: all checks passed.")
    return True


def cmd_list() -> None:
    _load_project_checks()
    mem = load_bug_memory()
    print("Registered checks:")
    for n in _REGISTRY.checks:
        print("  -", n)
    print("\nRemembered bugs:")
    for b in mem.get("bugs", []):
        print(f"  - [{b.get('id', '?')}] {b.get('title', '')} -> check: {b.get('check', '')}")


def cmd_remember() -> None:
    mem = load_bug_memory()
    bugs = mem.setdefault("bugs", [])
    print("Record a bug so it can never come back.")
    title = input("Short title (the bug CLASS, not the instance): ").strip()
    cause = input("Root cause: ").strip()
    check_name = input("Name of the check that will prevent it: ").strip()
    new_id = f"BUG-{len(bugs) + 1:03d}"
    bugs.append({"id": new_id, "title": title, "cause": cause, "check": check_name})
    BUG_MEMORY.write_text(json.dumps(mem, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved {new_id}. Now add a @check named '{check_name}' in checks.py.")


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else "run"
    if arg == "list":
        cmd_list()
    elif arg == "remember":
        cmd_remember()
    else:
        sys.exit(0 if run_guard() else 1)
