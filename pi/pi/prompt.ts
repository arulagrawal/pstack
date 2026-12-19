import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import type { BeforeAgentStartEvent, BeforeAgentStartEventResult, ExtensionAPI, ExtensionHandler } from "@earendil-works/pi-coding-agent";

import { readSheet, type Settings } from "./config.ts";

const MANDATE_SECTION = "pstack-session-start";
const SHEET_SECTION = "pstack-models";
const PARALLEL_SECTION = "pstack-parallel-calls";
const TOOLS_SECTION = "pstack-pi-tools";

// A host extension turns the session-start mandate on or off at runtime by emitting
// this event with `{ enabled: boolean, force?: boolean }`, for example one that gates
// it by mode. The mandate is on until a host says otherwise, and `session hook: off` in
// the sheet still wins unless the host explicitly passes `force: true` (for an active
// opt-in mode such as `--poteto`).
export const SESSION_HOOK_EVENT = "pstack:session-hook";

// pstack skills name Claude Code tools and models. Give the core mapping inline so
// sessions do not have to read a large reference file on turn 1; point to pi-tools.md
// only when an unmapped tool, fallback host, or skill-specific note is needed.
function piToolsNote(pluginRoot: string): string {
  const file = join(pluginRoot, "skills", "poteto-mode", "references", "pi-tools.md");
  return `pstack skills use Claude Code names. Core Pi equivalents: Agent -> subagent({ agent, task, async: true }) (pstack:<role> -> pstack.<role>; agy profiles by name), AskUserQuestion -> ask_user_question, ScheduleWakeup -> schedule_wakeup, TodoWrite -> todo (always batch with real tool calls; never spend a standalone turn on todo). Read ${file} only if you need an unmapped tool, model alias, or fallback host.`;
}
// Claude Code's system prompt, word for word but for its function_calls block.
// pstack skills that say "one message, N Agent calls" rely on it.
const PARALLEL_CALLS =
  "If you intend to call multiple tools and there are no dependencies between the calls, make all of the independent calls in the same response, otherwise you MUST wait for previous calls to finish first to determine the dependent values.";

// Pi lists skills by their bare names, so the shared mandate's pstack:<name> skills
// lose the prefix. A pstack:<name> that is no skill, such as an agent type, keeps it.
function piMandate(pluginRoot: string, text: string): string {
  return text.replace(/pstack:([a-z0-9-]+)/g, (token, name: string) => (existsSync(join(pluginRoot, "skills", name, "SKILL.md")) ? name : token));
}

// Claude Code runs the session hook and loads the sheet through a CLAUDE.md
// include; Pi has neither, so both ride as system prompt sections, set again
// on every agent start so compaction cannot drop them.
// A child gets the sheet, as a Claude Code subagent sees CLAUDE.md, but not
// the mandate: SessionStart does not run for subagents.
export function registerPromptSections(pi: ExtensionAPI, settings: Settings): void {
  let hookEnabled = true;
  let hookForced = false;
  pi.events.on(SESSION_HOOK_EVENT, (payload) => {
    const data = payload as { enabled?: unknown; force?: unknown } | null;
    if (typeof data?.enabled === "boolean") {
      hookEnabled = data.enabled;
      hookForced = data.enabled && data.force === true;
    }
  });
  const mandateFile = join(settings.pluginRoot, "hooks", "session-start-context.md");
  const addSections: ExtensionHandler<BeforeAgentStartEvent, BeforeAgentStartEventResult> = (event, ctx) => {
    const sheet = readSheet(settings.agentDir, ctx.cwd);
    const ordered: Array<[string, string]> = [
      [PARALLEL_SECTION, PARALLEL_CALLS],
      [TOOLS_SECTION, piToolsNote(settings.pluginRoot)],
    ];
    if (settings.depth === 0 && hookEnabled && (hookForced || !sheet?.hookOff)) {
      ordered.push([MANDATE_SECTION, piMandate(settings.pluginRoot, readFileSync(mandateFile, "utf8"))]);
    }
    if (sheet) ordered.push([SHEET_SECTION, sheet.text]);
    // omo, a Pi fork, has no sections map; there they join the turn's system prompt.
    const target = event.systemPromptOptions.sections;
    if (!target) return { systemPrompt: [event.systemPrompt, ...ordered.map(([, value]) => value)].join("\n\n") };
    // Re-insert pstack sections in a deterministic fixed order so prompt-cache
    // prefix checks (e.g. pi-cached-compaction) see identical ordering across turns.
    for (const key of [PARALLEL_SECTION, TOOLS_SECTION, MANDATE_SECTION, SHEET_SECTION]) {
      delete target[key];
    }
    for (const [key, value] of ordered) {
      target[key] = value;
    }
  };
  // omo composes the next turn's system prompt before it has a prompt, as a
  // preview, and calls only handlers registered previewSafe for it; while one
  // is not, it skips the preview, and with it --print-prompt-sizes and its
  // prompt-cache prewarm. This handler only reads the sheet and the mandate,
  // asking git for the project root once per directory, and returns what the
  // turn gets. Pi's on() takes no options and ignores the third argument.
  const on: (event: "before_agent_start", handler: typeof addSections, options: { previewSafe: boolean }) => unknown = pi.on;
  on.call(pi, "before_agent_start", addSections, { previewSafe: true });
}
