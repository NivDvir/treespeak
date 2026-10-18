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
venv_python() {
  for candidate in "$VENV/bin/python" "$VENV/Scripts/python.exe"; do
    if [ -x "$candidate" ]; then echo "$candidate"; return 0; fi
  done
  return 1
}
if ! PY="$(venv_python)"; then
  mkdir -p "$HOME/.treespeak"
  BASE=""
  for candidate in python3 python "py -3"; do
    if $candidate -c 'import sys; sys.exit(sys.version_info < (3,7))' >/dev/null 2>&1; then BASE="$candidate"; break; fi
  done
  if [ -z "$BASE" ]; then echo "no Python 3.7 or newer as python3, python or py -3" >>"$LOG"; exit 1; fi
  $BASE -m venv "$VENV" >>"$LOG" 2>&1
  PY="$(venv_python)"
  "$PY" -m pip install -q -r "$ROOT/server/requirements.txt" >>"$LOG" 2>&1
fi
exec "$PY" "$ROOT/server/tree_mcp.py"
