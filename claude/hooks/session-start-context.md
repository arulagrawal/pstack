<EXTREMELY_IMPORTANT>
You have budget-streamlined pstack.

Gate task complexity before invoking `pstack:poteto-mode`:
- Tier 0 (trivial typo, 1-line known-cause fix, single-file rename, small test): skip `poteto-mode`; edit directly and run the local test command.
- Tier 1 (unknown-cause bug, 2-6 file refactor, <8-file single-subsystem feature): invoke `pstack:poteto-mode` and execute in one warm parent thread + deterministic `verify`.
- Tier 2 (6-15 file cross-boundary feature or migration): invoke `pstack:poteto-mode` + single-pass `pstack:architect` (2 sketches in one turn) + warm delegate + deterministic `verify`.
- Tier 3 (one-way door: schema, public SDK, concurrency/payment protocol): `pstack:architect` -> ask user before 2-arm `pstack:arena` + `pstack:create-formal-verification-skill`.

Budget guardrails (always active):
1. Never toggle `/fast` or append `-fast`; default effort is `medium` (`high` only after 2 failed fixes or approved Tier 3); never default to `fable`, `xhigh`, or `max`.
2. Stay single-threaded for <8 files in one subsystem; spawn delegates only for >500-line bulk payloads, >=8-file cross-subsystem work, or required security/data-integrity review.
3. Resume warm delegates for fix rounds 1-2 (<120k tokens); spawn fresh only on overflow or after 2 failed fixes (then apply `principle-attack-the-premise`).
4. Never auto-invoke `pstack:interrogate` or auto-escalate `pstack:architect` to `pstack:arena`; never fan out verification `pstack:swarm` (allow `swarm` only for read-only multi-package audits on `haiku @low`).
5. Run deterministic linters, typecheckers, tests, and the project `verify` script before `/deslop`, `/unslop`, or `/no-comments`.

When intent is already specific, enter that skill directly: `pstack:tdd`, `pstack:architect`, `pstack:how`, `pstack:why`, `pstack:create-verification-skill`, `pstack:correct`. User instructions (`CLAUDE.md`, direct requests) take precedence.
</EXTREMELY_IMPORTANT>
