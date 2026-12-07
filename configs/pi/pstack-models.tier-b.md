# pstack model configuration (Pi) — Tier B — Aggressive Quota-Saver (Best for $20 Pro / tight rolling windows)

Per-role model overrides for opt-in, budget-streamlined Pi pstack ($40-60/mo subscriptions).
Never toggle `/fast` or append `-fast`. Never default to `fable`.
Delete any line to fall back to the skill default.
`panel vendors: any` allows single-entry manual review/judge roles to pass sheet validation cleanly.
`session hook: off` keeps pstack strictly opt-in per session (the Pi extension drops the automatic routing mandate until you invoke `/skill:poteto-mode`; change to `on` for automatic routing).

# Optional Pi extension settings (uncomment as needed):
# pi models: opus=<provider/id>, sonnet=<provider/id>, haiku=<provider/id>
# pi ask tool: off
# pi agent tools: off
# pi agent host: hc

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
