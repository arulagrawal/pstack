#!/bin/sh
# Idempotent installer for opt-in, budget-streamlined pstack (Claude Code + Antigravity + Pi).
#
# Opt-in per session by default:
#   - Does NOT touch ~/.claude/CLAUDE.md
#   - Installs NO always-on Antigravity rules/
#   - Defaults `session hook: off` (0 tokens injected in non-pstack sessions)
#   - Invoke `/poteto-mode` (or `/skill:poteto-mode` on Pi) whenever you want pstack in a session
#
# Usage:
#   ./scripts/install.sh [--all | --claude | --antigravity | --pi] [--tier a|b] [--auto-route] [--dry-run]
set -eu

REPO_ROOT=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
INSTALL_CLAUDE=0
INSTALL_AGY=0
INSTALL_PI=0
TIER="a"
AUTO_ROUTE=0
DRY_RUN=0

usage() {
  cat <<'EOF'
Usage: ./scripts/install.sh [options]

Options:
  --all          Install Claude Code, Antigravity, and Pi versions (default)
  --claude       Install Claude Code plugin & model sheet only
  --antigravity  Install Antigravity (agy) plugin & model sheet only
  --pi           Install Pi (pi) package & model sheet only
  --tier a|b     Model preset tier: 'a' Balanced Frontier (default) or 'b' Aggressive Quota-Saver
  --auto-route   Enable automatic SessionStart routing (`session hook: on`; default is opt-in `off`)
  --dry-run      Print planned actions without writing or running commands
  -h, --help     Show this help message
EOF
}

while [ $# -gt 0 ]; do
  case "$1" in
    --all) INSTALL_CLAUDE=1; INSTALL_AGY=1; INSTALL_PI=1 ;;
    --claude) INSTALL_CLAUDE=1 ;;
    --antigravity|--agy) INSTALL_AGY=1 ;;
    --pi) INSTALL_PI=1 ;;
    --tier)
      shift
      [ $# -gt 0 ] || { echo "error: --tier requires a or b" >&2; exit 2; }
      case "$1" in
        a|A|tier-a) TIER="a" ;;
        b|B|tier-b) TIER="b" ;;
        *) echo "error: invalid --tier '$1' (expected a or b)" >&2; exit 2 ;;
      esac
      ;;
    --auto-route) AUTO_ROUTE=1 ;;
    --dry-run) DRY_RUN=1 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "error: unknown option '$1'" >&2; usage >&2; exit 2 ;;
  esac
  shift
done

if [ "$INSTALL_CLAUDE" -eq 0 ] && [ "$INSTALL_AGY" -eq 0 ] && [ "$INSTALL_PI" -eq 0 ]; then
  INSTALL_CLAUDE=1
  INSTALL_AGY=1
  INSTALL_PI=1
fi

run_cmd() {
  if [ "$DRY_RUN" -eq 1 ]; then
    printf '[dry-run] %s\n' "$*"
  else
    "$@"
  fi
}

write_sheet() {
  src="$1"
  dst="$2"
  tmp=$(mktemp)
  if [ "$AUTO_ROUTE" -eq 1 ]; then
    sed 's/^session hook: off$/session hook: on/' "$src" > "$tmp"
  else
    cp "$src" "$tmp"
  fi

  if [ -f "$dst" ] && cmp -s "$tmp" "$dst"; then
    printf '  unchanged: %s\n' "$dst"
    rm -f "$tmp"
    return 0
  fi
  if [ -f "$dst" ]; then
    bak="${dst}.bak.$(date +%Y%m%d%H%M%S)"
    printf '  backup:    %s -> %s\n' "$dst" "$bak"
    run_cmd cp "$dst" "$bak"
  fi
  printf '  write:     %s\n' "$dst"
  if [ "$DRY_RUN" -eq 1 ]; then
    printf '[dry-run] mkdir -p %s\n' "$(dirname "$dst")"
    printf '[dry-run] install sheet %s -> %s (session hook: %s)\n' "$src" "$dst" "$([ "$AUTO_ROUTE" -eq 1 ] && echo on || echo off)"
  else
    mkdir -p "$(dirname "$dst")"
    cp "$tmp" "$dst"
  fi
  rm -f "$tmp"
}

install_claude() {
  claude_dir="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"

  printf '==> Claude Code (Tier %s, %s)\n' \
    "$(printf '%s' "$TIER" | tr 'ab' 'AB')" \
    "$([ "$AUTO_ROUTE" -eq 1 ] && echo 'auto-route on' || echo 'opt-in per session')"
  write_sheet "$REPO_ROOT/configs/claude/pstack-models.tier-${TIER}.md" "$claude_dir/pstack-models.md"

  if command -v claude >/dev/null 2>&1; then
    printf '  plugin:    registering local marketplace & installing pstack@pstack-budget\n'
    run_cmd claude plugin marketplace add "$REPO_ROOT"
    run_cmd claude plugin install pstack@pstack-budget
  else
    printf '  note:      `claude` CLI not found on PATH. Inside Claude Code, run:\n'
    printf '               /plugin marketplace add %s\n' "$REPO_ROOT"
    printf '               /plugin install pstack@pstack-budget\n'
  fi
}

install_antigravity() {
  agy_cfg="$HOME/.gemini/config"
  agy_plugin_dst="$agy_cfg/plugins/pstack"

  printf '==> Antigravity (Tier %s, %s)\n' \
    "$(printf '%s' "$TIER" | tr 'ab' 'AB')" \
    "$([ "$AUTO_ROUTE" -eq 1 ] && echo 'auto-route on' || echo 'opt-in per session')"
  if [ -d "$REPO_ROOT/antigravity/agents" ]; then
    echo "error: antigravity/agents exists; refusing to install (triggers 4x custom-agent billing)" >&2
    exit 1
  fi
  if [ -d "$REPO_ROOT/antigravity/rules" ]; then
    echo "error: antigravity/rules exists; refusing to install always-on rules" >&2
    exit 1
  fi

  write_sheet "$REPO_ROOT/configs/antigravity/pstack-models.tier-${TIER}.md" "$agy_cfg/pstack-models.md"

  if command -v agy >/dev/null 2>&1; then
    printf '  plugin:    agy plugin install %s/antigravity\n' "$REPO_ROOT"
    run_cmd agy plugin install "$REPO_ROOT/antigravity"
  else
    printf '  plugin:    staging native plugin to %s (agy CLI not on PATH)\n' "$agy_plugin_dst"
    run_cmd mkdir -p "$agy_cfg/plugins"
    if [ -e "$agy_plugin_dst" ]; then
      run_cmd rm -rf "$agy_plugin_dst"
    fi
    run_cmd cp -R "$REPO_ROOT/antigravity" "$agy_plugin_dst"
  fi

  # Sync the chosen tier sheet into the plugin's skill tree so opt-in `poteto-mode` can read it via read_file
  write_sheet \
    "$REPO_ROOT/configs/antigravity/pstack-models.tier-${TIER}.md" \
    "$agy_plugin_dst/skills/poteto-mode/references/active-models.md"
}

install_pi() {
  pi_dir="${PI_CODING_AGENT_DIR:-$HOME/.pi/agent}"

  printf '==> Pi (Tier %s, %s)\n' \
    "$(printf '%s' "$TIER" | tr 'ab' 'AB')" \
    "$([ "$AUTO_ROUTE" -eq 1 ] && echo 'auto-route on' || echo 'opt-in per session')"
  write_sheet "$REPO_ROOT/configs/pi/pstack-models.tier-${TIER}.md" "$pi_dir/pstack-models.md"

  if command -v pi >/dev/null 2>&1; then
    printf '  package:   pi install %s/pi\n' "$REPO_ROOT"
    run_cmd pi install "$REPO_ROOT/pi"
  else
    printf '  note:      `pi` CLI not found on PATH. Once Pi is installed, run:\n'
    printf '               pi install %s/pi\n' "$REPO_ROOT"
  fi
}

if [ "$INSTALL_CLAUDE" -eq 1 ]; then
  install_claude
fi
if [ "$INSTALL_AGY" -eq 1 ]; then
  install_antigravity
fi
if [ "$INSTALL_PI" -eq 1 ]; then
  install_pi
fi

printf 'Done.\n'
