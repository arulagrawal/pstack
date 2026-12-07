# pstack model configuration (Antigravity) — Tier B — Aggressive Quota-Saver (Neon Low default for bug-fix/perf/hillclimb, Neon High for strongest judgment / arena)
#
# 3-band parity between Antigravity and Claude Code:
#   pro        = Gemini 4 Neon (High)       <-> Claude opus @medium / opus @high
#   flash      = Gemini 4 Neon (Low)        <-> Claude sonnet @medium
#   flash_lite = Gemini 4 Hydrogen (Medium) <-> below sonnet @medium (sonnet @low, haiku @low)
#
# IMPORTANT: Keep comments on standalone `#` lines (never inline after a role value),
# because `agy-context.awk` validates the entire value after the colon against:
#   inherit, inherit-parent, auto, pro, flash, flash_lite
# `session hook: off` keeps pstack strictly opt-in per session (0 tokens injected until you invoke `poteto-mode`).
# For single-thread (<8-file) tasks, select the matching session model in `agy` with `/model`.

feature, refactoring: flash
bug-fix: flash
perf-issue: flash
hillclimb: flash
judgment and prose: flash
strongest judgment: pro
arena runners: pro, flash
arena cross-judge pool: flash
swarm workers: flash_lite
interrogate reviewers: flash
thermos reviewers: flash
no-comments reviewer: flash_lite

session hook: off
