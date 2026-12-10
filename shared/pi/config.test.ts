// Run with Pi's packages resolvable, for example from a checkout whose node_modules has them:
//   node --test shared/pi/config.test.ts
import assert from "node:assert/strict";
import { dirname, join } from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";

import { resolveModel, type Settings } from "./config.ts";

const here = dirname(fileURLToPath(import.meta.url));
const settings = { modelsFile: join(here, "..", "models.json") } as Settings;

function registry(...known: string[]) {
  return { find: (provider: string, id: string) => (known.includes(`${provider}/${id}`) ? ({} as never) : undefined) };
}

test("a provider outside the table that serves the fallback's ids keeps its own name", () => {
  const reg = registry("claude-bridge/claude-opus-5-5", "claude-bridge/claude-haiku-5-5");
  assert.equal(resolveModel("opus", settings, undefined, "claude-bridge/claude-sonnet-5-5", reg), "claude-bridge/claude-opus-5-5");
  assert.equal(resolveModel("haiku", settings, undefined, "claude-bridge/claude-sonnet-5-5", reg), "claude-bridge/claude-haiku-5-5");
});

test("an alias the provider does not serve falls back to the table's id", () => {
  const reg = registry("antigravity/claude-opus-5-5");
  assert.equal(resolveModel("haiku", settings, undefined, "antigravity/claude-opus-5-5", reg), "anthropic/claude-haiku-5-5");
});

test("a listed provider and the anthropic provider use the table", () => {
  const reg = registry("anthropic/claude-sonnet-5-5");
  assert.equal(resolveModel("sonnet", settings, undefined, "anthropic/claude-sonnet-5-5", reg), "anthropic/claude-sonnet-5-5");
});

test("a sheet override beats provider detection", () => {
  const sheet = { piModels: new Map([["opus", "cpa-oss/deepseek-v4-pro"]]) } as never;
  const reg = registry("claude-bridge/claude-opus-5-5");
  assert.equal(resolveModel("opus", settings, sheet, "claude-bridge/claude-sonnet-5-5", reg), "cpa-oss/deepseek-v4-pro");
});
