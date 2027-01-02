#!/usr/bin/env bash
# Refills start/ from the ends of lessons 1 to 3, so this lesson never starts from an older copy.
# cafe-layers: 221 start plus the AGENTS.md and .claude that lesson 3 adds. next-layers: 220 tools/end plus our ask-dev.mjs.
set -eu
CH=$(cd "$(dirname "$0")/.." && pwd)
SKIP=(--exclude=.venv --exclude=node_modules --exclude=.next --exclude=.env --exclude=.env.local --exclude=__pycache__ --exclude=.pytest_cache --exclude=.git --exclude=next-env.d.ts --exclude='*.tsbuildinfo' --exclude=lab)
L2=$CH/../220-next-layers
L3=$CH/../221-agent-layers
copy() {
  mkdir -p "$2"
  tar -C "$1" "${SKIP[@]}" -cf - . | tar -C "$2" -xf -
}
copy "$L3/start" "$CH/start/cafe-layers"
mkdir -p "$CH/start/cafe-layers/.claude/hooks"
cp "$L3/tools/files/AGENTS.md" "$CH/start/cafe-layers/"
cp "$L3/tools/files/settings.json" "$CH/start/cafe-layers/.claude/"
cp "$L3/tools/files/check_layers.py" "$CH/start/cafe-layers/.claude/hooks/"
copy "$L2/start/public" "$CH/start/next-layers/public"
cp "$L2/start/.env.example" "$L2/start/.gitignore" "$CH/start/next-layers/"
copy "$L2/tools/end" "$CH/start/next-layers"
echo "start/ is up to date"
