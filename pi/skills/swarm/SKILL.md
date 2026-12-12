---
name: swarm
description: "Fan out N parallel workers, drain them, and return one report. Use for /swarm, 'swarm this', or parallel coverage, races, gauntlets, and exploration."
---

# Swarm

> **Panel gate (read-only audits only):** Never use `/swarm` to verify a PR or branch (use 1 sequential worker + the project's deterministic `verify` script instead). Restrict default `/swarm` fan-out to read-only multi-package audits or exploration using the `swarm workers` line in `pstack-models.md` (default: `haiku @low` on Claude / `flash_lite` on Antigravity). Require explicit user approval before fanning out file-writing workers.

## Start

Open a todolist with one entry per phase before launching anything.

1. Frame
2. Fan out
3. Aggregate
4. Report

## Phase A: Frame

1. State the done predicate and the artifact or report the swarm must return.
2. Choose the shape. Partition into slices, race N workers on identical briefs, or mix both. For a race or mixed shape, declare `first pass`, `rank all`, or `best-of` before spawning.
3. Pick the worker model from the `swarm workers` line in `pstack-models.md`. If the sheet or that line is missing, use the default in [Models](#models). For `auto` or `inherit-parent`, omit `model` so the workers run on the parent model. If the `Agent` tool rejects a slug, use the default and say so. If it rejects the default, use the closest valid slug of the same family from its error message. For a model race, name each arm's model up front. Pick each subagent's reasoning level for the job, per the Subagents section of the **poteto-mode** skill.
4. Give each worker its own writable output when it writes. When workers verify or measure commits, each brief names the exact SHAs. A measurement brief also names the method (sample count, what one sample is, order). The worker records both in its result.

## Phase B: Fan out

Spawn all N workers in one message with `subagent_type: "general-purpose"`, `run_in_background: true`, and the step 3 model, left unset for `auto` or `inherit-parent`. Claude Code subagents all run on this machine, so isolation comes from the worktree or output directory assigned in Phase A, not from a remote environment.

When a worker must start from a non-default branch, check that branch out in the worker's own worktree and name the worktree path in its brief.

Every brief stands alone. Include the goal, scope, exact slice or race arm, how to verify, and what to report. Reports use `PASS`, `ISSUES`, or `BLOCKED` with evidence. A worker that can prove a defect reports `ISSUES` and lists every issue it can prove, not only the first.

If a worker drops out, proceed with N-1 and note it.

## Phase C: Aggregate

Read the terminal results. Drop a result that does not record the SHAs and method its brief names, and respawn that worker once. After a second miss, record a gap. A gap does not count as a pass. For coverage, every required slice needs a result. For a race, apply the selection rule declared up front. Use first pass, rank all, or best-of. Do not paste raw worker dumps.

## Phase D: Report

Return one consolidated in-chat report with a result table, issue one-liners, gaps or dropouts, and the race rule when used.

## Models

Pi role defaults stamped from `models.json` (Tier A Balanced Frontier; edit `models.json` and rerun `python3 scripts/build.py`). A matching line in `${PI_CODING_AGENT_DIR:-~/.pi/agent}/pstack-models.md` (or `.claude/pstack-models.md` at the repo root) overrides each at runtime; remap family aliases with `pi models:`.

- swarm workers: `haiku @low`

## Reasoning effort

A role value in `pstack-models.md` may carry a reasoning effort after its model, as in `opus @medium`. Valid Pi levels (passed via `--thinking`): `low`, `medium`, `high`, `xhigh`, `max`. Values without `@` inherit `default effort` (Tier A default: `medium`). Cap everyday work at `medium`; escalate to `high` strictly for stubborn bugs (after 2 failed fixes) or approved Tier 3 one-way doors. Never append `-fast` or default to `fable`, `xhigh`, or `max`. Use the [Pi dispatch mapping](../poteto-mode/references/pi-tools.md#subagent-policy) for `subagent` model and effort. Only pstack's fallback `agent` takes the alias and a separate `effort`.
