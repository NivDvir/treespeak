#!/bin/bash
# Bootstraps the venv on first run; nothing may reach stdout before the exec, stdio MCP owns it.
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
# the project was the-growing-tree until 0.6.0; its state dir moves once, the venv inside with it (2026-10-16)
if [ -d "$HOME/.the-growing-tree" ] && [ ! -e "$HOME/.treespeak" ]; then
  mv "$HOME/.the-growing-tree" "$HOME/.treespeak"
fi
VENV="$HOME/.treespeak/venv"
LOG="$HOME/.treespeak/bootstrap.log"
if [ ! -x "$VENV/bin/python" ]; then
  mkdir -p "$HOME/.treespeak"
  python3 -m venv "$VENV" >>"$LOG" 2>&1
  "$VENV/bin/python" -m pip install -q -r "$ROOT/server/requirements.txt" >>"$LOG" 2>&1
fi
exec "$VENV/bin/python" "$ROOT/server/tree_mcp.py"
