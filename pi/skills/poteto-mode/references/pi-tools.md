# Pi tool mapping for pstack

On Pi, use `pi-subagents` (`subagent`) for delegation when available, even if pstack's fallback `agent` tool is visible. For extended fallback-host (`hc`/`t3`/`orca`/`rex`), session-routing, and per-skill details, see [`pi-tools-reference.md`](pi-tools-reference.md) only when needed.

## Tool actions

| Claude Code / pstack action | Pi equivalent |
|---|---|
| Read / Write / Edit / Shell | `read` / `write` / `edit` / `bash` |
| Search / Find | `grep`, `find`, `ls` if enabled, else `bash` (`rg`, `find`, `ls`) |
| Web search / fetch | `pi-web-access` (`web_search`, `fetch_content`) or `bash` (`curl`) |
| Invoke a skill (`Skill`) | Native skills; `/skill:<name>` forces one |
| Dispatch a subagent (`Agent` / `Task`) | `subagent({ agent, task, async: true })` |
| Dispatch parallel children | `subagent({ workflow: "parallel", args: { tasks }, async: true })` (`{ agent, task, model, cwd }`) |
| Wait for a child | Continue independent work or yield; completion wakes you (never `sleep`-poll) |
| Steer / Resume / Status / Stop | `subagent({ action: "steer"\|"resume"\|"status"\|"stop", id, ... })` |
| Task list (`TodoWrite` / `TaskCreate`) | `todo` tool if enabled (always batch with real tool calls; never standalone `todo`-only turns), else `todo.md` |
| Ask fixed-choice (`AskUserQuestion`) | `ask_user_question` (interactive only; plain text in print/child runs) |
| Schedule wakeup (`ScheduleWakeup`) | `schedule_wakeup` (avoid attaching wakeups to high-context sessions) |
| Workspace session transcripts | `${PI_CODING_AGENT_DIR:-~/.pi/agent}/sessions/--<encoded-cwd>--/` (follow `parentId` from last entry) |

## Subagent policy

Follow [poteto-mode's delegation rules](../SKILL.md#subagents) and the installed `pi-subagents` skill. Keep one launcher per run; report a failed launch instead of silently substituting another launcher or generic reviewer.

| pstack `subagent_type` | `pi-subagents` `agent` |
|---|---|
| `pstack:poteto-agent` | `pstack.poteto-agent` |
| `pstack:comment-sicko` | `pstack.comment-sicko` |
| `pstack:thermo-nuclear-review-subagent` | `pstack.thermo-nuclear-review-subagent` |
| `pstack:thermo-nuclear-code-quality-review-subagent` | `pstack.thermo-nuclear-code-quality-review-subagent` |

- `pi/agents/*.md` already embed `worker.md` in their system prompt, so `pstack.*` children do not need a turn-1 `Read .../worker.md` line. Include it only for generic `worker`/`scout` roles without `worker.md`.
- Pass `model: "provider/id:medium"` (check `subagent({ action: "models" })` for exact IDs), not a bare family alias. Omit `model` to inherit parent.
- Map `isolation: "worktree"` → `worktree: true`. For read-only children, exclude `edit`/`write` and forbid edits via `bash`. Use `worker` / `scout` only for generic tasks, never in place of a named pstack role.

### Gemini 4 Hydrogen and Neon via `pi-subagents`

When a task calls for Hydrogen or Neon and local `agy` profiles are installed, select by **agent name** via `subagent({ agent: "<profile>", task, async: true })` and omit `model`/`effort` overrides (do not nest under `poteto-agent`).

| Effort | Hydrogen | Neon |
|---|---|---|
| Low | `agy-hydrogen-low` | `agy-neon-low` |
| Medium | `agy-hydrogen-medium` (alias: `agy-hydrogen`) | `agy-neon-medium` |
| High | `agy-hydrogen-high` | `agy-neon-high` |

If a profile is missing, report it instead of substituting `antigravity/*`.

## Model names

Resolve Claude family aliases before calling `subagent` (only pstack's fallback `agent` accepts bare aliases). Providers serving Claude IDs (like `claude-bridge`) keep their own provider prefix; override any alias via `pi models: opus=<provider/id>, sonnet=<provider/id>` in `pstack-models.md`.

| Alias | `anthropic` | `openai` | `openai-codex` |
|---|---|---|---|
| `opus` | `anthropic/claude-opus-5-5` | `openai/gpt-6.1-sol` | `openai-codex/gpt-6.1-sol` (or `gpt-6.2-sol`) |
| `sonnet` | `anthropic/claude-sonnet-5-5` | `openai/gpt-6.1-sol` | `openai-codex/gpt-6.1-sol` (or `gpt-6.2-sol`) |
| `haiku` | `anthropic/claude-haiku-5-5` | `openai/gpt-6-luna` | `openai-codex/gpt-6-luna` |

For fallback launcher (`agent` / `hc` / `t3` / `orca` / `rex`), per-skill notes, and vendored scripts, read [`pi-tools-reference.md`](pi-tools-reference.md).
