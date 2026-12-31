#!/usr/bin/env bash
# 9강의 출력을 실제로 받아 tools/out/200-NN.txt에 남겨요. 사용법: bash tools/demo.sh
# Ollama가 켜져 있고 qwen3:4b-instruct-2507-q4_K_M 모델이 있어야 해요. 5절의 에이전트 기록(200-agent*.txt)은 여기서 다시 받지 않아요.
set -eu
CH=$(cd "$(dirname "$0")/.." && pwd); OUT=$CH/tools/out; LAB=$(mktemp -d)
trap 'rm -rf "${LAB:?}"' EXIT
curl -s -o /dev/null http://localhost:11434/api/version || { echo "Ollama를 먼저 켜요"; exit 1; }
mkdir -p "$OUT"; cp -R "$CH/project/." "$LAB"; cd "$LAB"
uv init -q --bare 2>/dev/null; uv add -q openai 2>/dev/null
# rec 번호 명령 [남길 줄 수]: 오류는 마지막 줄만 남겨요.
rec() { { printf '$ %s\n' "$2"; bash -c "$2" 2>&1 | grep -v '^warning: ' | tail -n "${3:-50}"; } > "$OUT/$1.txt"; echo "--- $1"; cat "$OUT/$1.txt"; }
rec 200-01 'uv run --env-file local.env ask.py'
sed 's/^MODEL_NAME=.*/MODEL_NAME=openai.gpt-oss-120b/' local.env > wrong.env
rec 200-02 'uv run --env-file wrong.env ask.py' 1
rec 200-03 'uv run ask.py' 1
# 5절: 에이전트가 넣은 글자가 그대로 키가 되는지, import를 지운 파일이 멈추는지 봐요.
cat > key.py <<'P'
from openai import OpenAI

client = OpenAI(base_url="https://bedrock-mantle.ap-northeast-1.api.aws/v1", api_key="${AWS_BEARER_TOKEN_BEDROCK}")
print(client.api_key)
P
export AWS_BEARER_TOKEN_BEDROCK=practice-key
rec 200-04 'uv run key.py'
cat > ask.py <<'P'
import os

client = OpenAI(base_url="https://bedrock-mantle.ap-northeast-1.api.aws/v1", api_key=os.environ["AWS_BEARER_TOKEN_BEDROCK"])
client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
P
rec 200-05 'uv run ask.py' 1
