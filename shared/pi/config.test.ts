// Run with Pi's packages resolvable, for example from a checkout whose node_modules has them:
//   node --test shared/pi/config.test.ts
import assert from "node:assert/strict";
import { dirname, join } from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";

import { InvalidValueError, resolveModel, type Settings } from "./config.ts";

const here = dirname(fileURLToPath(import.meta.url));
const settings = { modelsFile: join(here, "..", "models.json") } as Settings;

function registry(...known: string[]) {
  return { find: (provider: string, id: string) => (known.includes(`${provider}/${id}`) ? ({} as never) : undefined) };
}

function authRegistry(authed: readonly string[], ...known: string[]) {
  return {
    find: (provider: string, id: string) => (known.includes(`${provider}/${id}`) ? ({ key: `${provider}/${id}` } as never) : undefined),
    hasConfiguredAuth: (model: unknown) => authed.includes((model as { key: string }).key),
  };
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

test("a fallback alias with no configured auth fails fast with an actionable error", () => {
  const reg = authRegistry(["cpa-oss/deepseek-flash"], "cpa-oss/deepseek-flash", "anthropic/claude-haiku-5-5");
  assert.throws(
    () => resolveModel("haiku", settings, undefined, "cpa-oss/deepseek-flash", reg),
    (err: unknown) =>
      err instanceof InvalidValueError &&
      /anthropic\/claude-haiku-5-5/.test(err.message) &&
      /pstack-models\.md/.test(err.message) &&
      /cpa-oss\/deepseek-flash/.test(err.message),
  );
});

test("a fallback alias succeeds when the fallback provider has configured auth", () => {
  const reg = authRegistry(["anthropic/claude-haiku-5-5"], "cpa-oss/deepseek-flash", "anthropic/claude-haiku-5-5");
  assert.equal(resolveModel("haiku", settings, undefined, "cpa-oss/deepseek-flash", reg), "anthropic/claude-haiku-5-5");
});
