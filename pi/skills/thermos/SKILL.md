---
name: thermos
description: "Launch both thermo-nuclear review subagents in parallel, then synthesize their findings. Use for thermos, double thermo review, or combined bug/security and code-quality branch audits."
---

# Thermos

Run the two thermo review passes as async background subagents in parallel, then synthesize their results.

## Workflow

1. Determine the review scope from the user request, PR, current branch, or relevant changed files.
2. Gather the diff and any file/context excerpts needed for reviewers to evaluate the change without guessing.
3. Launch both subagents in the same message with `run_in_background: true`:
   - `subagent_type: "pstack:thermo-nuclear-review-subagent"` for bugs, breakages, security, devex regressions, feature-flag leaks, and other branch-audit risks.
   - `subagent_type: "pstack:thermo-nuclear-code-quality-review-subagent"` for maintainability, structure, file-size growth, spaghetti, abstractions, and codebase-health risks.

   Set `model` on both to the `thermos reviewers` line in `pstack-models.md`, or to the default in [Models](#models) if the sheet or that line is missing. Leave `model` unset when the value is `auto` or `inherit-parent`. If the `Agent` tool rejects a slug, use the default and say so. If it rejects the default, use the closest valid slug of the same family from its error message. Pick each subagent's reasoning level for the job, per the Subagents section of the **poteto-mode** skill.
4. Pass each subagent the same scoped diff/file context and ask it to return prioritized findings with file references and evidence.
5. After both finish, synthesize the results with findings first, deduplicated across reviewers. Weight overlapping findings more heavily, resolve disagreements with your own judgment, and keep summaries brief.

If individual background summaries are already visible to the user, do not restate them wholesale. Surface the unified verdict, the highest-signal findings, and any remaining uncertainty.

## Models

Pi role defaults stamped from `models.json` (Tier A Balanced Frontier; edit `models.json` and rerun `python3 scripts/build.py`). A matching line in `${PI_CODING_AGENT_DIR:-~/.pi/agent}/pstack-models.md` (or `.claude/pstack-models.md` at the repo root) overrides each at runtime; remap family aliases with `pi models:`.

- thermos reviewers: `sonnet @medium`

## Reasoning effort

A role value in `pstack-models.md` may carry a reasoning effort after its model, as in `opus @medium`. Valid Pi levels (passed via `--thinking`): `low`, `medium`, `high`, `xhigh`, `max`. Values without `@` inherit `default effort` (Tier A default: `medium`). Cap everyday work at `medium`; escalate to `high` strictly for stubborn bugs (after 2 failed fixes) or approved Tier 3 one-way doors. Never append `-fast` or default to `fable`, `xhigh`, or `max`. Use the [Pi dispatch mapping](../poteto-mode/references/pi-tools.md#subagent-policy) for `subagent` model and effort. Only pstack's fallback `agent` takes the alias and a separate `effort`.
