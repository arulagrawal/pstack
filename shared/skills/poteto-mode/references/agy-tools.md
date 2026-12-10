# Antigravity tool mapping for pstack

The Antigravity CLI (`agy`) loads the native pstack plugin manifest, the skills, and the `SessionStart` hook. Resolve each Claude Code tool, model, and path a pstack skill names here.

## Tool actions

| pstack / Claude action | Antigravity equivalent |
|------------------------|------------------------|
| Read a file | `read_file` |
| Create a file | `write_file` |
| Edit a file | `edit_file` |
| Run a shell command | `run_command` (and `manage_task` to inspect, send input to, or kill background tasks) |
| Search file contents / find files | Run `rg` to search file contents and `rg --files` or `fd` to find files via `run_command` |
| Fetch a URL / search the web | `search_web` or `curl` via `run_command` |
| Invoke a skill (the `Skill` tool, `/command`) | Use `read_file` on the path in the `<skills>` catalog. Read `poteto-mode/SKILL.md` in full: the native loader includes only the first 24,000 bytes of a skill body. |
| Dispatch a subagent (the `Agent`/`Task` tool) | `invoke_subagent` with `TypeName`, `Role`, `Prompt`, `Model`, and `Workspace` |
| Dispatch N parallel subagents in one turn | N `invoke_subagent` calls in one response |
| Wait for a subagent result | End the turn (call no more tools). Antigravity resumes the session automatically when a subagent sends a message or finishes. |
| Continue or steer a subagent (`SendMessage`) | `send_message` with `Recipient` set to the subagent's `conversationId` and `Message` |
| List or stop subagents | `manage_subagents` with `Action: "list"`, `"kill"`, or `"kill_all"` and `ConversationIds` |
| Track tasks (the todolist; `TaskCreate` / `TaskUpdate`, or `TodoWrite` on Claude Code) | `update_steps` with the whole `steps` list, each with a `title` and a `status` (`pending`, `in_progress`, `done`, `skipped`, `failed`); a skipped step keeps its place with status `skipped`. It takes at most 12 steps with titles of 2 to 6 words, so give it that short plan, and keep the uncommitted `todo.md` checklist poteto-mode describes as well (`.audit/<task-slug>.todo.md` when sessions share a checkout), with the playbook steps verbatim and each `skip: <reason>` line. |
| Ask the human a fixed-choice question (`AskUserQuestion`) | `ask_question` with `questions` (`question`, `options`, `is_multi_select`) |
| Schedule a self-paced re-invocation (`ScheduleWakeup`, the `loop` skill) | `schedule` with `DurationSeconds` (one-shot timer) or `CronExpression` (recurring schedule) and `Prompt` |
| Call an MCP tool (`mcp__<server>__<tool>`) | Call the MCP tool directly as declared in the session's tool list |
| Search Claude Code transcripts under `${CLAUDE_CONFIG_DIR:-$HOME/.claude}/projects/` | Read Antigravity transcripts under `~/.gemini/antigravity-cli/brain/<conversation-id>/.system_generated/logs/transcript.jsonl` (or `antigravity` / `antigravity-ide` under `~/.gemini/`). Do not read Claude Code's projects directory. |

## Subagent policy

poteto-mode's Subagents section sets Claude-specific defaults (`subagent_type: "pstack:poteto-agent"`, `run_in_background: true`). On Antigravity:

- **No 4x custom-agent billing:** Antigravity bills custom and plugin agents at 4x the standard Gemini quota rate ([antigravity-cli#1890](https://github.com/google-antigravity/antigravity-cli/issues/1890)), while the default agent and built-in `self` and `research` subagents run at the 1x standard rate. The Antigravity bundle deliberately ships **no `agents/` directory**. Never pass `poteto-agent`, `comment-sicko`, `thermo-nuclear-review-subagent`, `thermo-nuclear-code-quality-review-subagent`, or their `pstack:` forms as `TypeName` or `--agent`.
- **Single-thread default (`<8` files in one subsystem) & warm-worker reuse:** Follow the Complexity gate & delegation section in `poteto-mode/SKILL.md`. Keep `<8`-file single-subsystem work in the parent thread to preserve prompt cache. When a subagent IS spawned and a check fails, continue that warm subagent via `send_message` (using its `conversationId`) for fix rounds 1 and 2 while context stays under ~120k tokens; spawn a fresh subagent only on context overflow or after 2 failed fixes (with `principle-attack-the-premise`).
- `pstack:poteto-agent` and `general-purpose` map to `TypeName: "self"` when the subagent writes files, runs commands, or uses MCP tools, and to `TypeName: "research"` for read-only work that needs no shell, network, or MCP access. Give each `poteto-mode` delegate the installed path to `poteto-mode/SKILL.md` from `<skills>` with `~` expanded, and tell it in `Prompt` to read the entire file with `read_file` first, including the Complexity gate & delegation section and Models sections.
- `pstack:comment-sicko`, which the **no-comments** skill spawns on Claude Code, maps to `TypeName: "self"` because it edits files to delete comments and may run commands or web searches to verify external rules. Resolve `poteto-mode/references/agents/comment-sicko.md` from `poteto-mode`'s path in `<skills>` with `~` expanded, and tell the subagent in `Prompt` to read that file in full with `read_file` first.
- `pstack:thermo-nuclear-review-subagent` and `pstack:thermo-nuclear-code-quality-review-subagent`, which the **thermos** skill spawns on Claude Code, map to two `TypeName: "research"` calls. When a reviewer needs `gh` or shell access to read pull request discussion, use `TypeName: "self"` and tell it in `Prompt` not to write files. Give each subagent the installed path to `thermo-nuclear-review/SKILL.md` or `thermo-nuclear-code-quality-review/SKILL.md` from `<skills>` with `~` expanded, and tell it in `Prompt` to read that skill in full with `read_file` first and review only the diff and file excerpts in `Prompt`.
- `invoke_subagent` always runs asynchronously in the background, so `run_in_background: true` needs no extra flag.
- `readonly: true` (reviewers, explorers, critics) maps to `TypeName: "research"` when no shell, network, MCP, or write tools are needed. When a read-only subagent needs `run_command`, network access, or MCP tools, use `TypeName: "self"` and tell it in `Prompt` not to write files.
- `isolation: "worktree"` maps to `Workspace: "share"` (creates a shared git worktree-style workspace) or `Workspace: "branch"` on `invoke_subagent`, or a manual `git worktree add` path named in `Prompt`.
- Keep the rest of the policy unchanged. Pass file pointers not inlined context, and review every subagent's diff yourself.

## Model names & 3-band parity

Skills name Claude Code model aliases in their Models sections. Those aliases do not resolve on Antigravity (`agy`). Antigravity's `invoke_subagent` `Model` parameter accepts ONLY the tier enum `inherit`, `flash_lite`, `flash`, and `pro` (it does not accept literal model IDs or effort suffixes).

This fork maps Antigravity roles across three exact parity bands:

| Band | Session `/model` (single-thread default) | `invoke_subagent` `Model` | Claude Equivalent | Tier A Roles |
| --- | --- | --- | --- | --- |
| Heavy / Frontier | **Gemini 4 Neon (High)** | `pro` | `opus @medium` / `opus @high` | `bug-fix`, `perf-issue`, `hillclimb`, `strongest judgment`, `arena` seat 1 |
| Standard | **Gemini 4 Neon (Low)** | `flash` | `sonnet @medium` | `feature, refactoring`, `judgment and prose`, `thermos reviewers`, `interrogate reviewers`, `arena` seat 2 & judge |
| Light | **Gemini 4 Hydrogen (Medium)** | `flash_lite` | below `sonnet @medium` (`sonnet @low`, `haiku @low`) | `swarm workers` (read-only), `no-comments reviewer`, Tier 0 trivial edits |

- **Single-thread tasks (`<8` files):** Because `<8`-file work stays in the parent thread, pick the matching session model in `agy` with `/model` (**Hydrogen Medium** for Tier 0, **Neon Low** for Tier 1–2 features/refactors, **Neon High** for unknown-cause bugs, perf, hillclimb, and Tier 2–3 architecture).
- **Subagent calls (`invoke_subagent`):** Because pstack is opt-in per session (`session hook: off` by default, zero always-on rules), read [`references/active-models.md`](active-models.md) via `read_file` on demand when `poteto-mode` starts — it sits inside the skill tree so it is readable without touching `~/.gemini/config/pstack-models.md` (which sits behind Antigravity's system protection boundary). If the `SessionStart` hook was opted into (`session hook: on`), use the role lines it injected instead. Pass the role's tier as `Model` on `invoke_subagent` (for `inherit`, `inherit-parent`, or `auto`, omit `Model`). When a role line is missing, fall back to the Tier A table above (`pro` for `bug-fix`/`perf-issue`/`hillclimb`/`strongest judgment`; `flash` for `feature, refactoring`/`judgment and prose`/`thermos`/`interrogate`; `flash_lite` for `swarm workers`/`no-comments reviewer`).
- **Gated panels (`arena`, `interrogate`):** Never invoke `interrogate` automatically, and never escalate `architect` to `arena` without explicit user approval on a Tier 3 one-way door. When approved, `arena` defaults to 2 runners (`pro, flash`) with the parent/human judging (skip Phase C cross-judge). Note that Antigravity's `invoke_subagent` stays within Google's model family, so report that cross-vendor diversity was not established.

`/setup-pstack` prints or updates the sheet when the user asks to switch between Tier A and Tier B or opt into the `SessionStart` hook.

## Session routing hook

pstack is **opt-in per session** by default (`session hook: off` and no always-on plugin `rules/` file), so `SessionStart` outputs `{}` and adds zero tokens to normal sessions. When you want pstack in a session, invoke `poteto-mode` (or a specific skill) explicitly. If you later flip `session hook: on` in `~/.gemini/config/pstack-models.md`, the `SessionStart` hook injects the routing mandate plus the checked role lines from that file.

## Driver and bundled skills pstack references

The [driver policy](../SKILL.md#non-negotiables) selects the app driver. For skills and drivers named by these workflows, use these Antigravity equivalents:

| Skill or driver named in pstack | On Antigravity |
|---------------------------------|----------------|
| `run` (drive a CLI/TUI to see a change work) | Run the app yourself via `run_command` and observe the real output. |
| Project UI driver | Use the project's verification skill under `.agents/skills/` or `.claude/skills/`, or drive the UI with browser/CLI tools. |
| `plugin-dev:skill-development` (Claude's SKILL.md authoring guidance) | Read Antigravity's built-in `agy-customizations` skill (`docs/skills.md`). Keep `name` plus `description` frontmatter and progressive disclosure under 24 KB per `SKILL.md`. |
| `loop` (recurring/self-paced re-invocation, used by `babysit`) | Use the `schedule` tool with `DurationSeconds` or `CronExpression`. Nothing here shows that a scheduled `Prompt` returns to this session after the turn ends, so count the session as unable to wake itself. |

Project skills, the ones `create-verification-skill` writes under `.claude/skills/`, load from `.agents/skills/` (or `.claude/skills/` when registered) in the workspace.

## Per-skill notes

Most skills need only the tables above. These need one more mapping:

| Skill | On Antigravity |
|-------|----------------|
| `interrogate` | Manual-only (never auto-routed). Default 1 adversary on `flash` (Neon Low) via `invoke_subagent` unless the user asks for more seats; report that cross-vendor diversity was not established. |
| `setup-pstack` | The [Supported runtimes](../../setup-pstack/references/runtimes.md) table and its Antigravity section give the sheet path, protection-boundary fallback, and 3-band parity values listed in [Model names & 3-band parity](#model-names--3-band-parity). |
| `architect` | Produce 2 concise sketches in one turn on the lead model. Escalate to 2-arm **arena** (`pro, flash`) ONLY on explicit user approval for a Tier 3 one-way door. |
| `how` | The one read-only subagent maps to `invoke_subagent`. |
| `arena` | Tier 3 one-way doors only (explicit user approval). Default 2 candidates (`pro, flash`) map to `invoke_subagent` calls. Skip Phase C cross-judge by default (parent or human judges). |
| `no-comments` | Dispatch via `invoke_subagent` with `TypeName: "self"` and tell it in `Prompt` to read `poteto-mode/references/agents/comment-sicko.md` in full with `read_file` first, as Subagent policy describes. |
| `thermos` | Dispatch two `invoke_subagent` calls with `TypeName: "research"`, telling each in `Prompt` to read `thermo-nuclear-review/SKILL.md` or `thermo-nuclear-code-quality-review/SKILL.md` in full with `read_file` first and review only the diff and file excerpts in `Prompt`. When a reviewer needs `gh` or shell access, use `TypeName: "self"` and tell it in `Prompt` not to write files. |
| `swarm` | Read-only multi-package audits only (never PR verification). Each worker is an `invoke_subagent` call defaulting to `flash_lite` (Hydrogen Medium); use `Workspace: "share"` or `git worktree add` only if the user explicitly approves writing workers. |
| `teach` | Running `how` and `why` in parallel maps to two `invoke_subagent` calls in one response; image generation uses `image-generator` via `invoke_subagent`. |
| `why` | List MCP servers from the tools Antigravity exposes to the session, not from Claude Code's MCP files. |
| `figure-it-out` | Each principle skill it names resolves like any other skill (Tool actions above). |
| `typescript-best-practices` | Each principle skill it names resolves like any other skill (Tool actions above). |
| `recall` | Read Antigravity transcripts under `~/.gemini/antigravity-cli/brain/<conversation-id>/.system_generated/logs/transcript.jsonl` instead of `${CLAUDE_CONFIG_DIR:-$HOME/.claude}/projects/`. |
| `reflect` | Pass the current session's transcript path (`<appDataDir>/brain/<conversation-id>/.system_generated/logs/transcript.jsonl`) to the transcript reading the skill does. |
| `show-me-your-work` | Check the log against this session's transcript or context, not a Claude Code transcript. |
| `automate-me` | Follow the `agy-customizations` skill alongside `unslop`, and write the mode skill under `.agents/skills/` or `~/.gemini/config/skills/`. |
| `create-verification-skill` | Write the generated skill where Antigravity discovers project skills, `.agents/skills/verify/`, instead of `.claude/skills/verify/`. |
| `maintain-verification-skill` | The parallel per-feature source readers map to `invoke_subagent` fan-out; the project-local skill lives under `.agents/skills/`. |
| `create-formal-verification-skill` | Write the generated skill to `.agents/skills/<area>/`, named for the area it verifies. |
| `maintain-formal-verification-skill` | Project skills, the formal verification skill among them, live under `.agents/skills/`. |
| `babysit` | `loop` and `AskUserQuestion` resolve through the tables above (`schedule` and `ask_question`). |

## Vendored scripts

Use `run_command` to run the scripts under `skills/poteto-mode/scripts/`. The `watch-pr/watch-pr` watcher needs Bun and the GitHub CLI (`gh`). Run `worktree-audit.mjs` with Node.js. It uses `gh` to look up each branch's PR and imports the transcript walker from the sibling `reflect` skill. It does not read Antigravity transcripts.

## Instructions file

Where a pstack skill says "your instructions file", on Antigravity that is `AGENTS.md` or `GEMINI.md` in the workspace, or `~/.gemini/config/AGENTS.md` globally. On Claude Code it is `CLAUDE.md`.
