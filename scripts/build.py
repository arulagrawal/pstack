#!/usr/bin/env python3
"""Deterministic builder for pstack (Claude Code + Antigravity + Pi).

Reads single sources of truth (`models.json`, `shared/`) and materializes:
  - `claude/`       Native Claude Code plugin (agents, opt-in hook, Claude-clean skills)
  - `antigravity/`  Native Antigravity (`agy`) plugin (NO agents/, NO always-on rules/, opt-in root hooks.json, Agy skills + active-models.md)
  - `pi/`           Native Pi (`pi`) package (TypeScript extension, agents, opt-in mandate, Pi-clean skills + pi-tools.md, Pi-schema models.json)
  - `configs/`      Ready-to-install Tier A (default) and Tier B override sheets (`session hook: off` by default)

Usage:
  python3 scripts/build.py          # Build/update all outputs in place
  python3 scripts/build.py --check  # Verify committed outputs match a fresh build (exit 1 on drift)
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import stat
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

AGY_PREAMBLE_RE = re.compile(
    r"\nOn Antigravity, read the \[platform mapping\]\([^\)]+\), including its per-skill notes, before following this skill\.\n"
)

CLAUDE_EFFORT_SECTION = """## Reasoning effort

A role value in `pstack-models.md` may carry a reasoning effort after its model, as in `opus @medium`. Valid Claude Code levels: `low`, `medium`, `high`, `xhigh`, `max`. Values without `@` inherit `default effort` (Tier A default: `medium`). Cap everyday work at `medium`; escalate to `high` strictly for stubborn bugs (after 2 failed fixes) or approved Tier 3 one-way doors. Never append `-fast` or toggle `/fast`, and never default to `fable`, `xhigh`, or `max`. Strip the `@level` suffix before passing `model` to the `Agent` tool, and pass the level via `effort`.
"""

AGY_EFFORT_SECTION = """## Antigravity 3-band model parity

Antigravity's `invoke_subagent` `Model` parameter accepts only `inherit`, `pro`, `flash`, and `flash_lite` (no effort parameter). This fork maps roles across three parity bands:

- **Gemini 4 Neon (High)** ↔ Claude `opus @medium`+ → `pro`
- **Gemini 4 Neon (Low)** ↔ Claude `sonnet @medium` → `flash`
- **Gemini 4 Hydrogen (Medium)** ↔ below `sonnet @medium` (`sonnet @low`, `haiku @low`) → `flash_lite`

Pick the matching session model with `/model` for single-thread (`<8`-file) work; `SessionStart` injects saved role tiers from `~/.gemini/config/pstack-models.md` for subagent calls.
"""

PI_EFFORT_SECTION = """## Reasoning effort

A role value in `pstack-models.md` may carry a reasoning effort after its model, as in `opus @medium`. Valid Pi levels (passed via `--thinking`): `low`, `medium`, `high`, `xhigh`, `max`. Values without `@` inherit `default effort` (Tier A default: `medium`). Cap everyday work at `medium`; escalate to `high` strictly for stubborn bugs (after 2 failed fixes) or approved Tier 3 one-way doors. Never append `-fast` or default to `fable`, `xhigh`, or `max`. Use the [Pi dispatch mapping](../poteto-mode/references/pi-tools.md#subagent-policy) for `subagent` model and effort. Only pstack's fallback `agent` takes the alias and a separate `effort`.
"""


def fmt_value(val: str | list[str]) -> str:
    if isinstance(val, list):
        return ", ".join(val)
    return val


def fmt_code_value(val: str | list[str]) -> str:
    if isinstance(val, list):
        return ", ".join(f"`{v}`" for v in val)
    return f"`{val}`"


def render_claude_models_section(models: dict, skill: str) -> str:
    tier = models["claude"]["tiers"][models["defaultTier"]]
    roles = [r["role"] for r in models["roles"] if r["skill"] == skill]
    if skill == "setup-pstack":
        avail = ", ".join(f"`{m}`" for m in models["claude"]["available"])
        efforts = ", ".join(f"`{e}`" for e in models["claude"]["efforts"])
        arena = fmt_code_value(tier["roles"]["arena runners"])
        return (
            "## Models\n\n"
            "Stamped from `models.json` (`python3 scripts/build.py`). Tier A Balanced Frontier defaults (zero `fable`, zero `-fast`):\n\n"
            f"- Available Claude models: {avail}\n"
            f"- Default gated arena runners (Tier 3 only): {arena}\n"
            f"- Reasoning effort levels: {efforts}\n"
            f"- Default reasoning effort: `{tier['defaultEffort']}`\n"
            "- Everyday coding default: `sonnet @medium` (`opus @medium` for `bug-fix`, `perf-issue`, `hillclimb`)\n"
        )
    lines = [
        "## Models",
        "",
        "Role defaults stamped from `models.json` (Tier A Balanced Frontier; edit `models.json` and rerun `python3 scripts/build.py`). A matching line in `pstack-models.md` overrides each at runtime; `/setup-pstack` writes it.",
        "",
    ]
    for role in roles:
        lines.append(f"- {role}: {fmt_code_value(tier['roles'][role])}")
    return "\n".join(lines) + "\n"


def render_agy_models_section(models: dict, skill: str) -> str:
    tier = models["antigravity"]["tiers"][models["defaultTier"]]
    parity = models["antigravity"]["parity"]
    roles = [r["role"] for r in models["roles"] if r["skill"] == skill]

    def describe_tier(val: str | list[str]) -> str:
        items = val if isinstance(val, list) else [val]
        rendered = []
        for item in items:
            meta = parity.get(item)
            if meta:
                rendered.append(f"`{item}` ({meta['sessionModel']})")
            else:
                rendered.append(f"`{item}`")
        return ", ".join(rendered)

    if skill == "setup-pstack":
        avail = ", ".join(f"`{m}`" for m in models["antigravity"]["available"])
        arena = describe_tier(tier["roles"]["arena runners"])
        return (
            "## Models\n\n"
            "Stamped from `models.json` (`python3 scripts/build.py`). Antigravity Tier A Balanced Frontier defaults:\n\n"
            f"- `invoke_subagent` `Model` values: {avail}\n"
            "- Parity bands: `pro` = Gemini 4 Neon (High) (`opus @medium`+), `flash` = Gemini 4 Neon (Low) (`sonnet @medium`), `flash_lite` = Gemini 4 Hydrogen (Medium) (below `sonnet @medium`)\n"
            f"- Default gated arena runners (Tier 3 only): {arena}\n"
        )
    lines = [
        "## Models",
        "",
        "Antigravity role defaults stamped from `models.json` (Tier A Balanced Frontier). `~/.gemini/config/pstack-models.md` overrides each at runtime via the `SessionStart` hook.",
        "",
    ]
    for role in roles:
        lines.append(f"- {role}: {describe_tier(tier['roles'][role])}")
    return "\n".join(lines) + "\n"


def render_pi_models_section(models: dict, skill: str) -> str:
    tier = models["claude"]["tiers"][models["defaultTier"]]
    roles = [r["role"] for r in models["roles"] if r["skill"] == skill]
    if skill == "setup-pstack":
        avail = ", ".join(f"`{m}`" for m in models["claude"]["available"])
        efforts = ", ".join(f"`{e}`" for e in models["claude"]["efforts"])
        arena = fmt_code_value(tier["roles"]["arena runners"])
        return (
            "## Models\n\n"
            "Stamped from `models.json` (`python3 scripts/build.py`). Pi Tier A Balanced Frontier defaults (zero `fable`, zero `-fast`):\n\n"
            f"- Available family aliases: {avail} (remappable per provider via `pi models:` in `${{PI_CODING_AGENT_DIR:-~/.pi/agent}}/pstack-models.md`)\n"
            f"- Default gated arena runners (Tier 3 only): {arena}\n"
            f"- Reasoning effort levels: {efforts}\n"
            f"- Default reasoning effort: `{tier['defaultEffort']}`\n"
            "- Everyday coding default: `sonnet @medium` (`opus @medium` for `bug-fix`, `perf-issue`, `hillclimb`)\n"
        )
    lines = [
        "## Models",
        "",
        "Pi role defaults stamped from `models.json` (Tier A Balanced Frontier; edit `models.json` and rerun `python3 scripts/build.py`). A matching line in `${PI_CODING_AGENT_DIR:-~/.pi/agent}/pstack-models.md` (or `.claude/pstack-models.md` at the repo root) overrides each at runtime; remap family aliases with `pi models:`.",
        "",
    ]
    for role in roles:
        lines.append(f"- {role}: {fmt_code_value(tier['roles'][role])}")
    return "\n".join(lines) + "\n"


def render_pi_sheet(models: dict, tier_key: str) -> str:
    tier = models["claude"]["tiers"][tier_key]
    role_lines = "\n".join(
        f"{r['role']}: {fmt_value(tier['roles'][r['role']])}"
        for r in models["roles"]
    )
    return f"""# pstack model configuration (Pi) — {tier['label']}

Per-role model overrides for opt-in, Pi pstack.
Never toggle `/fast` or append `-fast`. Never default to `fable`.
Delete any line to fall back to the skill default.
`panel vendors: any` allows single-entry manual review/judge roles to pass sheet validation cleanly.
`session hook: off` keeps pstack strictly opt-in per session (the Pi extension drops the automatic routing mandate until you invoke `/skill:poteto-mode`; change to `on` for automatic routing).

# Optional Pi extension settings (uncomment as needed):
# pi models: opus=<provider/id>, sonnet=<provider/id>, haiku=<provider/id>
# pi ask tool: off
# pi agent tools: off
# pi agent host: hc

{role_lines}

panel vendors: any
default effort: {tier['defaultEffort']}
session hook: off
"""


def replace_section(text: str, heading: str, replacement: str) -> str:
    pattern = re.compile(rf"(?ms)^## {re.escape(heading)}\n.*?(?=^## |\Z)")
    if not pattern.search(text):
        return text
    return pattern.sub(replacement.rstrip() + "\n\n", text, count=1).rstrip() + "\n"


def render_claude_sheet(models: dict, tier_key: str) -> str:
    tier = models["claude"]["tiers"][tier_key]
    role_lines = "\n".join(
        f"{r['role']}: {fmt_value(tier['roles'][r['role']])}"
        for r in models["roles"]
    )
    return f"""# pstack model configuration — {tier['label']}

Per-role model overrides for opt-in, Claude Code pstack.
Never toggle `/fast` or append `-fast` (fast mode bypasses included subscription quotas and doubles API rates).
Never default to `fable`. Delete any line to fall back to the skill default.
`panel vendors: any` allows single-entry manual review/judge roles to pass sheet validation cleanly.
`session hook: off` keeps pstack strictly opt-in per session (invoke `/poteto-mode` when you want it; change to `on` for automatic session-start routing).

{role_lines}

panel vendors: any
default effort: {tier['defaultEffort']}
session hook: off
"""


def render_agy_sheet(models: dict, tier_key: str) -> str:
    tier = models["antigravity"]["tiers"][tier_key]
    role_lines = "\n".join(
        f"{r['role']}: {fmt_value(tier['roles'][r['role']])}"
        for r in models["roles"]
    )
    return f"""# pstack model configuration (Antigravity) — {tier['label']}
#
# 3-band parity between Antigravity and Claude Code:
#   pro        = Gemini 4 Neon (High)       <-> Claude opus @medium / opus @high
#   flash      = Gemini 4 Neon (Low)        <-> Claude sonnet @medium
#   flash_lite = Gemini 4 Hydrogen (Medium) <-> below sonnet @medium (sonnet @low, haiku @low)
#
# IMPORTANT: Keep comments on standalone `#` lines (never inline after a role value),
# because `agy-context.awk` validates the entire value after the colon against:
#   inherit, inherit-parent, auto, pro, flash, flash_lite
# `session hook: off` keeps pstack strictly opt-in per session (0 tokens injected until you invoke `poteto-mode`).
# For single-thread (<8-file) tasks, select the matching session model in `agy` with `/model`.

{role_lines}

session hook: off
"""


def stamp_portable_assets(skills_root: Path) -> None:
    agents_ref = skills_root / "poteto-mode" / "references" / "agents"
    agents_ref.mkdir(parents=True, exist_ok=True)
    shutil.copy2(REPO / "shared" / "agents" / "comment-sicko.md", agents_ref / "comment-sicko.md")

    lic_ref = skills_root / "poteto-mode" / "references" / "licenses"
    lic_ref.mkdir(parents=True, exist_ok=True)
    for src_name, dst_name in [
        ("LICENSE", "LICENSE"),
        ("LICENSE-cursor-team-kit", "LICENSE-cursor-team-kit"),
        ("LICENSE-thermos", "LICENSE-thermos"),
        ("NOTICE-skills.md", "NOTICE.md"),
    ]:
        shutil.copy2(REPO / src_name, lic_ref / dst_name)


def build_claude(out: Path, models: dict) -> None:
    claude_dir = out / "claude"
    claude_dir.mkdir(parents=True, exist_ok=True)

    # Manifest & icon
    manifest_dir = claude_dir / ".claude-plugin"
    manifest_dir.mkdir(parents=True, exist_ok=True)
    plugin_json = {
        "name": "pstack",
        "displayName": "pstack (Budget-Streamlined Claude Code)",
        "version": models["version"],
        "description": "Claude Code port of Lauren Tan's pstack (based on michael-denyer/pstack-claude v0.9.177). Preserves playbooks, 24 principles, single-pass architect, and deterministic verification with Tier A Balanced Frontier defaults.",
        "author": {
            "name": "Arul Agrawal fork (based on Michael Denyer / Lauren Tan)",
            "url": "https://github.com/michael-denyer/pstack-claude",
        },
        "homepage": "https://github.com/michael-denyer/pstack-claude",
        "license": "MIT",
        "keywords": [
            "pstack",
            "poteto-mode",
            "claude-code",
            "budget",
            "skills",
            "principles",
            "verification",
        ],
    }
    (manifest_dir / "plugin.json").write_text(json.dumps(plugin_json, indent=2) + "\n")
    shutil.copy2(REPO / "shared" / "assets" / "claude-icon.png", manifest_dir / "icon.png")

    # Agents, models.json, LICENSE
    shutil.copytree(REPO / "shared" / "agents", claude_dir / "agents")
    shutil.copy2(REPO / "models.json", claude_dir / "models.json")
    shutil.copy2(REPO / "LICENSE", claude_dir / "LICENSE")

    # Hooks
    hooks_dir = claude_dir / "hooks"
    hooks_dir.mkdir(parents=True, exist_ok=True)
    claude_hooks_json = {
        "hooks": {
            "SessionStart": [
                {
                    "matcher": "startup|resume|clear|compact",
                    "hooks": [
                        {
                            "type": "command",
                            "command": "\"${CLAUDE_PLUGIN_ROOT}/hooks/session-start.sh\" claude",
                            "statusMessage": "Loading pstack routing",
                        }
                    ],
                }
            ]
        }
    }
    (hooks_dir / "hooks.json").write_text(json.dumps(claude_hooks_json, indent=2) + "\n")
    shutil.copy2(REPO / "shared" / "hooks" / "session-start.sh", hooks_dir / "session-start.sh")
    os.chmod(hooks_dir / "session-start.sh", 0o755)
    shutil.copy2(
        REPO / "shared" / "hooks" / "session-start-context.md",
        hooks_dir / "session-start-context.md",
    )

    # Skills (Claude-clean: strip Antigravity preamble & agy-tools.md, stamp Claude Tier A models)
    skills_dir = claude_dir / "skills"
    shutil.copytree(REPO / "shared" / "skills", skills_dir)
    stamp_portable_assets(skills_dir)

    for unneeded in ("agy-tools.md", "pi-tools.md", "pi-tools-reference.md"):
        p = skills_dir / "poteto-mode" / "references" / unneeded
        if p.exists():
            p.unlink()

    # Strip Antigravity preambles across all Claude skills
    for md in skills_dir.rglob("*.md"):
        text = md.read_text()
        new_text = AGY_PREAMBLE_RE.sub("\n", text)
        new_text = re.sub(r"\n{3,}", "\n\n", new_text)
        if new_text != text:
            md.write_text(new_text)

    # Clean Antigravity link in claude's poteto-mode/SKILL.md & poteto-help/SKILL.md
    pm_path = skills_dir / "poteto-mode" / "SKILL.md"
    pm_text = pm_path.read_text()
    pm_text = pm_text.replace(
        " On Antigravity, read [`references/agy-tools.md`](references/agy-tools.md) for the Antigravity equivalent of every Claude tool, model, and skill named by these workflows.",
        "",
    )
    pm_text = pm_text.replace(
        " On Antigravity use `update_steps` plus an uncommitted `todo.md` checklist (`.audit/<task-slug>.todo.md` when sessions share a checkout) with the playbook steps verbatim and each `skip: <reason>` line.",
        " If no task-tracking tool is available, keep an uncommitted `todo.md` checklist (`.audit/<task-slug>.todo.md` when sessions share a checkout) with the playbook steps verbatim and each `skip: <reason>` line.",
    )
    pm_path.write_text(pm_text)

    help_path = skills_dir / "poteto-help" / "SKILL.md"
    help_text = help_path.read_text()
    help_text = help_text.replace(
        "Before giving Antigravity-specific instructions or adapting a recipe, read the [Antigravity mapping](../poteto-mode/references/agy-tools.md). On Claude Code, the skills work natively as written.",
        "On Claude Code, all bundled skills, playbooks, and agents work natively as written.",
    )
    help_path.write_text(help_text)

    # Clean agy-tools link in claude's setup-pstack/references/runtimes.md (no external link needed)
    # (runtimes.md already has no link to agy-tools.md)

    # Stamp Models + Reasoning effort sections into all role-consuming skills
    model_skills = sorted({r["skill"] for r in models["roles"]} | {"setup-pstack"})
    for skill in model_skills:
        skill_md = skills_dir / skill / "SKILL.md"
        text = skill_md.read_text()
        text = replace_section(text, "Models", render_claude_models_section(models, skill))
        if "## Reasoning effort" in text:
            text = replace_section(text, "Reasoning effort", CLAUDE_EFFORT_SECTION)
        skill_md.write_text(text)


def build_antigravity(out: Path, models: dict) -> None:
    agy_dir = out / "antigravity"
    agy_dir.mkdir(parents=True, exist_ok=True)

    # Root native Antigravity plugin.json (NO agents/ and NO always-on rules/!)
    plugin_json = {
        "name": "pstack",
        "version": models["version"],
        "description": "Opt-in, Antigravity port of Lauren Tan's pstack (based on michael-denyer/pstack-claude v0.9.177). Omits plugin agents/ (no 4x custom-agent billing) and always-on rules/ (0 tokens until invoked), using Neon High (pro) / Neon Low (flash) / Hydrogen Medium (flash_lite) parity.",
        "author": "Arul Agrawal fork (based on Michael Denyer / Lauren Tan)",
        "repository": "https://github.com/michael-denyer/pstack-claude",
    }
    (agy_dir / "plugin.json").write_text(json.dumps(plugin_json, indent=2) + "\n")

    # Root hooks.json (opt-in: outputs {} when session hook: off)
    agy_hooks_json = {
        "pstack-routing": {
            "SessionStart": [
                {
                    "type": "command",
                    "command": "./hooks/session-start.sh agy",
                }
            ]
        }
    }
    (agy_dir / "hooks.json").write_text(json.dumps(agy_hooks_json, indent=2) + "\n")

    # Assets & LICENSE
    shutil.copytree(REPO / "shared" / "assets", agy_dir / "assets")
    (agy_dir / "assets" / "claude-icon.png").unlink(missing_ok=True)
    shutil.copy2(REPO / "LICENSE", agy_dir / "LICENSE")

    # Hooks
    hooks_dir = agy_dir / "hooks"
    hooks_dir.mkdir(parents=True, exist_ok=True)
    for fname in [
        "session-start.sh",
        "json.awk",
        "agy-context.awk",
        "session-start-agy.md",
        "session-start-agy-sheet.md",
        "session-start-agy-ignored.md",
    ]:
        shutil.copy2(REPO / "shared" / "hooks" / fname, hooks_dir / fname)
    os.chmod(hooks_dir / "session-start.sh", 0o755)

    # Skills (keep agy-tools.md, strip pi-tools.md, add readable active-models.md, stamp Antigravity 3-band models)
    skills_dir = agy_dir / "skills"
    shutil.copytree(REPO / "shared" / "skills", skills_dir)
    stamp_portable_assets(skills_dir)

    for unneeded in ("pi-tools.md", "pi-tools-reference.md"):
        pi_tools = skills_dir / "poteto-mode" / "references" / unneeded
        if pi_tools.exists():
            pi_tools.unlink()

    (skills_dir / "poteto-mode" / "references" / "active-models.md").write_text(
        render_agy_sheet(models, models["defaultTier"])
    )

    model_skills = sorted({r["skill"] for r in models["roles"]} | {"setup-pstack"})
    for skill in model_skills:
        skill_md = skills_dir / skill / "SKILL.md"
        text = skill_md.read_text()
        text = replace_section(text, "Models", render_agy_models_section(models, skill))
        if "## Reasoning effort" in text:
            text = replace_section(text, "Reasoning effort", AGY_EFFORT_SECTION)
        skill_md.write_text(text)

    # Enforce zero 4x custom-agent billing & zero always-on rules
    assert not (agy_dir / "agents").exists(), "antigravity/ MUST NOT contain agents/"
    assert not (agy_dir / "rules").exists(), "antigravity/ MUST NOT contain always-on rules/"


def build_pi(out: Path, models: dict) -> None:
    pi_dir = out / "pi"
    pi_dir.mkdir(parents=True, exist_ok=True)

    # Native Pi package manifest
    package_json = {
        "name": "pstack",
        "private": True,
        "version": models["version"],
        "description": "Opt-in, Pi package of Lauren Tan's pstack (based on michael-denyer/pstack-claude v0.9.177). Preserves playbooks, 24 principles, single-pass architect, deterministic verification, and the native Pi subagent/wakeup extension with Tier A Balanced Frontier defaults.",
        "author": {
            "name": "Arul Agrawal fork (based on Michael Denyer / Lauren Tan)",
            "url": "https://github.com/michael-denyer/pstack-claude",
        },
        "homepage": "https://github.com/michael-denyer/pstack-claude",
        "license": "MIT",
        "keywords": [
            "pi-package",
            "pstack",
            "poteto-mode",
            "budget",
            "skills",
            "principles",
            "verification",
            "subagents",
        ],
        "pi": {
            "skills": ["./skills"],
            "extensions": ["./pi/index.ts"],
            "subagents": {"agents": ["./agents"]},
        },
        "peerDependencies": {
            "@earendil-works/pi-coding-agent": "*",
            "typebox": "*",
        },
        "peerDependenciesMeta": {
            "@earendil-works/pi-coding-agent": {
                "optional": True,
            }
        },
    }
    (pi_dir / "package.json").write_text(json.dumps(package_json, indent=2) + "\n")

    # Extension sources, agents, opt-in session-start mandate, LICENSE
    shutil.copytree(REPO / "shared" / "pi", pi_dir / "pi")
    shutil.copytree(REPO / "shared" / "agents", pi_dir / "agents")
    worker_rules = (REPO / "shared" / "skills" / "poteto-mode" / "worker.md").read_text().strip()
    reviewer_agents = {
        "comment-sicko.md",
        "thermo-nuclear-review-subagent.md",
        "thermo-nuclear-code-quality-review-subagent.md",
    }
    for agent in (pi_dir / "agents").glob("*.md"):
        is_reviewer = agent.name in reviewer_agents
        inherit_project = "false" if agent.name == "comment-sicko.md" else "true"
        inherit_skills = "false" if is_reviewer else "true"
        header = (
            "---\n"
            "package: pstack\n"
            "systemPromptMode: append\n"
            f"inheritProjectContext: {inherit_project}\n"
            "inheritGlobalContext: true\n"
            f"inheritSkills: {inherit_skills}\n"
        )
        body = agent.read_text().replace("---\n", header, 1).rstrip()
        agent.write_text(f"{body}\n\n## Operator worker rules\n\n{worker_rules}\n")
    hooks_dir = pi_dir / "hooks"
    hooks_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(
        REPO / "shared" / "hooks" / "session-start-context.md",
        hooks_dir / "session-start-context.md",
    )
    shutil.copy2(REPO / "LICENSE", pi_dir / "LICENSE")

    # Pi-schema models.json validated by pi/config.ts
    pi_models_json = {
        "tiers": models["pi"]["tiers"],
        "codex": models["pi"]["codex"],
        "available": models["claude"]["available"],
        "efforts": models["claude"]["efforts"],
        "defaultEffort": models["claude"]["defaultEffort"],
        "pi": {
            "fallback": models["pi"]["fallback"],
            "models": models["pi"]["models"],
        },
    }
    (pi_dir / "models.json").write_text(json.dumps(pi_models_json, indent=2) + "\n")

    # Skills (Pi-clean: strip Antigravity preamble & agy-tools.md, keep pi-tools.md, stamp Pi Tier A models)
    skills_dir = pi_dir / "skills"
    shutil.copytree(REPO / "shared" / "skills", skills_dir)
    stamp_portable_assets(skills_dir)

    agy_tools = skills_dir / "poteto-mode" / "references" / "agy-tools.md"
    if agy_tools.exists():
        agy_tools.unlink()

    for md in skills_dir.rglob("*.md"):
        text = md.read_text()
        new_text = AGY_PREAMBLE_RE.sub("\n", text)
        new_text = re.sub(r"\n{3,}", "\n\n", new_text)
        if new_text != text:
            md.write_text(new_text)

    pm_path = skills_dir / "poteto-mode" / "SKILL.md"
    pm_text = pm_path.read_text()
    pm_text = pm_text.replace(
        " On Antigravity, read [`references/agy-tools.md`](references/agy-tools.md) for the Antigravity equivalent of every Claude tool, model, and skill named by these workflows.",
        " On Pi, the core tool mapping is injected in your system prompt; read [`references/pi-tools.md`](references/pi-tools.md) only when you need an unmapped tool, model alias, or fallback host.",
    )
    pm_text = pm_text.replace(
        " On Antigravity use `update_steps` plus an uncommitted `todo.md` checklist (`.audit/<task-slug>.todo.md` when sessions share a checkout) with the playbook steps verbatim and each `skip: <reason>` line.",
        " On Pi, use the `todo` tool when enabled (or an uncommitted `todo.md` checklist / `.audit/<task-slug>.todo.md` when sessions share a checkout) with the playbook steps verbatim and each `skip: <reason>` line.",
    )
    pm_path.write_text(pm_text)

    help_path = skills_dir / "poteto-help" / "SKILL.md"
    help_text = help_path.read_text()
    help_text = help_text.replace(
        "Before giving Antigravity-specific instructions or adapting a recipe, read the [Antigravity mapping](../poteto-mode/references/agy-tools.md). On Claude Code, the skills work natively as written.",
        "Before giving Pi-specific instructions or adapting a recipe, read the [Pi mapping](../poteto-mode/references/pi-tools.md).",
    )
    help_path.write_text(help_text)

    model_skills = sorted({r["skill"] for r in models["roles"]} | {"setup-pstack"})
    for skill in model_skills:
        skill_md = skills_dir / skill / "SKILL.md"
        text = skill_md.read_text()
        text = replace_section(text, "Models", render_pi_models_section(models, skill))
        if "## Reasoning effort" in text:
            text = replace_section(text, "Reasoning effort", PI_EFFORT_SECTION)
        skill_md.write_text(text)


def build_configs(out: Path, models: dict) -> None:
    claude_cfg = out / "configs" / "claude"
    agy_cfg = out / "configs" / "antigravity"
    pi_cfg = out / "configs" / "pi"
    claude_cfg.mkdir(parents=True, exist_ok=True)
    agy_cfg.mkdir(parents=True, exist_ok=True)
    pi_cfg.mkdir(parents=True, exist_ok=True)

    (claude_cfg / "pstack-models.tier-a.md").write_text(render_claude_sheet(models, "tier-a"))
    (claude_cfg / "pstack-models.tier-b.md").write_text(render_claude_sheet(models, "tier-b"))

    (agy_cfg / "pstack-models.tier-a.md").write_text(render_agy_sheet(models, "tier-a"))
    (agy_cfg / "pstack-models.tier-b.md").write_text(render_agy_sheet(models, "tier-b"))

    (pi_cfg / "pstack-models.tier-a.md").write_text(render_pi_sheet(models, "tier-a"))
    (pi_cfg / "pstack-models.tier-b.md").write_text(render_pi_sheet(models, "tier-b"))


def snapshot_tree(root: Path) -> dict[str, tuple[bytes, bool]]:
    result: dict[str, tuple[bytes, bool]] = {}
    if not root.exists():
        return result
    for p in sorted(root.rglob("*")):
        if p.is_file():
            rel = p.relative_to(root).as_posix()
            is_exec = bool(p.stat().st_mode & stat.S_IXUSR)
            result[rel] = (p.read_bytes(), is_exec)
    return result


def build_all(target_root: Path) -> None:
    models = json.loads((REPO / "models.json").read_text())
    build_claude(target_root, models)
    build_antigravity(target_root, models)
    build_pi(target_root, models)
    build_configs(target_root, models)


def main() -> int:
    parser = argparse.ArgumentParser(description="Build Claude Code, Antigravity & Pi pstack bundles.")
    parser.add_argument("--check", action="store_true", help="Check that committed outputs match a fresh build.")
    args = parser.parse_args()

    managed = ["claude", "antigravity", "pi", "configs"]

    with tempfile.TemporaryDirectory(prefix="pstack-build-") as tmp:
        tmp_path = Path(tmp)
        build_all(tmp_path)

        if args.check:
            diffs = []
            for name in managed:
                expected = snapshot_tree(tmp_path / name)
                actual = snapshot_tree(REPO / name)
                for key in sorted(set(expected) | set(actual)):
                    if key not in actual:
                        diffs.append(f"MISSING: {name}/{key}")
                    elif key not in expected:
                        diffs.append(f"EXTRA:   {name}/{key}")
                    elif actual[key] != expected[key]:
                        diffs.append(f"DRIFT:   {name}/{key}")
            if diffs:
                print("FAIL: generated outputs are out of date. Run `python3 scripts/build.py`:", file=sys.stderr)
                for d in diffs[:30]:
                    print(f"  {d}", file=sys.stderr)
                if len(diffs) > 30:
                    print(f"  ... and {len(diffs) - 30} more", file=sys.stderr)
                return 1
            print("ok: claude/, antigravity/, pi/, and configs/ match models.json and shared/")
            return 0

        for name in managed:
            dst = REPO / name
            if dst.exists():
                shutil.rmtree(dst)
            shutil.copytree(tmp_path / name, dst)
        print("Built claude/, antigravity/, pi/, and configs/ successfully.")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
