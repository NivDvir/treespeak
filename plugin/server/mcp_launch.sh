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
# mcp 1.27.0 declares Requires-Python >=3.10 and tree_mcp.py writes `str | None`; macOS's own
# python3 is 3.9, so the plain names alone left a venv without mcp and no tools (2026-11-26)
READY='import sys; sys.exit(sys.version_info < (3, 10))'
venv_python() {
  for candidate in "$VENV/bin/python" "$VENV/Scripts/python.exe"; do
    if [ -x "$candidate" ]; then echo "$candidate"; return 0; fi
  done
  return 1
}
if PY="$(venv_python)" && "$PY" -c "$READY; import mcp" >/dev/null 2>&1; then
  exec "$PY" "$ROOT/server/tree_mcp.py"
fi
mkdir -p "$HOME/.treespeak"
BASE=""
for candidate in python3 python3.14 python3.13 python3.12 python3.11 python3.10 python "py -3"; do
  if $candidate -c "$READY" >/dev/null 2>&1; then BASE="$candidate"; break; fi
done
if [ -z "$BASE" ]; then
  echo "$(date '+%Y-%m-%d %H:%M') Treespeak's MCP tools need Python 3.10 or newer (the mcp package requires it); none answers as python3, python3.10 to python3.14, python or py -3" >>"$LOG"
  exit 1
fi
$BASE -m venv --clear "$VENV" >>"$LOG" 2>&1
PY="$(venv_python)"
if ! "$PY" -m pip install -q -r "$ROOT/server/requirements.txt" >>"$LOG" 2>&1; then
  echo "$(date '+%Y-%m-%d %H:%M') pip could not install $ROOT/server/requirements.txt into $VENV; the next start tries again" >>"$LOG"
  exit 1
fi
exec "$PY" "$ROOT/server/tree_mcp.py"
