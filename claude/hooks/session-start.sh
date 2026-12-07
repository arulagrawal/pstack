#!/bin/sh
set -eu

# Budget-streamlined SessionStart hook supporting Claude Code (`claude`) and Antigravity (`agy`).
runtime="${1:-}"

case "$runtime" in
  agy)
    # Antigravity runs plugin hooks with cwd = plugin root.
    sheet="$HOME/.gemini/config/pstack-models.md"
    reader=./skills/setup-pstack/scripts/read-sheet.sh
    ;;
  claude)
    sheet="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/pstack-models.md"
    if [ -n "${CLAUDE_PROJECT_DIR:-}" ]; then
      root=$(git -C "$CLAUDE_PROJECT_DIR" rev-parse --show-toplevel 2>/dev/null) || root=$CLAUDE_PROJECT_DIR
      [ ! -f "$root/.claude/pstack-models.md" ] || sheet="$root/.claude/pstack-models.md"
    fi
    reader="${CLAUDE_PLUGIN_ROOT}/skills/setup-pstack/scripts/read-sheet.sh"
    ;;
  *)
    echo "session-start.sh: unknown runtime '${1:-}' (expected claude or agy)" >&2
    exit 2
    ;;
esac

# A sheet that cannot be decoded counts as missing, so injection stays on.
found=0
if [ -f "$sheet" ] && [ -r "$sheet" ] && normalized=$(sh "$reader" "$sheet"); then
  found=1
else
  normalized=
fi

if [ "${PSTACK_SESSION_HOOK:-}" = off ] || printf '%s\n' "$normalized" | grep -qx 'session hook: off'; then
  case "$runtime" in
    agy) printf '{}\n'; exit 0 ;;
    *) exit 0 ;;
  esac
fi

if [ "$runtime" = agy ]; then
  printf '%s\n' "$normalized" | PSTACK_HOOKS=./hooks LC_ALL=C awk -v found="$found" -v off=0 \
    -f ./hooks/json.awk \
    -f ./skills/setup-pstack/scripts/sheet.awk \
    -f ./hooks/agy-context.awk
  exit 0
fi

cat "${CLAUDE_PLUGIN_ROOT}/hooks/session-start-context.md"
