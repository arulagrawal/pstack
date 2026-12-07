#!/usr/bin/env python3
"""Validation & contract test suite for budget-streamlined pstack.

Checks:
  1. Build freshness (`python3 scripts/build.py --check`)
  2. JSON manifest & ledger validity
  3. Markdown link & backticked prose-path integrity in claude/skills & antigravity/skills
  4. Antigravity 4x custom-agent billing guard (NO antigravity/agents/) & 24 KB limits
  5. Budget invariants (zero -fast, zero fable, arena <= 2, interrogate <= 1, effort = medium, no stripped harnesses)
  6. Live hook & sheet-checker contract tests in isolated temp HOME directories
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

SKIPPED_DIRS = {".git", "node_modules"}

STRIPPED_PATTERNS = [
    "codex-tools.md",
    "copilot-tools.md",
    "muse-tools.md",
    "minimax-tools.md",
    "kimi-tools.md",
    "opencode-tools.md",
    "vibe-tools.md",
    "omp-tools.md",
    "dsh-tools.md",
    "references/grok.md",
    "codex-session-effort.mjs",
]


def fail(msg: str) -> None:
    print(f"FAIL: {msg}", file=sys.stderr)
    raise SystemExit(1)


def walk_markdown(root: Path) -> list[Path]:
    out = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIPPED_DIRS)
        for f in sorted(filenames):
            if f.endswith(".md"):
                out.append(Path(dirpath) / f)
    return out


def extract_markdown_targets(text: str) -> list[str]:
    targets: list[str] = []
    in_fence = False
    for line in text.splitlines():
        if re.match(r"^ {0,3}(?:`{3,}|~{3,})", line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        # Inline links ](target)
        for m in re.finditer(r"\]\([ \t]*([^\s)]+)", line):
            raw = m.group(1).strip()
            if raw.startswith("<") and ">" in raw:
                raw = raw[1 : raw.index(">")]
            targets.append(raw)
        # Reference definitions
        m = re.match(r"^\s{0,3}\[(?!\^)[^\]\n]+\]:\s*(\S+)", line)
        if m:
            raw = m.group(1).strip()
            if raw.startswith("<") and ">" in raw:
                raw = raw[1 : raw.index(">")]
            targets.append(raw)
    return targets


def is_inside(root: Path, candidate: Path) -> bool:
    try:
        candidate.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def check_skills_tree(skills_dir: Path, label: str) -> None:
    problems: list[str] = []
    plugin_root = skills_dir.parent
    md_files = walk_markdown(skills_dir)
    if not md_files:
        fail(f"{label}: no markdown files found under {skills_dir}")

    for md in md_files:
        text = md.read_text()
        rel = md.relative_to(skills_dir)

        # Size & frontmatter check on SKILL.md
        if md.name == "SKILL.md":
            size = len(text.encode("utf-8"))
            if size >= 24_000:
                problems.append(f"{rel}: SKILL.md exceeds 24,000 bytes ({size})")
            fm = re.match(r"\A---\n(.*?)\n---\n", text, re.S)
            if not fm:
                problems.append(f"{rel}: missing YAML frontmatter")
            else:
                body = fm.group(1)
                if not re.search(r"^name:\s*\S+", body, re.M):
                    problems.append(f"{rel}: frontmatter missing name")
                if not re.search(r"^description:\s*\S+", body, re.M):
                    problems.append(f"{rel}: frontmatter missing description")

        # Markdown link checks
        for target in extract_markdown_targets(text):
            if not target or target.startswith("#") or target.startswith("//"):
                continue
            scheme_m = re.match(r"^([a-z][a-z0-9+.-]*):", target, re.I)
            if scheme_m and scheme_m.group(1).lower() != "file":
                continue
            path_part = target.split("#", 1)[0].split("?", 1)[0]
            if not path_part:
                continue
            decoded = urllib.parse.unquote(path_part)
            resolved = (md.parent / decoded).resolve()
            if (scheme_m and scheme_m.group(1).lower() == "file") or os.path.isabs(decoded):
                problems.append(f"{rel} -> {target} (absolute/file link escapes skills tree)")
            elif not is_inside(skills_dir, resolved):
                problems.append(f"{rel} -> {target} (escapes skills tree)")
            elif not resolved.exists():
                problems.append(f"{rel} -> {target} (missing)")

        # Prose backticked path check (matches pstack-claude's validateProsePaths)
        for m in re.finditer(r"`([^`\n]+)`", text):
            token = m.group(1)
            if "/" not in token or re.search(r"\s", token) or os.path.isabs(token):
                continue
            for cand in [(md.parent / token), (plugin_root / token)]:
                if cand.exists() and not is_inside(skills_dir, cand):
                    problems.append(
                        f"{rel} -> `{token}` (points outside skills tree to {cand.relative_to(plugin_root)})"
                    )
                    break

        # Stripped harness references check
        for pat in STRIPPED_PATTERNS:
            if pat in text:
                problems.append(f"{rel}: leftover reference to stripped harness file `{pat}`")

    if problems:
        fail(f"{label} skill tree problems:\n  " + "\n  ".join(problems[:30]))
    print(f"ok: {label} ({len(md_files)} markdown files, links & frontmatter valid)")


def check_json_files() -> dict:
    paths = [
        REPO / "models.json",
        REPO / "forks.json",
        REPO / ".claude-plugin" / "marketplace.json",
        REPO / "claude" / ".claude-plugin" / "plugin.json",
        REPO / "claude" / "hooks" / "hooks.json",
        REPO / "antigravity" / "plugin.json",
        REPO / "antigravity" / "hooks.json",
        REPO / "pi" / "package.json",
        REPO / "pi" / "models.json",
    ]
    loaded = {}
    for p in paths:
        if not p.exists():
            fail(f"missing required JSON file: {p.relative_to(REPO)}")
        try:
            loaded[p.relative_to(REPO).as_posix()] = json.loads(p.read_text())
        except json.JSONDecodeError as e:
            fail(f"invalid JSON in {p.relative_to(REPO)}: {e}")

    # Verify forks.json paths all exist
    for rel_path in loaded["forks.json"]["forks"]:
        if not (REPO / rel_path).exists():
            fail(f"forks.json references missing path: {rel_path}")
    print(f"ok: {len(paths)} JSON manifests & ledgers valid")
    return loaded["models.json"]


def check_antigravity_guards() -> None:
    agy_agents = REPO / "antigravity" / "agents"
    if agy_agents.exists():
        fail("antigravity/agents/ MUST NOT exist (triggers 4x custom-agent quota billing)")

    agy_rules = REPO / "antigravity" / "rules"
    if agy_rules.exists():
        fail("antigravity/rules/ MUST NOT exist (pstack must be opt-in per session, not always-on)")

    active_models = REPO / "antigravity" / "skills" / "poteto-mode" / "references" / "active-models.md"
    if not active_models.exists():
        fail("antigravity/skills/poteto-mode/references/active-models.md is missing")

    # Ensure claude/skills has zero Antigravity preambles & neither claude nor antigravity has pi-tools.md
    for md in walk_markdown(REPO / "claude" / "skills"):
        if "On Antigravity, read the [platform mapping]" in md.read_text():
            fail(f"claude/skills/{md.relative_to(REPO / 'claude' / 'skills')} still has Antigravity preamble")
    for harness in ("claude", "antigravity"):
        if (REPO / harness / "skills" / "poteto-mode" / "references" / "pi-tools.md").exists():
            fail(f"{harness}/skills/poteto-mode/references/pi-tools.md should not exist")
    print("ok: Antigravity guards pass (no agents/, no always-on rules/, active-models.md present, Claude skills preamble-free)")


def check_pi_guards() -> None:
    pi_root = REPO / "pi"
    pkg = json.loads((pi_root / "package.json").read_text())
    if pkg.get("pi", {}).get("skills") != ["./skills"] or pkg.get("pi", {}).get("extensions") != ["./pi/index.ts"]:
        fail("pi/package.json must declare pi.skills=['./skills'] and pi.extensions=['./pi/index.ts']")
    for req in [
        pi_root / "pi" / "index.ts",
        pi_root / "pi" / "config.ts",
        pi_root / "hooks" / "session-start-context.md",
        pi_root / "agents" / "poteto-agent.md",
        pi_root / "skills" / "poteto-mode" / "references" / "pi-tools.md",
    ]:
        if not req.exists():
            fail(f"missing required Pi bundle file: {req.relative_to(REPO)}")
    if (pi_root / "skills" / "poteto-mode" / "references" / "agy-tools.md").exists():
        fail("pi/skills/poteto-mode/references/agy-tools.md should not exist")
    for md in walk_markdown(pi_root / "skills"):
        if "On Antigravity, read the [platform mapping]" in md.read_text():
            fail(f"pi/skills/{md.relative_to(pi_root / 'skills')} still has Antigravity preamble")

    pi_models = json.loads((pi_root / "models.json").read_text())
    for key in ("available", "efforts", "pi"):
        if key not in pi_models:
            fail(f"pi/models.json missing required key: {key}")
    if "fable" in pi_models["available"]:
        fail("fable must not be in pi/models.json available")
    for provider, mapping in pi_models["pi"]["models"].items():
        if "fable" in mapping:
            fail(f"fable must not be in pi/models.json pi.models.{provider}")
        for alias, model_id in mapping.items():
            if "-fast" in model_id or "fable" in model_id:
                fail(f"pi/models.json pi.models.{provider}.{alias} contains forbidden slug: {model_id}")

    print("ok: Pi guards pass (package.json, extension, pi-tools.md, Pi-schema models.json, preamble-free)")


def check_budget_invariants(models: dict) -> None:
    # Check models.json defaults
    claude_cfg = models["claude"]
    if claude_cfg["defaultEffort"] != "medium":
        fail(f"claude.defaultEffort must be 'medium', got {claude_cfg['defaultEffort']!r}")
    if "fable" in claude_cfg["available"]:
        fail("fable must not be in claude.available")

    for tier_name, tier in claude_cfg["tiers"].items():
        if tier["defaultEffort"] != "medium":
            fail(f"claude.{tier_name}.defaultEffort must be 'medium'")
        if len(tier["roles"]["arena runners"]) > 2:
            fail(f"claude.{tier_name} arena runners > 2")
        if len(tier["roles"]["interrogate reviewers"]) > 1:
            fail(f"claude.{tier_name} interrogate reviewers > 1")
        for role, val in tier["roles"].items():
            items = val if isinstance(val, list) else [val]
            for item in items:
                if "-fast" in item or "fable" in item:
                    fail(f"claude.{tier_name}.{role} contains forbidden slug: {item}")

    agy_cfg = models["antigravity"]
    valid_agy = set(agy_cfg["available"]) | {"inherit-parent", "auto"}
    for tier_name, tier in agy_cfg["tiers"].items():
        if len(tier["roles"]["arena runners"]) > 2:
            fail(f"antigravity.{tier_name} arena runners > 2")
        if len(tier["roles"]["interrogate reviewers"]) > 1:
            fail(f"antigravity.{tier_name} interrogate reviewers > 1")
        for role, val in tier["roles"].items():
            items = val if isinstance(val, list) else [val]
            for item in items:
                if item not in valid_agy:
                    fail(f"antigravity.{tier_name}.{role} invalid invoke_subagent Model value: {item}")

    # Check generated config files have zero -fast / fable role assignments and default to session hook: off
    for cfg in (REPO / "configs").rglob("pstack-models.*.md"):
        txt = cfg.read_text()
        if "session hook: off" not in txt:
            fail(f"{cfg.relative_to(REPO)} must default to `session hook: off` (opt-in per session)")
        for line in txt.splitlines():
            if not line or line.startswith("#") or ":" not in line:
                continue
            _, val = line.split(":", 1)
            if "-fast" in val or "fable" in val:
                fail(f"{cfg.relative_to(REPO)} assigns forbidden model in line: {line}")

    print("ok: budget invariants hold across models.json and configs/ (zero -fast, zero fable, capped panels, effort=medium, opt-in default)")


def check_hooks_and_sheets(models: dict) -> None:
    check_sheet = REPO / "claude" / "skills" / "setup-pstack" / "scripts" / "check-sheet.sh"
    for tier_file in [
        REPO / "configs" / "claude" / "pstack-models.tier-a.md",
        REPO / "configs" / "claude" / "pstack-models.tier-b.md",
        REPO / "configs" / "pi" / "pstack-models.tier-a.md",
        REPO / "configs" / "pi" / "pstack-models.tier-b.md",
    ]:
        res = subprocess.run(["sh", str(check_sheet), str(tier_file)], capture_output=True, text=True)
        if res.returncode != 0 or "sheet ok" not in res.stdout:
            fail(f"check-sheet.sh failed on {tier_file.name}: stdout={res.stdout!r} stderr={res.stderr!r}")

    # Test Claude Code SessionStart hook (default off -> empty, opted-in on -> routing, env off -> empty)
    claude_hook = REPO / "claude" / "hooks" / "session-start.sh"
    with tempfile.TemporaryDirectory(prefix="pstack-claude-hook-") as tmp:
        tmp_path = Path(tmp)
        env = os.environ.copy()
        env["CLAUDE_CONFIG_DIR"] = str(tmp_path)
        env["CLAUDE_PLUGIN_ROOT"] = str(REPO / "claude")
        env.pop("CLAUDE_PROJECT_DIR", None)
        env.pop("PSTACK_SESSION_HOOK", None)

        # Default Tier A sheet has `session hook: off` -> 0 tokens injected
        shutil.copy2(REPO / "configs" / "claude" / "pstack-models.tier-a.md", tmp_path / "pstack-models.md")
        res = subprocess.run(["sh", str(claude_hook), "claude"], env=env, capture_output=True, text=True)
        if res.returncode != 0 or res.stdout.strip() != "":
            fail(f"claude session-start (default off) expected empty output, got {res.stdout!r}")

        # Flipping session hook: on activates routing
        sheet_on = (tmp_path / "pstack-models.md").read_text().replace("session hook: off", "session hook: on")
        (tmp_path / "pstack-models.md").write_text(sheet_on)
        res = subprocess.run(["sh", str(claude_hook), "claude"], env=env, capture_output=True, text=True)
        if res.returncode != 0 or "Budget guardrails" not in res.stdout:
            fail(f"claude session-start (on) failed: rc={res.returncode} out={res.stdout!r} err={res.stderr!r}")

        env_off = env.copy()
        env_off["PSTACK_SESSION_HOOK"] = "off"
        res = subprocess.run(["sh", str(claude_hook), "claude"], env=env_off, capture_output=True, text=True)
        if res.returncode != 0 or res.stdout.strip() != "":
            fail(f"claude session-start (env off) expected empty output, got {res.stdout!r}")

    # Test Antigravity SessionStart hook (default off -> {}, opted-in on -> all 12 roles with zero ignored)
    agy_root = REPO / "antigravity"
    expected_roles = [r["role"] for r in models["roles"]]
    for tier_key in ("tier-a", "tier-b"):
        with tempfile.TemporaryDirectory(prefix=f"pstack-agy-{tier_key}-") as tmp:
            tmp_home = Path(tmp)
            cfg_dir = tmp_home / ".gemini" / "config"
            cfg_dir.mkdir(parents=True)
            shutil.copy2(
                REPO / "configs" / "antigravity" / f"pstack-models.{tier_key}.md",
                cfg_dir / "pstack-models.md",
            )
            env = os.environ.copy()
            env["HOME"] = str(tmp_home)
            env.pop("PSTACK_SESSION_HOOK", None)

            # Default sheet has `session hook: off` -> {} (0 tokens injected)
            res = subprocess.run(
                ["sh", "./hooks/session-start.sh", "agy"],
                cwd=str(agy_root),
                env=env,
                capture_output=True,
                text=True,
            )
            if res.returncode != 0 or json.loads(res.stdout) != {}:
                fail(f"agy session-start ({tier_key} default off) expected {{}}, got {res.stdout!r}")

            # Flipping session hook: on injects routing mandate + all 12 valid role lines
            sheet_txt = (cfg_dir / "pstack-models.md").read_text().replace("session hook: off", "session hook: on")
            (cfg_dir / "pstack-models.md").write_text(sheet_txt)
            res = subprocess.run(
                ["sh", "./hooks/session-start.sh", "agy"],
                cwd=str(agy_root),
                env=env,
                capture_output=True,
                text=True,
            )
            if res.returncode != 0:
                fail(f"agy session-start ({tier_key} on) failed: rc={res.returncode} err={res.stderr!r}")
            try:
                payload = json.loads(res.stdout)
            except json.JSONDecodeError as e:
                fail(f"agy session-start ({tier_key} on) invalid JSON: {e}\n{res.stdout}")
            msg = payload["injectSteps"][0]["systemMessage"]["systemMessage"]
            if "ignored the saved line" in msg:
                fail(f"agy session-start ({tier_key} on) ignored roles:\n{msg}")
            for role in expected_roles:
                if f"{role}:" not in msg:
                    fail(f"agy session-start ({tier_key} on) missing role '{role}' in output")
            if "<EXTREMELY_IMPORTANT>" not in msg:
                fail(f"agy session-start ({tier_key} on) missing routing mandate")

    print("ok: Claude Code & Antigravity hooks and sheet validators passed all contract tests")


def main() -> int:
    # 1. Freshness check
    res = subprocess.run([sys.executable, str(REPO / "scripts" / "build.py"), "--check"], capture_output=True, text=True)
    if res.returncode != 0:
        fail(f"build.py --check failed:\n{res.stderr}{res.stdout}")
    print(res.stdout.strip())

    # 2. JSON manifests
    models = check_json_files()

    # 3. Skills trees
    check_skills_tree(REPO / "claude" / "skills", "claude")
    check_skills_tree(REPO / "antigravity" / "skills", "antigravity")
    check_skills_tree(REPO / "pi" / "skills", "pi")

    # 4. Antigravity & Pi guards
    check_antigravity_guards()
    check_pi_guards()

    # 5. Budget invariants
    check_budget_invariants(models)

    # 6. Live hook & sheet tests
    check_hooks_and_sheets(models)

    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
