#!/usr/bin/env bash
# Makes an empty uv project (Python 3.15.3) and runs every scene in tools/scenes.py for real output.
# The project sits in /Users/haneul/cafe-orders so error paths read like a student's folder.
# Usage: bash tools/demo.sh   (writes tools/out.json and prints a log)
# Made with uv 0.14.0 and CPython 3.15.3 (2026-12-19).
set -u
TOOLS=$(cd "$(dirname "$0")" && pwd)
ROOT=/Users/haneul
unset VIRTUAL_ENV
export NO_COLOR=1 PYTHON_COLORS=0
export UV_PYTHON=3.15.3
[ -f /root/.ccr/ca-bundle.crt ] && export UV_SYSTEM_CERTS=1
rm -rf "$ROOT/cafe-orders" "$ROOT/base" "$ROOT/.tmp-init"
mkdir -p "$ROOT" && cd "$ROOT" || exit 1
mkdir -p .tmp-init && (cd .tmp-init && uv init -q --no-package cafe-orders && rm -f cafe-orders/main.py) && mv .tmp-init/cafe-orders base && rmdir .tmp-init
(cd base && uv sync -q)
python3 -I "$TOOLS/run_scenes.py" "$ROOT" "$TOOLS/out.json"
