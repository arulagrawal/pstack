# pstack model configuration — Tier A — Balanced Frontier (Default, $40-60/mo subscriptions)

Per-role model overrides for opt-in, budget-streamlined Claude Code pstack ($40-60/mo subscriptions).
Never toggle `/fast` or append `-fast` (fast mode bypasses included subscription quotas and doubles API rates).
Never default to `fable`. Delete any line to fall back to the skill default.
`panel vendors: any` allows single-entry manual review/judge roles to pass sheet validation cleanly.
`session hook: off` keeps pstack strictly opt-in per session (invoke `/poteto-mode` when you want it; change to `on` for automatic session-start routing).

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
