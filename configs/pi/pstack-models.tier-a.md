# pstack model configuration (Pi) — Tier A — Balanced Frontier (Default, $40-60/mo subscriptions)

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
