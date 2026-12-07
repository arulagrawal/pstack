# Upstream Tracking

- **Base repository**: [michael-denyer/pstack-claude](https://github.com/michael-denyer/pstack-claude)
- **Original pstack**: Lauren Tan (poteto), [cursor/plugins/pstack](https://github.com/cursor/plugins/tree/main/pstack)
- **Pinned base version**: `0.9.177`
- **Pinned commit SHA**: `12c312016126ccb7243fb2e8103580ffbb1e0dde`
- **License**: MIT (see `LICENSE`, `LICENSE-cursor-team-kit`, `LICENSE-thermos`, `NOTICE.md`)

## Scope of This Fork

This repository narrows `pstack-claude` to **Claude Code**, **Antigravity (`agy`)**, and **Pi (`pi`)** and applies budget-streamlined execution defaults calibrated for a **$40–60/month subscription-first** setup:

- Strips 11 unused harnesses (Codex, GitHub Copilot, Muse, MiniMax Code, Kimi Code CLI, Grok Build, OMP, OpenCode 2, Vibe, DeepSeek Harness, Gemini CLI).
- Replaces 4-runner `fable` panels and `opus`-everywhere defaults with **Tier A Balanced Frontier** defaults (plus an optional **Tier B Aggressive Quota-Saver** profile) in `models.json`.
- Maps Antigravity roles with 3-band parity: **Gemini 4 Neon (High)** (`pro`) ↔ `opus @medium`+, **Gemini 4 Neon (Low)** (`flash`) ↔ `sonnet @medium`, and **Gemini 4 Hydrogen (Medium)** (`flash_lite`) ↔ below `sonnet @medium`.
- Omits `agents/` from the `antigravity/` plugin bundle to prevent Antigravity's 4x custom-agent quota billing (`antigravity-cli#1890`).
- Keeps pstack strictly **opt-in per session** (`session hook: off`, zero `~/.claude/CLAUDE.md` edits, zero always-on Antigravity `rules/`), with the 5 budget guardrails and 4-tier complexity gate baked directly into skills and playbooks. Every deliberate deviation is recorded in [`forks.json`](forks.json).

## Checking Future Upstream Updates

To inspect changes in upstream `pstack-claude` since the pinned commit:

```sh
git clone --filter=blob:none https://github.com/michael-denyer/pstack-claude.git /tmp/pstack-upstream
git -C /tmp/pstack-upstream log --oneline 12c312016126ccb7243fb2e8103580ffbb1e0dde..HEAD -- plugins/pstack/skills plugins/pstack/agents plugins/pstack/hooks
```

Cherry-pick desired skill or playbook updates into `shared/`, preserve the forks listed in `forks.json`, then run:

```sh
python3 scripts/build.py
python3 scripts/validate.py
```
