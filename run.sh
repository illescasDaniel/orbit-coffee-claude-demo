#!/usr/bin/env bash
# Run a demo script in a clean environment, so nothing from the calling shell (an agent session's ANTHROPIC_BASE_URL,
# CLAUDE* variables, an ANTHROPIC_API_KEY) changes which credentials are used.
#   ./run.sh agents/support_desk.py shop/tickets/01-damaged-bag.md      -> Agent SDK on the claude.ai login (subscription)
#   ./run.sh --credits api/01_tool_loop.py                              -> the `ant` profile (API credits, Console billing)
# --credits sets ANTHROPIC_PROFILE=default. The raw Messages API (anthropic.Anthropic()) always uses the ant profile;
# the Agent SDK's bundled Claude Code prefers an existing claude.ai login unless ANTHROPIC_PROFILE is set.
set -euo pipefail
cd "$(dirname "$0")"
profile=()
if [ "${1:-}" = "--credits" ]; then profile=(ANTHROPIC_PROFILE=default); shift; fi
exec env -i HOME="$HOME" PATH="$PATH" TERM="${TERM:-xterm-256color}" LANG="${LANG:-C.UTF-8}" COLUMNS="${COLUMNS:-}" \
  UV_LINK_MODE=copy UV_PROJECT_ENVIRONMENT="$HOME/.local/share/uv/envs/orbit-coffee-demo" "${profile[@]}" \
  uv run --quiet python "$@"
