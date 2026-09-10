#!/bin/bash
# Bootstraps the venv on first run; nothing may reach stdout before the exec, stdio MCP owns it.
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VENV="$HOME/.the-growing-tree/venv"
LOG="$HOME/.the-growing-tree/bootstrap.log"
if [ ! -x "$VENV/bin/python" ]; then
  mkdir -p "$HOME/.the-growing-tree"
  python3 -m venv "$VENV" >>"$LOG" 2>&1
  "$VENV/bin/python" -m pip install -q -r "$ROOT/server/requirements.txt" >>"$LOG" 2>&1
fi
exec "$VENV/bin/python" "$ROOT/server/tree_mcp.py"
