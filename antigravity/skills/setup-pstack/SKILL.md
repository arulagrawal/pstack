---
name: setup-pstack
description: Configure which models pstack uses per role. Detects available models and writes the current runtime's override sheet. Use for /setup-pstack, "configure pstack models", changing pstack's model choices, or turning the SessionStart hook on or off.
---

# Setup pstack

On Antigravity, read the [platform mapping](../poteto-mode/references/agy-tools.md), including its per-skill notes, before following this skill.

Write the current runtime's per-role model override sheet. Each pstack skill names a default model inline; the override sheet adapts those defaults to the models you actually have access to.

On any runtime other than Claude Code, read [Other runtimes](references/runtimes.md) first. Its table gives the sheet path, how the sheet loads, and how to list models, and your runtime's section says which steps change. The rest of this file describes Claude Code.

On Claude Code the config directory is `$CLAUDE_CONFIG_DIR` when that variable is set and `~/.claude` otherwise. This skill calls it `<config>`, and the user sheet is `<config>/pstack-models.md`. A project sheet, `.claude/pstack-models.md` at the repository root (`git rev-parse --show-toplevel`; outside a repository, the directory Claude Code starts in), replaces the user sheet in that project. Because this fork is **opt-in per session**, it does **not** edit `<config>/CLAUDE.md` and defaults `session hook: off` — `poteto-mode` reads `<config>/pstack-models.md` on demand only when you invoke it in a session.

## Steps

### 1. Detect available models

Enumerate the model names the `Agent` tool's `model` parameter accepts in this session. That is the dependable source. On Claude Code they are the family names listed in [Models](#models) below, each running that family's current model, and a full model ID is rejected. The default panel is listed there too. The panel is chosen for cross-family diversity. Ask the user to confirm or paste any additional slugs they want available. Never write a real slug you have not confirmed is available. The aliases `inherit-parent` and `auto` are always valid even though they are not detected slugs. Both mean the role runs on the parent session's model, which the `Agent` call expresses by omitting `model`.

### 2. Load current state

On Claude Code, first ask whether to configure the user sheet, for every project, or the project sheet, for this repository on any machine. The rest of the steps use the chosen sheet.

The default role-to-model mapping is the **Tier A Balanced Frontier** budget configuration shown in step 6 (zero `fable`, zero `-fast`, `default effort: medium`, 2-arm `arena`, 1-seat manual `interrogate`). Offer **Tier B Aggressive Quota-Saver** (`bug-fix`, `perf-issue`, and `hillclimb` on `sonnet @medium`, escalating to `opus` only after 2 failed fixes) as an option for tighter rolling subscription windows. If the current runtime's sheet already exists, read it and treat its values as the current choices. Otherwise start from Tier A defaults. Drop retired roles (`how critics`, `architect runners`, `reflect tooling`, `why investigators`). Replace any full `claude-*` model ID with its family alias (`opus`, `sonnet`, `haiku`) and strip any `-fast` suffix.

### 3. Map and confirm

Show every role with its current model, marking any real slug not in the detected set as needing a choice. Also list each line step 2 dropped or rewrote. Ask whether to accept as-is or change specific roles, offering the detected models plus `inherit-parent` and `auto` as the options. Prefer `AskUserQuestion` over free text. For panel roles (arena runners, interrogate reviewers) the value is a list, and one subagent runs per entry, alias entries included, so the list length sets the count. `arena cross-judge pool` is also a list, but Arena runs one judge. It tries only values from a family other than the parent's, in list order, so order it by preference. An `inherit-parent` or `auto` value never judges. `swarm workers` is the default model for every worker unless a race or comparison assigns another model per arm.

Then ask for the default reasoning effort, the `default effort` line. It is `session`, which keeps the parent session's effort, or one of the levels in [Models](#models). Start from the default listed there. Every role value without a suffix runs at it. Then ask whether any role should run at another level. A role value may carry one after its slug, as in `<slug> @xhigh`; panel entries take their own, as in `<slug> @xhigh, <slug> @max`. Each level is passed as the dispatch's effort, so the choice holds without changing the session. Leave the suffix off for the default effort.

### 4. Choose whether the session hook routes tasks

By default this fork is **opt-in per session** (`session hook: off`): the `SessionStart` hook emits nothing (`""` on Claude Code, `{}` on Antigravity), so non-pstack sessions have zero prompt overhead and you invoke `/poteto-mode` only in sessions where you want it. Ask whether to keep `session hook: off` (default) or opt into automatic routing (`session hook: on`). Setting `PSTACK_SESSION_HOOK=off` in the environment always keeps the hook off over the sheet.

### 5. Validate

Every real slug written must be in the detected set. `inherit-parent` and `auto` always pass. Validate the slug without any `@<level>` suffix, and the level against the effort levels in [Models](#models). The `default effort` value is one of those levels or `session`. If a chosen real slug or level is not available, stop and ask again.

### 6. Write the override sheet

Write the current runtime's sheet with the shape below. Overwrite the whole file so re-runs stay idempotent. A project sheet also gets this line under its heading, so a session that loads both sheets knows which one counts: `This project's sheet. In this repository it replaces the user's pstack-models.md; ignore that sheet's lines.`

```markdown
# pstack model configuration (Tier A — Balanced Frontier, no -fast, no fable)

Per-role model overrides for budget-streamlined pstack skills ($40-60/mo subscriptions). Never toggle `/fast` or append `-fast`. Delete a line to fall back to the skill default. `panel vendors: any` allows single-entry manual review/judge roles to pass sheet validation cleanly.

feature, refactoring: sonnet @medium
bug-fix: opus @medium
perf-issue: opus @medium
hillclimb: opus @medium
judgment and prose: sonnet @medium
strongest judgment: opus @high
arena runners: opus @medium, sonnet @high
arena cross-judge pool: sonnet @medium
swarm workers: haiku @low
interrogate reviewers: sonnet @medium
thermos reviewers: sonnet @medium
no-comments reviewer: sonnet @low

panel vendors: any
default effort: medium
session hook: off
```

### 7. Wire it in

No `CLAUDE.md` or always-on rule edits are needed for opt-in per-session usage: `poteto-mode` reads `<config>/pstack-models.md` on Claude Code (and `poteto-mode/references/active-models.md` on Antigravity) on demand when you invoke it. Only add `@<config>/pstack-models.md` to `CLAUDE.md` if the user explicitly asks for always-on loading.

### 8. Confirm

Tell the user where the override was written, that pstack stays opt-in per session (`CLAUDE.md` untouched, no always-on rules), and whether `session hook` is `off` (default) or `on` (noting if `PSTACK_SESSION_HOOK=off` overrides the sheet). Re-running this skill updates the override sheet.

### 9. Offer a verification skill (optional)

Check whether the project has a way to drive the real app for proof (a project `verify` or `verify-*` skill, or an existing harness). If not, offer once: "want a project-local verification skill, so agents can drive the app the way a user does and prove changes work? I can generate one with /create-verification-skill." On yes, invoke [`/create-verification-skill`](../create-verification-skill/SKILL.md). On no, move on without pushing.

### 10. Offer a formal verification skill (optional)

Check whether the project already has a formal verification skill (a project skill that runs a model checker, a proof, or another verifier against the code). If not, offer once: "want a formal verification skill, so agents can prove a key property of your code holds in every case in scope, not only the cases tests reach? I can generate one with /create-formal-verification-skill." On yes, invoke [`/create-formal-verification-skill`](../create-formal-verification-skill/SKILL.md). On no, move on without pushing.

## Models

Stamped from `models.json` (`python3 scripts/build.py`). Antigravity Tier A Balanced Frontier defaults:

- `invoke_subagent` `Model` values: `inherit`, `pro`, `flash`, `flash_lite`
- Parity bands: `pro` = Gemini 4 Neon (High) (`opus @medium`+), `flash` = Gemini 4 Neon (Low) (`sonnet @medium`), `flash_lite` = Gemini 4 Hydrogen (Medium) (below `sonnet @medium`)
- Default gated arena runners (Tier 3 only): `pro` (Gemini 4 Neon (High)), `flash` (Gemini 4 Neon (Low))
