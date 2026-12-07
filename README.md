# pstack (Budget-Streamlined for Claude Code, Antigravity & Pi)

A focused, budget-adapted fork of Lauren Tan's **pstack**, built on [`michael-denyer/pstack-claude`](https://github.com/michael-denyer/pstack-claude) (`v0.9.177`), calibrated for a **$40–60/month subscription-first** workflow across **Claude Code**, **Antigravity (`agy`)**, and **Pi (`pi`)**.

It keeps pstack's high-ROI engineering rigor — the 22 playbooks, 24 `principle-*` skills, todo-list spine, single-pass `/architect`, `/create-verification-skill`, `/create-formal-verification-skill`, `/statechart`, `/correct`, `/deslop`, `/unslop`, `/tdd`, `/how`, `/why`, `/no-comments`, and `/thermos` — while removing the six default token multipliers (mandatory `-fast`, `xhigh`/`max` effort, 4-runner `fable` panels, cold-cache fresh delegates on every fix round, `opus` on mechanical/swarm roles, and multi-agent verification swarms).

## Quick Install (Opt-In Per Session)

By default, pstack is **strictly opt-in per session**:
- `~/.claude/CLAUDE.md` is **never modified**.
- Antigravity ships **no always-on `rules/`** and **no `agents/`** (0 tokens added to normal sessions).
- Both Claude Code and Antigravity, plus Pi, default to `session hook: off` — invoke `/poteto-mode` (or `/skill:poteto-mode` on Pi) only in sessions where you want it. (Pass `--auto-route` to `install.sh` if you ever want automatic session-start routing.)

Preview every change before touching `~/.claude`, `~/.gemini/config`, or `~/.pi/agent`:

```sh
./scripts/install.sh --all --tier a --dry-run
```

Install Claude Code, Antigravity, and Pi with **Tier A (Balanced Frontier — default)**:

```sh
./scripts/install.sh --all --tier a
```

Or install one harness / switch to **Tier B (Aggressive Quota-Saver)**:

```sh
./scripts/install.sh --claude --tier a
./scripts/install.sh --antigravity --tier a
./scripts/install.sh --pi --tier a
./scripts/install.sh --all --tier b
```

Uninstall cleanly:

```sh
./scripts/uninstall.sh --all --dry-run
./scripts/uninstall.sh --all
```

## Model Tiers & Antigravity 3-Band Parity

Antigravity maps 1-to-1 to the Claude Code tiers across three parity bands:
- **Gemini 4 Neon (High)** (`invoke_subagent`: `pro`) ↔ Claude `opus @medium` / `opus @high`
- **Gemini 4 Neon (Low)** (`invoke_subagent`: `flash`) ↔ Claude `sonnet @medium`
- **Gemini 4 Hydrogen (Medium)** (`invoke_subagent`: `flash_lite`) ↔ below `sonnet @medium` (`sonnet @low`, `haiku @low`)

| Role | Claude Tier A (Default) | Claude Tier B (Opt-In) | Antigravity Tier A (Target / `Model`) | Antigravity Tier B (Target / `Model`) |
| :--- | :--- | :--- | :--- | :--- |
| `default effort` | `medium` | `medium` | *(session `/model` level)* | *(session `/model` level)* |
| `feature, refactoring` | `sonnet @medium` | `sonnet @medium` | Neon Low / `flash` | Neon Low / `flash` |
| `bug-fix` | `opus @medium` | `sonnet @medium` | Neon High / `pro` | Neon Low / `flash` |
| `perf-issue` | `opus @medium` | `sonnet @medium` | Neon High / `pro` | Neon Low / `flash` |
| `hillclimb` | `opus @medium` | `sonnet @medium` | Neon High / `pro` | Neon Low / `flash` |
| `judgment and prose` | `sonnet @medium` | `sonnet @medium` | Neon Low / `flash` | Neon Low / `flash` |
| `strongest judgment` | `opus @high` | `opus @medium` | Neon High / `pro` | Neon High / `pro` |
| `arena runners` (Tier 3 only) | `opus @medium, sonnet @high` | `opus @medium, sonnet @medium` | Neon High + Neon Low / `pro, flash` | Neon High + Neon Low / `pro, flash` |
| `arena cross-judge pool` (opt-in) | `sonnet @medium` | `sonnet @medium` | Neon Low / `flash` | Neon Low / `flash` |
| `swarm workers` (read-only only) | `haiku @low` | `haiku @low` | Hydrogen Medium / `flash_lite` | Hydrogen Medium / `flash_lite` |
| `interrogate reviewers` (manual-only) | `sonnet @medium` | `sonnet @medium` | Neon Low / `flash` | Neon Low / `flash` |
| `thermos reviewers` | `sonnet @medium` | `sonnet @medium` | Neon Low / `flash` | Neon Low / `flash` |
| `no-comments reviewer` | `sonnet @low` | `haiku @low` | Hydrogen Medium / `flash_lite` | Hydrogen Medium / `flash_lite` |

> **Why `antigravity/` has no `agents/` or `rules/` directory:** Antigravity bills custom/plugin agents at **4x** standard Gemini quota (`antigravity-cli#1890`), while built-in `self` and `research` subagents run at **1x**. Omitting `rules/` keeps pstack strictly opt-in per session (0 tokens in non-pstack sessions); all 5 budget guardrails and 3-band parity rules load on demand when you invoke `poteto-mode`.

> **Pi (`pi/`) model mapping:** Pi uses the same Tier A / Tier B role table and Claude family aliases (`opus`, `sonnet`, `haiku` + `@effort`), resolving them per session provider (`anthropic`, `openai`, `openai-codex`) or via a `pi models: opus=<provider/id>, sonnet=<provider/id>, haiku=<provider/id>` line in `${PI_CODING_AGENT_DIR:-~/.pi/agent}/pstack-models.md`. The bundled Pi extension (`pi/pi/index.ts`) provides `agent`, `send_message`, `list_agents`, `stop_agent`, `ask_user_question`, `schedule_wakeup`, `/loop`, and `/pstack-agents`, and respects `session hook: off` for opt-in usage.

## 5 Budget Guardrails (Active in All Harnesses)

1. **No fast mode & effort cap:** Never toggle `/fast` (bypasses included subscription quotas) or append `-fast`. Everyday effort defaults to `medium`; escalate to `high` only after 2 failed fixes or on approved Tier 3 one-way doors. Never default to `fable`, `xhigh`, or `max`.
2. **Single-thread default (`<8` files, one subsystem):** Run investigation, edits, and verification in the warm parent thread to preserve 90–95% prompt cache discounts. Spawn delegates only for bulk payload isolation (`>500` lines), cross-subsystem changes (`>=8` files), or mandatory security/data-integrity review.
3. **Warm-worker reuse:** Resume a spawned delegate for fix rounds 1 and 2 while context stays under ~120k tokens. Spawn fresh only on context overflow or after 2 failed fixes (then apply `principle-attack-the-premise`).
4. **Strict panel gating:** Never auto-invoke `/interrogate` (replace with deterministic verification + single-pass diff self-audit). Never auto-escalate `/architect` to `/arena`; sketch 2 competing shapes in one turn on the lead model, and invoke 2-arm `/arena` only on explicit approval for Tier 3 one-way doors (parent or human judges).
5. **Deterministic verification first:** Run local linters, typecheckers, tests, and the project `verify` script (built once via `/create-verification-skill`) before `/deslop`, `/unslop`, or `/no-comments`. Never fan out verification `/swarm`s; keep unattended fleets gated behind explicit approval, a hard turn cap, and a concrete pass/fail predicate.

## 4-Tier Complexity Gate

| Tier | Examples | Workflow | Claude / Antigravity Session Model |
| :--- | :--- | :--- | :--- |
| **Tier 0: Trivial** | Typo, 1-line known-cause fix, single-file rename, small test | Skip `/poteto-mode`. Direct edit + local test. | `sonnet`/`haiku` · **Hydrogen Medium** |
| **Tier 1: Focused Rigor** | Unknown-cause bug, 2–6 file refactor, `<8`-file single-subsystem feature | `/poteto-mode` in one warm thread + deterministic `verify`. | `sonnet @medium` (`opus @medium` bug/perf) · **Neon Low** (**Neon High** bug/perf) |
| **Tier 2: Cross-Boundary** | 6–15 files, multi-module API change, migration | `/poteto-mode` + single-pass `/architect` + warm delegate + `verify`. | `opus @medium` + `sonnet @medium` · **Neon High** + `flash` |
| **Tier 3: One-Way Door** | DB schema, public SDK, concurrency/payment protocol | `/architect` → approved 2-arm `/arena` + `/create-formal-verification-skill` (TLA+/Lean 4). | `opus @medium` + `sonnet @high` · **Neon High** + **Neon Low** |

Pair Tier 1–3 tasks with pstack's **5-part prompt structure**: state (1) the goal, (2) the pass/fail done check, (3) the proof you want to see, (4) known facts (repro steps, stack traces, file paths), and (5) real constraints ("repro first", "zero behavior change") — omitting speculative root-cause theories.

## Repository Structure & Maintenance

- `models.json` — single source of truth for Tier A, Tier B, Antigravity parity, and Pi provider mappings.
- `shared/` — shared skills, playbooks, principles, hooks, agents, and Pi extension sources (`shared/pi/`).
- `claude/` — generated native Claude Code plugin (referenced by `.claude-plugin/marketplace.json`).
- `antigravity/` — generated native Antigravity plugin (no `agents/`, no always-on `rules/`, opt-in root `hooks.json`).
- `pi/` — generated native Pi package (`package.json`, TypeScript extension, agents, Pi-clean skills + `pi-tools.md`, Pi-schema `models.json`).
- `configs/` — generated Tier A & Tier B override sheets for Claude Code, Antigravity, and Pi (`session hook: off` by default).
- `forks.json` & `UPSTREAM.md` — explicit policy-fork ledger and upstream tracking (`v0.9.177`).

After editing `models.json` or anything under `shared/`, rebuild and validate:

```sh
python3 scripts/build.py
python3 scripts/validate.py
```

## First-Week Rollout Checklist

1. Review `configs/claude/pstack-models.tier-a.md` and `configs/antigravity/pstack-models.tier-a.md`.
2. Run `./scripts/install.sh --all --tier a --dry-run`, then `./scripts/install.sh --all --tier a`.
3. In any session where you want pstack rigor, opt in with `/poteto-mode` (or ask to use `poteto-mode` in Antigravity). Normal sessions stay untouched.
4. Run `/create-verification-skill` once on your primary repository and audit its generated `Doctor` and `Drive` scripts so future PRs prove behavior via one deterministic command.
5. Run `/correct` monthly to migrate recurring agent mistakes out of markdown rules and into types, linters, and tests.
