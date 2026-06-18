# 🛡️ Antifragile Guard

**Give your codebase an immune system. Every bug you fix becomes a permanent antibody.**

AI agents (and humans) reintroduce the same bugs over and over — a wrong field name, a stale status value, a hardcoded secret, an invalid model ID. Antifragile Guard turns each fixed bug into an automated check that runs on every commit and **blocks the regression from ever coming back**.

The more you use it, the harder your codebase is to break. That's antifragility — it gets stronger from the bugs it survives.

> Born in production: this pattern runs an autonomous, AI-built data platform with 30+ self-monitoring agents and 260+ invariants. Zero repeated bugs since adoption.

---

## How it works

```
You (or your AI agent) fix a bug
        ↓
Record it once:  python guard.py remember
        ↓
A check is added that detects that bug class
        ↓
guard runs on every commit / in CI  →  blocks if the bug reappears
```

Three layers, each stronger than the last:

| Layer | What it does | Tier |
|-------|--------------|------|
| **1. Deterministic guard** | A registry of fast, exact checks. Runs pre-commit. Blocks regressions. | Free |
| **2. Bug memory** | Every fixed bug → a permanent, append-only rule. Never repeated twice. | Free |
| **3. LLM analyst** | An agent reviews diffs weekly, finds *new* bug classes, and writes new checks itself. The guard evolves on its own. | Pro |

## Quick start (free core)

```bash
# 1. Drop the guard into your repo
cp -r antifragile-guard/guard your-project/.guard

# 2. Wire it to run on every commit
python your-project/.guard/install_hook.py

# 3. Done. Now every commit runs the guard.
python your-project/.guard/guard.py        # run manually anytime
```

When you fix a bug, tell your AI agent: *"remember this bug in the guard."* The skill (`SKILL.md`) teaches the agent to add the memory entry **and** the check automatically.

## What's in the box

- `SKILL.md` — the free skill: teaches any AI agent to install & maintain the guard
- `guard/guard.py` — the deterministic guard engine (generic, project-agnostic)
- `guard/bug_memory.json` — the append-only ledger of remembered bugs
- `guard/checks_example.py` — example checks to copy from
- `hooks/pre-commit` + `guard/install_hook.py` — one-command git hook setup
- `references/antifragile-patterns.md` — how to write checks that pay for themselves
- **`pro/`** — the Pro pack (LLM analyst + adversarial premortem) — see [pro/README.md](pro/README.md)

## Free vs Pro

**Free core** (MIT) — the deterministic guard + bug memory + the skill. Everything you need to never repeat a bug. Use it forever, no strings.

**Pro pack** — the self-evolving layer:
- `analyst` — an LLM agent that reads your diffs, finds bug classes regex can't, and writes new checks for you.
- `premortem` — runs your invariants against adversarial/fuzzed inputs to find failures *before* they ship.
- A curated library of 8 battle-tested checks (secrets, schema drift, dependency pinning, model-ID validation, async footguns…) — copy in what fits.

👉 Get the Pro pack on the marketplace (link coming at launch).

## License

Free core: MIT. Pro pack: commercial (see `pro/LICENSE`).

Built by the team behind a production AI-infrastructure intelligence engine.
