# Pi tool mapping — extended reference

Extended notes moved out of [`pi-tools.md`](pi-tools.md) so normal sessions do not carry 30 KB of fallback host and rare per-skill essays. Load this file only when using pstack's fallback `agent` launcher, a terminal host (`hc`, `t3`, `orca`, `rex`), or one of the per-skill notes below.

## Pstack launcher fallback

If `pi-subagents` is absent or the task requires a pstack-only host or agent, use pstack's `agent` when enabled. Dispatch parallel calls together with `run_in_background: true`. Use `send_message`, `list_agents` (or `/pstack-agents`), and `stop_agent` for those runs.

- `subagent_type` resolves `pstack:poteto-agent`, `pstack:comment-sicko`, `pstack:thermo-nuclear-review-subagent`, and `pstack:thermo-nuclear-code-quality-review-subagent` from the plugin's agent files, plus user `.md` files in `pstack-agents/` under the Pi agent dir (without `pstack:` prefix; frontmatter `tools:`, `disallowedTools:`, and `isolation:` are ignored — pass `readonly: true` or `isolation: "worktree"` on the call). `general-purpose` runs with no agent file.
- `readonly: true` drops `edit` and `write` (except T3, which is told in its first message). It keeps `bash`, so state in the prompt that no files may be modified.
- Each child runs as `pi --mode rpc` in your cwd using on-disk packages/settings (not parent CLI flags like `-e` or `--api-key`).
- **Host overrides** in `pstack-models.md` (`pi agent host: hc|t3|orca|rex`, priority `hc > rex > orca`):
  - `hc` (`HC_TERMINAL_ID` set): interactive `pi` in a herdr-core terminal (`hc read <id>`, `stop_agent` to stop). Prompts >128 KiB fail on Linux.
  - `t3` (`T3_MCP_URL` + `T3_MCP_BEARER_TOKEN`): T3 Code child thread; `isolation: "worktree"` uses T3's worktree; `readonly: true` is prompt-only.
  - `orca` (`ORCA_TERMINAL_HANDLE` or `ORCA_STRUCTURED_SESSION`): interactive `pi` in an Orca tab; `isolation: "worktree"` creates an Orca child workspace. Not supported on Windows.
  - `rex` (`REX_BLOCK` set): interactive `pi` in a Rex tab; `isolation: "worktree"` uses pstack's worktree. Not supported on Windows.
- **Nesting, worktrees & backgrounding:** children nest up to 3 layers (layer 3 drops `agent`). `isolation: "worktree"` uses `.claude/worktrees/` and auto-removes clean worktrees on exit. `run_in_background: true` returns immediately and wakes the parent on completion; while a background agent runs, pstack blocks `bash` lines with `sleep` >=2s.
- **Lifecycle & permissions:** `completed` means the child exited; `stop_agent` and session exit kill the child's process tree (not detached `nohup`/`&` children). `PI_SUBAGENT_PARENT_SESSION` forwards `@gotgenes/pi-permission-system` asks to interactive parents; child dialogs are auto-cancelled. `send_message` steers a running child or resumes a finished one.
- **Model/effort overrides:** `@<level>` maps to `--thinking`; call arguments override agent frontmatter; `session` inherits parent thinking level.

## Session routing

The pstack Pi extension registers `pstack-parallel-calls`, `pstack-pi-tools`, `pstack-session-start` (when active at depth 0), and `pstack-models` from `${PI_CODING_AGENT_DIR:-~/.pi/agent}/pstack-models.md` (or `.claude/pstack-models.md` at repo root, which replaces the global sheet). `session hook: off` disables the mandate; host extensions may toggle it via `pstack:session-hook` `{ enabled, force? }`.

## Driver and bundled skills pstack references

| Skill or driver named in pstack | On Pi |
|---|---|
| `run` | Run the app via `bash` and observe real output. |
| `verify` | Pi does not auto-discover `.claude/skills/`. Read by path or add to `.pi/settings.json`; otherwise drive via `bash`. |
| Project UI driver | Use installed browser/GUI automation or hand the user a concrete manual check. |
| `plugin-dev:skill-development` | Follow Pi's skills docs and Agent Skills spec (`name` + `description`, progressive disclosure). |
| `loop` | Extension `/loop [interval] <prompt>` or self-paced `schedule_wakeup`; `/loop stop` cancels. Unavailable in print/JSON mode and child agents. |

## Per-skill notes

| Skill | On Pi |
|---|---|
| `poteto-mode` | Batch `todo` updates (never standalone `todo`-only turns), or keep `todo.md` if no task tool is active. Transcripts live under `${PI_CODING_AGENT_DIR:-~/.pi/agent}/sessions/--<encoded-cwd>--/`. |
| `interrogate` / `arena` | Resolve aliases via `pi-tools.md` before calling `subagent`; keep panel diversity. |
| `recall` / `show-me-your-work` | Read this workspace's Pi sessions directory (`type: "message"`), never `${CLAUDE_CONFIG_DIR}/projects/`. |
| `setup-pstack` | Sheet is `pstack-models.md` in Pi agent dir (or `.claude/pstack-models.md`). List models with `pi --list-models`. Optional sheet switches: `pi models:`, `pi ask tool: off`, `pi agent tools: off`, `pi agent host: hc\|t3\|orca\|rex`, `session hook: off`. |
| `no-comments` | Pass `pstack.comment-sicko` the scope without `worktree: true` (worktree lacks uncommitted edits). |
| `teach` | Run `how` and `why` in parallel; draw with Mermaid or plain text. |
| `create-verification-skill` / `maintain-verification-skill` / `create-formal-verification-skill` / `maintain-formal-verification-skill` / `automate-me` | Write project skills under `.pi/skills/` or `.agents/skills/` (not `.claude/skills/`). |
| `reflect` | Pass this workspace's Pi sessions dir to `find-transcript.mjs`. Never edit installed package files; copy edited skills to `.pi/skills/<name>/` or `${PI_CODING_AGENT_DIR:-~/.pi/agent}/skills/<name>/`. |
| `why` | Check exposed MCP tools or `pi mcp list` instead of `.mcp.json`. |

## Vendored scripts & instructions file

- `skills/poteto-mode/scripts/watch-pr/watch-pr` and `worktree-audit.mjs` run via `bash` (require `bun`/`node` and `gh` or `origin`).
- "Your instructions file" on Pi is `AGENTS.md` (repo + `~/.pi/agent/AGENTS.md`).
