---
name: interrogate
description: "Use for \"interrogate\", \"adversarial review\", \"multi-model review\", \"challenge this\", \"stress test this code\", \"find blind spots\", or \"tear this apart\". Adversaries try to break a change or design, and only findings proven by a run survive."
---

# Interrogate

> **Panel gate (manual only):** Never invoke `/interrogate` automatically from `poteto-mode`, `feature.md`, or `bug-fix.md`. Default verification uses deterministic project scripts (`verify`, tests, linters, typecheckers) + a single-pass diff self-audit. Run `/interrogate` ONLY when the user explicitly asks for it, defaulting to **1** focused adversary using the `interrogate reviewers` line in `pstack-models.md` (default: `sonnet @medium` on Claude / `flash` on Antigravity) unless the user requests more seats.

Adversaries try to break a change or a design. A finding survives only when a run proves it. Report the findings. Do not apply fixes.

## Frame

The scope is what the user names. Otherwise it is the branch diff from its merge base with the base branch, through the working tree. State the intent with the **in-your-own-words** skill, from the user's message, the commits, and the PR description. Ask the user when the intent is unclear.

## Fan out

Run Phase A steps 3 and 4 and Phase B of the **arena** skill, with four changes. Read the `interrogate reviewers` line in place of `arena runners`. Copy the scope's uncommitted changes into each worktree. Spawn each adversary as `general-purpose`. In place of the arena task and rationale, give each adversary the scope, the intent, and this brief:

> Break this change. Prove each finding with a run against the real code, such as a failing test, a repro script, or command output that shows the wrong behavior. For a design or plan, run a prototype or probe the current tree. Keep repros in your own worktree. Report each finding with a title, the exact command, the output it printed, and the output the intent requires. Leave out anything you did not run. That covers style, naming, structure, and risks that need a future change to matter. No findings is a valid result.

## Verify

Verify each finding per arena Phase F by rerunning its command. Keep a finding when the output shows the failure and the failure breaks the intent. Drop the rest. Merge findings that share a root cause.

Skip arena Phases C, D, and E. Adversaries find different failures, so the verdict keeps every verified finding, not one adversary's list.

## Output

- **Intent**: the restatement.
- **Findings**: for each verified finding, the command, its output, how it breaks the intent, and the adversaries that found it. Say "no verified findings" when none survive.
- **Dropped**: for each adversary, the count of dropped findings and why.

## Models

Pi role defaults stamped from `models.json` (Tier A Balanced Frontier; edit `models.json` and rerun `python3 scripts/build.py`). A matching line in `${PI_CODING_AGENT_DIR:-~/.pi/agent}/pstack-models.md` (or `.claude/pstack-models.md` at the repo root) overrides each at runtime; remap family aliases with `pi models:`.

- interrogate reviewers: `sonnet @medium`

## Reasoning effort

A role value in `pstack-models.md` may carry a reasoning effort after its model, as in `opus @medium`. Valid Pi levels (passed via `--thinking`): `low`, `medium`, `high`, `xhigh`, `max`. Values without `@` inherit `default effort` (Tier A default: `medium`). Cap everyday work at `medium`; escalate to `high` strictly for stubborn bugs (after 2 failed fixes) or approved Tier 3 one-way doors. Never append `-fast` or default to `fable`, `xhigh`, or `max`. Use the [Pi dispatch mapping](../poteto-mode/references/pi-tools.md#subagent-policy) for `subagent` model and effort. Only pstack's fallback `agent` takes the alias and a separate `effort`.
