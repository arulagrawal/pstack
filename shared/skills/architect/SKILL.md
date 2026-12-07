---
name: architect
description: "Sketch types, signatures, and module structure before code, then stay in the loop while implementation fills in. Use for /architect, 'architect this', 'design this', or non-trivial work where jumping to code would lock in the wrong shape."
---

# Architect

On Antigravity, read the [platform mapping](../poteto-mode/references/agy-tools.md), including its per-skill notes, before following this skill.

Before writing code, trace every system the change touches, then sketch two competing shapes concisely in a single turn on the lead model (types, signatures, module boundaries) and pick the one where each piece of state has one owner, each task has one way to do it, and callers need to know least. Redesign instead of patching if workarounds repeat.

**Budget gate:** Do NOT automatically escalate to the **arena** skill. Produce both sketches yourself in one turn. Escalate to a 2-arm **arena** ONLY when the user explicitly approves it for a Tier 3 one-way-door decision (database schema, public SDK/API contract, cache keys, or concurrency/payment protocol).

Before closing each implementation unit or handing its contract to the next worker, compare accepted deviations with the saved sketch and rationale. Once the owner or review process accepts a change, update the affected parts of the sketch and record who accepted it. Keep unaccepted changes and unresolved disagreements visible, and never edit the sketch merely to justify what was implemented.
