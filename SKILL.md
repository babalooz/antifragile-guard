---
name: antifragile-guard
description: >-
  Install and maintain a self-reinforcing guardrail system in any codebase so
  that bugs, once fixed, can never come back. Use this skill whenever the user
  mentions guardrails, pre-commit checks, "bug keeps coming back", regressions,
  preventing AI/agent mistakes, CI quality gates, schema/field drift, leaked
  secrets, or wants a codebase that gets harder to break over time. Also use it
  proactively right after fixing a bug — capture it as a permanent check so it
  never recurs.
---

# Antifragile Guard

A codebase becomes antifragile when **every bug it survives makes it stronger**.
This skill installs a small, dependency-free guard that runs on every commit and
blocks known bug classes from reappearing — and it teaches you to grow that guard
every time a new bug is found.

The core loop: fix a bug → record it once → a check is added → the guard blocks
that bug class forever. Do this for a few weeks and regressions effectively stop.

## When to apply this skill

- The user is setting up quality gates, pre-commit hooks, or CI checks.
- A bug just got fixed (capture it NOW, while the cause is fresh).
- The user says "this keeps breaking", "the agent reintroduced X", or "how do we
  stop repeating mistakes".
- A codebase is being built largely by AI agents and needs a safety net.

## Installing the guard

1. Copy the `guard/` directory into the target repo (e.g. as `.guard/`).
2. Run `python .guard/install_hook.py` to wire a git pre-commit hook. (For CI,
   add `python .guard/guard.py` as a step instead — it exits non-zero on failure.)
3. Confirm it runs: `python .guard/guard.py` should print the check count and pass.

The guard works with no third-party dependencies — only the standard library.

## The antifragile loop (the part that matters)

Whenever a bug is fixed, capture it as a permanent check. Do this **immediately**,
not later — the root cause is clearest right after the fix.

For each fixed bug:

1. **Name the bug class** — not the one instance, the *class*. "Used `status='done'`
   but the valid value is `completed`" generalizes to "status values must match the
   allowed set", which catches the next typo too.
2. **Record it** in `bug_memory.json` — append an entry: id, title, root cause, and
   the name of the check that prevents it. This file is append-only; never delete
   entries (the memory is the moat).
3. **Write the check** in `checks.py` next to `guard.py`: a function decorated with
   `@check` that raises `GuardFailure(msg)` when the bug class is present. Keep it
   fast and deterministic — it runs on every commit.

A good check is specific enough to catch the bug class and cheap enough to run in
milliseconds. See `references/antifragile-patterns.md` for patterns and anti-patterns.

## Writing a check (example)

```python
from guard import check, GuardFailure

@check(name="valid_status_values")
def _valid_status_values():
    # Bug BUG-007: a status string drifted from the allowed set.
    import re, pathlib
    allowed = {"pending", "active", "completed", "failed"}
    for f in pathlib.Path("app").rglob("*.py"):
        for m in re.finditer(r"status\s*=\s*[\"'](\w+)[\"']", f.read_text(encoding="utf-8")):
            if m.group(1) not in allowed:
                raise GuardFailure(f"{f}: status='{m.group(1)}' not in {allowed}")
```

## Maintaining it

- Run `python guard.py list` to see all checks and remembered bugs.
- When a check becomes obsolete (the code it guarded was removed), keep the memory
  entry but you may retire the check — note why in the entry.
- Review the guard whenever onboarding: it doubles as living documentation of every
  trap the codebase has hit.

## Going further (Pro)

The deterministic guard catches what you can name. For the bug classes you *can't*
foresee, the Pro pack adds an LLM analyst that reads diffs and proposes new checks
automatically, plus an adversarial premortem that fuzzes your invariants. See
`pro/SKILL-PRO.md`.

## Principle

Detection without prevention is just logging. The value is the **ratchet**: every
bug that ever bit you is now impossible to ship again. Treat `bug_memory.json` as
sacred — it's the accumulated scar tissue that makes the system tougher than any
fresh competitor's.
