# pstack model configuration — Tier B — Aggressive Quota-Saver (Best for $20 Pro / tight rolling windows)

Per-role model overrides for opt-in, budget-streamlined Claude Code pstack ($40-60/mo subscriptions).
Never toggle `/fast` or append `-fast` (fast mode bypasses included subscription quotas and doubles API rates).
Never default to `fable`. Delete any line to fall back to the skill default.
`panel vendors: any` allows single-entry manual review/judge roles to pass sheet validation cleanly.
`session hook: off` keeps pstack strictly opt-in per session (invoke `/poteto-mode` when you want it; change to `on` for automatic session-start routing).

feature, refactoring: sonnet @medium
bug-fix: sonnet @medium
perf-issue: sonnet @medium
hillclimb: sonnet @medium
judgment and prose: sonnet @medium
strongest judgment: opus @medium
arena runners: opus @medium, sonnet @medium
arena cross-judge pool: sonnet @medium
swarm workers: haiku @low
interrogate reviewers: sonnet @medium
thermos reviewers: sonnet @medium
no-comments reviewer: haiku @low

panel vendors: any
default effort: medium
session hook: off
