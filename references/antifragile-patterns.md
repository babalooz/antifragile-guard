# Antifragile patterns — how to write checks that pay for themselves

A guard is only as good as its checks. The goal is not "more checks" — it's
checks that catch a whole **class** of bug for almost no runtime cost.

## The one rule: generalize the instance into a class

When a bug bites, you fixed one instance. The check should catch the *class*.

- Instance: "I wrote `status='done'` and it should be `completed`."
- Class: "Any `status=` literal must be in the allowed set."

The class-level check catches the next typo you haven't made yet. That's the
leverage.

## Good checks share four traits

1. **Deterministic** — same input, same result. No network, no clocks, no randomness.
2. **Fast** — milliseconds. It runs on every commit; if it's slow, people disable it.
3. **Specific message** — say exactly what's wrong and where (`file:line`), so the
   fix is obvious. A check that fails cryptically gets ignored.
4. **Low false-positive rate** — one noisy check trains everyone to `--no-verify`.
   Tighten the pattern until it only fires on the real bug class.

## Patterns that earn their keep

- **Allowed-set drift** — enums/status/type strings must belong to a known set.
- **Schema/field references** — referenced field names must exist in the model.
- **Secret scanning** — block credentials in the staged diff (built in).
- **ID/version validity** — external IDs (model names, API versions) must match a
  live allowlist, not a hallucinated string.
- **Cross-file contract** — if module A mirrors a constant from module B, assert
  they match (the classic "two sources of truth drifted").
- **Dependency pinning** — block unpinned or yanked dependencies.
- **Import health** — critical modules must import without error (catches a broken
  refactor before it ships).

## Anti-patterns (don't)

- **Re-implementing a linter** — let `ruff`/`eslint` do style. The guard is for the
  bugs *your* codebase specifically hits, that no general tool knows about.
- **Checks without a remembered bug** — every check should trace to a real incident
  in `bug_memory.json`. Speculative checks rot and cause false positives.
- **Deleting memory** — retire a check if its code is gone, but keep the memory
  entry. The ledger is the asset.

## The ratchet

Each remembered bug is a notch that can't slip back. After a few weeks you stop
seeing repeat regressions entirely — the codebase has developed immunity to every
mistake it has ever made. New contributors (human or AI) inherit that immunity for
free.
