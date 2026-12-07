---
name: thermos
description: "Launch both thermo-nuclear review subagents in parallel, then synthesize their findings. Use for thermos, double thermo review, or combined bug/security and code-quality branch audits."
---

# Thermos

On Antigravity, read the [platform mapping](../poteto-mode/references/agy-tools.md), including its per-skill notes, before following this skill.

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

Antigravity role defaults stamped from `models.json` (Tier A Balanced Frontier). `~/.gemini/config/pstack-models.md` overrides each at runtime via the `SessionStart` hook.

- thermos reviewers: `flash` (Gemini 4 Neon (Low))

## Antigravity 3-band model parity

Antigravity's `invoke_subagent` `Model` parameter accepts only `inherit`, `pro`, `flash`, and `flash_lite` (no effort parameter). This fork maps roles across three parity bands:

- **Gemini 4 Neon (High)** ↔ Claude `opus @medium`+ → `pro`
- **Gemini 4 Neon (Low)** ↔ Claude `sonnet @medium` → `flash`
- **Gemini 4 Hydrogen (Medium)** ↔ below `sonnet @medium` (`sonnet @low`, `haiku @low`) → `flash_lite`

Pick the matching session model with `/model` for single-thread (`<8`-file) work; `SessionStart` injects saved role tiers from `~/.gemini/config/pstack-models.md` for subagent calls.
