#!/bin/sh
# Clean uninstaller for budget-streamlined pstack (Claude Code + Antigravity + Pi).
#
# Usage:
#   ./scripts/uninstall.sh [--all | --claude | --antigravity | --pi] [--dry-run]
set -eu

REPO_ROOT=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
UNINSTALL_CLAUDE=0
UNINSTALL_AGY=0
UNINSTALL_PI=0
DRY_RUN=0

usage() {
  cat <<'EOF'
Usage: ./scripts/uninstall.sh [options]

Options:
  --all          Uninstall Claude Code, Antigravity, and Pi installs (default)
  --claude       Uninstall Claude Code plugin & model sheet only
  --antigravity  Uninstall Antigravity (agy) plugin & model sheet only
  --pi           Uninstall Pi (pi) package & model sheet only
  --dry-run      Print planned actions without deleting or modifying files
  -h, --help     Show this help message
EOF
}

while [ $# -gt 0 ]; do
  case "$1" in
    --all) UNINSTALL_CLAUDE=1; UNINSTALL_AGY=1; UNINSTALL_PI=1 ;;
    --claude) UNINSTALL_CLAUDE=1 ;;
    --antigravity|--agy) UNINSTALL_AGY=1 ;;
    --pi) UNINSTALL_PI=1 ;;
    --dry-run) DRY_RUN=1 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "error: unknown option '$1'" >&2; usage >&2; exit 2 ;;
  esac
  shift
done

if [ "$UNINSTALL_CLAUDE" -eq 0 ] && [ "$UNINSTALL_AGY" -eq 0 ] && [ "$UNINSTALL_PI" -eq 0 ]; then
  UNINSTALL_CLAUDE=1
  UNINSTALL_AGY=1
  UNINSTALL_PI=1
fi

run_cmd() {
  if [ "$DRY_RUN" -eq 1 ]; then
    printf '[dry-run] %s\n' "$*"
  else
    "$@"
  fi
}

uninstall_claude() {
  claude_dir="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"

  printf '==> Uninstalling Claude Code pstack\n'
  if command -v claude >/dev/null 2>&1; then
    run_cmd claude plugin uninstall pstack@pstack-budget || true
  fi
  if [ -f "$claude_dir/pstack-models.md" ]; then
    printf '  remove:    %s\n' "$claude_dir/pstack-models.md"
    run_cmd rm -f "$claude_dir/pstack-models.md"
  fi
}

uninstall_antigravity() {
  agy_cfg="$HOME/.gemini/config"
  agy_plugin_dst="$agy_cfg/plugins/pstack"

  printf '==> Uninstalling Antigravity pstack\n'
  if command -v agy >/dev/null 2>&1; then
    run_cmd agy plugin uninstall pstack || true
  fi
  if [ -e "$agy_plugin_dst" ]; then
    printf '  remove:    %s\n' "$agy_plugin_dst"
    run_cmd rm -rf "$agy_plugin_dst"
  fi
  if [ -f "$agy_cfg/pstack-models.md" ]; then
    printf '  remove:    %s\n' "$agy_cfg/pstack-models.md"
    run_cmd rm -f "$agy_cfg/pstack-models.md"
  fi
}

uninstall_pi() {
  pi_dir="${PI_CODING_AGENT_DIR:-$HOME/.pi/agent}"

  printf '==> Uninstalling Pi pstack\n'
  if command -v pi >/dev/null 2>&1; then
    run_cmd pi remove "$REPO_ROOT/pi" || run_cmd pi remove pstack || true
  fi
  if [ -f "$pi_dir/pstack-models.md" ]; then
    printf '  remove:    %s\n' "$pi_dir/pstack-models.md"
    run_cmd rm -f "$pi_dir/pstack-models.md"
  fi
}

if [ "$UNINSTALL_CLAUDE" -eq 1 ]; then
  uninstall_claude
fi
if [ "$UNINSTALL_AGY" -eq 1 ]; then
  uninstall_antigravity
fi
if [ "$UNINSTALL_PI" -eq 1 ]; then
  uninstall_pi
fi

printf 'Done.\n'
