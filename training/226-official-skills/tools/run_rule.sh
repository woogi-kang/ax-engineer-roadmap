#!/usr/bin/env bash
# Asks Claude Code with the local model qwen3-4b-32k to change an order rule, calling our skill by its name, twice.
# --max-turns stops the model when it repeats a failing edit. (The first record of 2026-12-30 had no limit and was stopped by hand.)
# Usage: bash tools/run_rule.sh <git folder of cafe-layers with our skill in .claude/skills> <output folder>
# Then:  RULE_OUT=<output folder> DEMO=rule python3 tools/demo.py
set -u
CAFE=$(cd "$1" && pwd)
mkdir -p "$2"
OUT=$(cd "$2" && pwd)
export ANTHROPIC_BASE_URL=http://127.0.0.1:11434 ANTHROPIC_AUTH_TOKEN=ollama ANTHROPIC_API_KEY= API_TIMEOUT_MS=1800000
Q='모카는 한 번에 3잔까지만 받아요. 4잔부터는 "모카는 한 번에 3잔까지예요"로 거절해요.'
cd "$CAFE"
for i in 1 2; do
  git checkout -q .
  claude -p "/cafe-order-rule $Q" --model qwen3-4b-32k --max-turns 10 --tools Skill,Read,Edit,Bash --allowedTools Edit "Bash(uv run pytest *)" --output-format stream-json --verbose </dev/null >"$OUT/slash.$i.jsonl" 2>"$OUT/slash.$i.err"
  git diff >"$OUT/slash.$i.diff"
  git checkout -q .
done
