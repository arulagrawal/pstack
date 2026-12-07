# Supported runtimes (Claude Code, Antigravity & Pi)

This budget-streamlined fork targets **Claude Code**, **Antigravity (`agy`)**, and **Pi (`pi`)**, and is **opt-in per session** by default (`session hook: off`, no `CLAUDE.md` edits, no always-on Antigravity `rules/`). Role labels are identical across all three runtimes; what differs is the sheet path, how it loads, and the accepted model values.

| Runtime | Sheet | On-Demand Load (Opt-In) | Accepted Models | Notes |
| --- | --- | --- | --- | --- |
| Claude Code | `<config>/pstack-models.md` (or `.claude/pstack-models.md` at repo root) | `poteto-mode` reads the sheet on demand when invoked in a session (`CLAUDE.md` is untouched; `session hook: off` by default). | Family aliases (`opus`, `sonnet`, `haiku`) + `@effort` (`low`, `medium`, `high`, `xhigh`, `max`). Never `-fast` or `fable`. | `default effort: medium`; `panel vendors: any`. |
| Antigravity (`agy`) | `~/.gemini/config/pstack-models.md` + plugin `poteto-mode/references/active-models.md` | `poteto-mode` reads `references/active-models.md` on demand when invoked (`session hook: off` emits `{}`; no always-on rules). | `invoke_subagent` `Model` enum: `pro` (Neon High), `flash` (Neon Low), `flash_lite` (Hydrogen Medium), `inherit`. | Omits plugin agents directory (avoids 4x custom-agent quota billing). |
| Pi (`pi`) | `${PI_CODING_AGENT_DIR:-~/.pi/agent}/pstack-models.md` (or `.claude/pstack-models.md` at repo root) | Read by the pstack Pi extension (model rows and `session hook: off` both; no include line). | Family aliases (`opus`, `sonnet`, `haiku`) remappable via `pi models: alias=provider/id`, or full `provider/id`, plus `@effort`. Never `-fast` or `fable`. | List models with `pi --list-models`; supports `pi ask tool: off`, `pi agent tools: off`, and `pi agent host: hc|t3|orca|rex`. |

## Pi

- **Step 1 (detect models).** List configured models with `pi --list-models`. Keep the Claude family aliases (`opus`, `sonnet`, `haiku`) in role rows and remap them with a `pi models: opus=<provider/id>, sonnet=<provider/id>, haiku=<provider/id>` line when the session's provider is not `anthropic`, `openai`, or `openai-codex` (or when you want custom provider/model IDs). Never assign `fable` or `-fast`.
- **Step 2 (load current state).** Ask whether to configure the user sheet (`${PI_CODING_AGENT_DIR:-~/.pi/agent}/pstack-models.md`) or the project sheet (`.claude/pstack-models.md` at the repo root, shared with Claude Code). A project sheet replaces the user sheet completely, including `pi models:`, so include `pi models:` in the project sheet if Pi needs one.
- **Step 4 (session hook & Pi extension options).** The pstack Pi extension reads `session hook: off` (default opt-in: drops the automatic routing mandate) vs `session hook: on` (injects the mandate on every agent start). If another Pi extension already registers `ask_user_question`, add `pi ask tool: off`; if delegating through another subagent extension (e.g. `pi-subagents`), add `pi agent tools: off`. To launch subagents in interactive host terminals, add `pi agent host: hc`, `t3`, `orca`, or `rex`.
- **Step 7 (wire it in).** No `AGENTS.md` or `CLAUDE.md` include line is needed — the pstack Pi extension reads the sheet directly.

## Antigravity

- **Steps 2, 6, and 7 (opt-in & protected path).** `~/.gemini/config/pstack-models.md` sits behind Antigravity's system protection boundary, so agent file tools may be blocked from reading or writing it directly. For opt-in per-session usage (`session hook: off`), `install.sh` also places the active tier sheet at `poteto-mode/references/active-models.md` inside the plugin's skill tree so `read_file` can read it on demand when you invoke `poteto-mode`. When writing `~/.gemini/config/pstack-models.md` is blocked, print the exact sheet path and contents (or instruct the user to run `./scripts/install.sh --antigravity --tier a|b`). Keep comments on standalone `#` lines — never put inline `#` comments on `role: value` lines.
- **Steps 3 and 5 (3-band parity, no effort suffix).** `invoke_subagent` takes a `Model` tier enum (`inherit`, `flash_lite`, `flash`, `pro`) and no effort parameter. Skip effort questions in step 3 and omit `default effort` / `@level` suffixes. Use the 3-band parity mapping:
  - **Gemini 4 Neon (High)** ↔ Claude `opus @medium`+ → `pro` (`bug-fix`, `perf-issue`, `hillclimb`, `strongest judgment`, `arena` seat 1)
  - **Gemini 4 Neon (Low)** ↔ Claude `sonnet @medium` → `flash` (`feature, refactoring`, `judgment and prose`, `thermos reviewers`, `interrogate reviewers`, `arena` seat 2 & judge)
  - **Gemini 4 Hydrogen (Medium)** ↔ below `sonnet @medium` → `flash_lite` (`swarm workers`, `no-comments reviewer`, Tier 0 trivial work)
