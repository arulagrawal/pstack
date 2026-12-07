### Feature

**You own the design. Plan, review, verify.** Stay single-threaded for `<8` files in one subsystem; delegate implementation on larger cross-boundary features (`>=8` files). Stay in the lead.

1. Trace the affected subsystem.
2. `architect` for the shape.
3. Write the throughput checkpoint as four todo items. A dimension that genuinely does not apply (single file, no fan-out) keeps its item with `n/a: <reason>` rather than being dropped:
   - **Blocking first steps.** Gates run before fan-out.
   - **Independent workstreams.** Disjoint files, services, or layers parallelize. Shared writes serialize.
   - **Shared mutable state.** Default to splitting the target (the **separate-before-serializing-shared-state** principle skill). Serialize only for real invariants.
   - **Smallest safe decomposition.** If one worker is best, name why.
4. **Implement (single-thread default vs. warm delegate):**
   - **Single-thread default (`<8` files in one subsystem):** Execute implementation directly in the warm parent thread to preserve prompt cache (state the single-worker justification in step 3's `Smallest safe decomposition` item). Name the data shape and organizing structure per **principle-model-the-domain** before writing logic, keep edits surgical, and perform a clean self-audit of the diff before verification.
   - **Cross-boundary delegation (`>=8` files or multi-subsystem):** Delegate code-writing to a warm subagent using your configured feature model (default `sonnet @medium` on Claude / `flash` on Antigravity) with a specific scope (file paths, named data shape and organizing structure per **principle-model-the-domain**, and success criteria). **Give every file-writing delegate its own worktree** (spawn with `isolation: "worktree"` on Claude or `Workspace: "share"` on Antigravity, or `git worktree add <path> -b <delegate-branch> HEAD` when building on unmerged commits), and do not write files or run a suite in a worktree a delegate still holds. If a check fails, **resume** that warm delegate for fix rounds 1 and 2 (under ~120k tokens) instead of spawning cold; spawn fresh only on context overflow or after 2 failed fixes (then apply `principle-attack-the-premise`).
   - **Panel gating:** Do NOT automatically escalate to **arena** just because multiple shapes exist — produce 2 concise sketches in step 2 (`architect`) and pick the cleaner boundary. Invoke 2-arm **arena** ONLY when the user explicitly approves a Tier 3 one-way-door decision. Port shared-primitive improvements to all consumers and verify each. Commit liberally.
5. Verify deterministically on the matching surface first (local linters, typecheckers, tests, and the project `verify` script). "Inconclusive" or wrong-surface is not a pass. Flag it. Run deterministic checks before spending LLM tokens on `/deslop`, `/unslop`, or `/no-comments`.
6. Rebase into small, ordered commits. Stack follow-ups.
   Use the **sequence-verifiable-units** principle skill, building, verifying, and committing each small unit before the next.
7. Run a single-pass self-audit of the full diff against the goal and invariants. Never auto-invoke `interrogate`; run `/interrogate` only if the user explicitly requests it.
8. Run **Opening a PR**.

Code-coupled work (one feature, one migration) goes to a single warm thread or single owner with the checkpoint inline. Parent-level fan-out is strictly for read-only independent slices (multi-package audits on `haiku @low` / `flash_lite`) or user-approved Tier 3 experiments. Rewrite the checkpoint at phase boundaries.

**Reply:** what you built, what you chose and why, the throughput checkpoint, open decisions. Tables for design alternatives.
