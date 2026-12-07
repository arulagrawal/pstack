---
name: arena
description: "Spawn N parallel candidates at the same task, pick a base, graft the strongest parts of the losers into it. Use for /arena, 'arena this', 'throw it in the arena', or when one attempt at a non-trivial artifact would lock in the wrong shape."
---

# Arena

On Antigravity, read the [platform mapping](../poteto-mode/references/agy-tools.md), including its per-skill notes, before following this skill.

> **Budget Gate (Tier 3 One-Way Doors Only):** Never invoke `/arena` automatically from `/architect` or a playbook. Require explicit user approval and reserve `/arena` strictly for irreversible one-way-door decisions (database schema, public SDK/API contract, cache keys, distributed concurrency/payment protocol). Cap default runners at **2** (no `fable`, no 4-arm fan-out). Parent or human judges by default (skip Phase C cross-judge unless requested).

Open a todolist with one entry per phase (Frame, Fan out, Pick, Graft, Verify; add Cross-judge only if requested) before launching anything.

## Phase A: Frame

Every candidate gets the same prompt, so the prompt is the contract.

1. State the artifact each candidate is producing.
2. Derive the rubric, 3-6 concrete gradeable criteria for what success looks like on *this* task. It is the picker's tool in Phase D. Candidates only see the task.
3. Pick the runners from the `arena runners` line in `pstack-models.md`, or from [Models](#models) when the sheet has no such line. An `auto` or `inherit-parent` entry is the parent model, so omit `model` and spawn `general-purpose`. If the `Agent` tool rejects a slug, use the nearest valid slug of the same family or drop the seat, keep at least two runners, and say so. Families go by model name, such as Opus, Fable, or Sonnet. Spawn more for multiple design directions, and repeat one model when the work is generation-bound, not judgment-sensitive. Pick each subagent's reasoning level per the Subagents section of the **poteto-mode** skill.
4. Give each candidate its own output location (a git worktree where possible, otherwise `/tmp/arena-<slug>/candidate-<n>/`), per the **separate-before-serializing-shared-state** principle skill.

## Phase B: Fan out

Spawn all N subagents in one message with `run_in_background: true`, each with the task, the path to the shared grounding, its own output path, and instructions to produce the artifact and a short rationale naming the alternatives it considered and what it rejected.

If a candidate produces no output, proceed with N-1 and note the dropout.

## Phase C: Cross-judge (opt-in only)

By default, **skip Phase C** and score the 2 candidates directly in the parent thread (or hand the rubric table to the user to judge) to save an extra subagent call. Run a separate readonly cross-judge ONLY when the user explicitly requests one, using the `arena cross-judge pool` line in `pstack-models.md` (or [Models](#models)). If a cross-judge runs, prefer a family other than the parent's; skip if unavailable and report it.

## Phase D: Pick a base

Read every candidate end to end before picking. Score each against the rubric criterion by criterion, not on holistic feel, and compare with the cross-judge when Phase C ran one. Agreement on the base confirms the pick. Disagreement means one of you is biased or the rubric was ambiguous. Read both rationales before deciding.

Pick the base a future maintainer can extend most easily without breaking invariants. When two feel tied, prefer the cleaner boundary or smaller API, per the Laziness Protocol.

## Phase E: Graft

Walk each losing candidate once more for what is worth porting into the base, usually one or two things per candidate, not most of it. Fold each graft in by hand, per the **redesign-from-first-principles** principle skill, so the result stays coherent under one mental model. Don't paste mechanically.

If the candidates converge on one shape, that is strong agreement. Note it and ship the consensus shape. No graft is needed. If they wildly diverge, Phase A was under-specified. Reframe and re-run rather than averaging the divergence.

## Phase F: Verify

Verify the synthesized artifact like any other output, per the **prove-it-works** principle skill. If verification finds a problem the arena missed, either Phase A was wrong (re-frame and re-run) or a candidate caught it and you missed the graft (go back to Phase E). Don't paper over it.

## Outputs

One synthesized artifact, with a short synthesis note alongside naming the base and why, the cross-judge's verdict or that Phase C skipped the judge, each graft with its source candidate, what was rejected and why, any convergence or dropouts, and the verification result.

## Models

Antigravity role defaults stamped from `models.json` (Tier A Balanced Frontier). `~/.gemini/config/pstack-models.md` overrides each at runtime via the `SessionStart` hook.

- arena runners: `pro` (Gemini 4 Neon (High)), `flash` (Gemini 4 Neon (Low))
- arena cross-judge pool: `flash` (Gemini 4 Neon (Low))

## Antigravity 3-band model parity

Antigravity's `invoke_subagent` `Model` parameter accepts only `inherit`, `pro`, `flash`, and `flash_lite` (no effort parameter). This fork maps roles across three parity bands:

- **Gemini 4 Neon (High)** ↔ Claude `opus @medium`+ → `pro`
- **Gemini 4 Neon (Low)** ↔ Claude `sonnet @medium` → `flash`
- **Gemini 4 Hydrogen (Medium)** ↔ below `sonnet @medium` (`sonnet @low`, `haiku @low`) → `flash_lite`

Pick the matching session model with `/model` for single-thread (`<8`-file) work; `SessionStart` injects saved role tiers from `~/.gemini/config/pstack-models.md` for subagent calls.
