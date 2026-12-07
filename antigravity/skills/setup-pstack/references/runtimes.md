# Supported runtimes (Claude Code & Antigravity)

This budget-streamlined fork targets **Claude Code** and **Antigravity (`agy`)** and is **opt-in per session** by default (`session hook: off`, no `CLAUDE.md` edits, no always-on Antigravity `rules/`). Role labels are identical across both runtimes; what differs is the sheet path, how it loads on demand, and the accepted model values.

| Runtime | Sheet | On-Demand Load (Opt-In) | Accepted Models | Notes |
| --- | --- | --- | --- | --- |
| Claude Code | `<config>/pstack-models.md` (or `.claude/pstack-models.md` at repo root) | `poteto-mode` reads the sheet on demand when invoked in a session (`CLAUDE.md` is untouched; `session hook: off` by default). | Family aliases (`opus`, `sonnet`, `haiku`) + `@effort` (`low`, `medium`, `high`, `xhigh`, `max`). Never `-fast` or `fable`. | `default effort: medium`; `panel vendors: any`. |
| Antigravity (`agy`) | `~/.gemini/config/pstack-models.md` + plugin `poteto-mode/references/active-models.md` | `poteto-mode` reads `references/active-models.md` on demand when invoked (`session hook: off` emits `{}`; no always-on rules). | `invoke_subagent` `Model` enum: `pro` (Neon High), `flash` (Neon Low), `flash_lite` (Hydrogen Medium), `inherit`. | Omits plugin agents directory (avoids 4x custom-agent quota billing). |

## Antigravity

- **Steps 2, 6, and 7 (opt-in & protected path).** `~/.gemini/config/pstack-models.md` sits behind Antigravity's system protection boundary, so agent file tools may be blocked from reading or writing it directly. For opt-in per-session usage (`session hook: off`), `install.sh` also places the active tier sheet at `poteto-mode/references/active-models.md` inside the plugin's skill tree so `read_file` can read it on demand when you invoke `poteto-mode`. When writing `~/.gemini/config/pstack-models.md` is blocked, print the exact sheet path and contents (or instruct the user to run `./scripts/install.sh --antigravity --tier a|b`). Keep comments on standalone `#` lines — never put inline `#` comments on `role: value` lines.
- **Steps 3 and 5 (3-band parity, no effort suffix).** `invoke_subagent` takes a `Model` tier enum (`inherit`, `flash_lite`, `flash`, `pro`) and no effort parameter. Skip effort questions in step 3 and omit `default effort` / `@level` suffixes. Use the 3-band parity mapping:
  - **Gemini 4 Neon (High)** ↔ Claude `opus @medium`+ → `pro` (`bug-fix`, `perf-issue`, `hillclimb`, `strongest judgment`, `arena` seat 1)
  - **Gemini 4 Neon (Low)** ↔ Claude `sonnet @medium` → `flash` (`feature, refactoring`, `judgment and prose`, `thermos reviewers`, `interrogate reviewers`, `arena` seat 2 & judge)
  - **Gemini 4 Hydrogen (Medium)** ↔ below `sonnet @medium` → `flash_lite` (`swarm workers`, `no-comments reviewer`, Tier 0 trivial work)
